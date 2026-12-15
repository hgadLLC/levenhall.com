"""The Ventures application endpoint for levenhall.com.

The site is static. This small service takes the one POST the form at
/ventures/apply makes and emails the application to the partners through Azure
Communication Services, signed in as the container's own managed identity.

What it holds to:
  * Recipients come from this service's settings, never from the request.
  * It keeps nothing: no database, no file. The log carries outcomes only,
    never an answer, a name, an email address or a network address.
  * Standard library only, so there is nothing to patch but Python itself.
  * It says "sent" only after the mail service has taken the message, and
    says so plainly when it has not, so the page can offer the email fallback.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_BODY = 16 * 1024

# The form's questions, in the form's order: (name the form posts, longest
# answer taken, must be answered, may run over several lines). The names are
# the `name` attributes in src/pages/ventures/apply.astro. Keep the two in step.
GROUPS: list[tuple[str, list[tuple[str, int, bool, bool]]]] = [
    ("The company", [
        ("Company", 120, True, False),
        ("Website", 200, True, False),
        ("Country", 80, True, False),
        ("Year founded", 4, True, False),
        ("Sector", 40, True, False),
    ]),
    ("The product", [
        ("What it does", 600, True, True),
        ("Stage", 40, True, False),
        ("People on the team", 12, True, False),
        ("Customers today", 400, True, True),
        ("Revenue last year (USD)", 40, False, False),
    ]),
    ("The United States", [
        ("What they want from the US", 500, True, True),
        ("US presence today", 40, True, False),
        ("Capital raised to date", 60, False, False),
        ("Raising now", 8, True, False),
        ("Round", 80, False, False),
    ]),
    ("The applicant", [
        ("Name", 100, True, False),
        ("Role", 80, True, False),
        ("email", 160, True, False),
        ("Phone", 40, False, False),
        ("Deck", 300, False, False),
    ]),
]
SHOWN_AS = {"email": "Work email"}
EMAIL = re.compile(r"^[^@\s<>\",;:]+@[^@\s<>\",;:]+\.[A-Za-z]{2,}$")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f  ]")


class Refused(Exception):
    """The request is not one this service acts on."""

    def __init__(self, status: int, error: str, fields: list[str] | None = None):
        super().__init__(error)
        self.status, self.error, self.fields = status, error, fields or []


class MailFailed(Exception):
    """The mail service did not take the message."""

    def __init__(self, why: str, busy: bool = False):
        super().__init__(why)
        self.busy = busy


def clean(body: dict) -> dict[str, str]:
    """The answers this service will send on, tidied; raises on a bad one."""
    out: dict[str, str] = {}
    bad: list[str] = []
    for _, fields in GROUPS:
        for name, longest, needed, lines in fields:
            v = body.get(name, "")
            if not isinstance(v, str):
                bad.append(name)
                continue
            v = CONTROL.sub(" ", v.replace("\r\n", "\n").replace("\r", "\n"))
            if lines:
                v = re.sub(r"\n{3,}", "\n\n", "\n".join(p.strip() for p in v.split("\n"))).strip()
            else:
                v = re.sub(r"\s+", " ", v).strip()
            if len(v) > longest or (needed and not v):
                bad.append(name)
            elif v:
                out[name] = v
    if out.get("Raising now") == "Yes" and "Round" not in out:
        bad.append("Round")
    if "email" in out and not EMAIL.match(out["email"]):
        bad.append("email")
    if bad:
        raise Refused(422, "invalid", bad)
    return out


def compose(a: dict[str, str]) -> tuple[str, str]:
    """Subject and plain text of the message the partners read."""
    parts = ["Ventures application, sent from levenhall.com/ventures/apply.", ""]
    for title, fields in GROUPS:
        block: list[str] = []
        for name, _, _, lines in fields:
            if name not in a:
                continue
            label = SHOWN_AS.get(name, name)
            block.append(f"{label}:\n{a[name]}\n" if lines else f"{label}: {a[name]}")
        if block:
            parts += [title.upper(), *block, ""]
    parts.append("Reply to this email to write to the applicant.")
    return "Ventures application: " + a["Company"], "\n".join(parts)


class Limits:
    """How many applications go out: per sender and in all. Held in memory."""

    def __init__(self, per_ip_hour: int, per_hour: int, per_day: int, clock=time.time):
        self.per_ip_hour, self.per_hour, self.per_day, self.clock = per_ip_hour, per_hour, per_day, clock
        self.all: deque[float] = deque()
        self.by_ip: dict[str, deque[float]] = {}
        self.seen: dict[str, float] = {}
        self.lock = threading.Lock()

    def _trim(self, now: float) -> None:
        while self.all and now - self.all[0] > 86400:
            self.all.popleft()
        for ip in [k for k, q in self.by_ip.items() if not q or now - q[-1] > 3600]:
            del self.by_ip[ip]
        for k in [k for k, t in self.seen.items() if now - t > 900]:
            del self.seen[k]

    def check(self, ip: str) -> None:
        now = self.clock()
        with self.lock:
            self._trim(now)
            mine = [t for t in self.by_ip.get(ip, ()) if now - t <= 3600]
            hour = sum(1 for t in self.all if now - t <= 3600)
            if len(mine) >= self.per_ip_hour or hour >= self.per_hour or len(self.all) >= self.per_day:
                raise Refused(429, "busy")

    def count(self, ip: str, digest: str) -> None:
        now = self.clock()
        with self.lock:
            self.all.append(now)
            self.by_ip.setdefault(ip, deque(maxlen=self.per_ip_hour + 1)).append(now)
            self.seen[digest] = now

    def already(self, digest: str) -> bool:
        """The same answers went out in the last quarter of an hour."""
        now = self.clock()
        with self.lock:
            return now - self.seen.get(digest, 0) <= 900


class AcsMail:
    """Azure Communication Services Email, as the container's managed identity."""

    RESOURCE = "https://communication.azure.com"
    API = "2023-03-31"

    def __init__(self, endpoint: str, sender: str, to: list[str]):
        self.endpoint, self.sender, self.to = endpoint.rstrip("/"), sender, to
        self._token, self._until, self._lock = "", 0.0, threading.Lock()

    def _bearer(self) -> str:
        with self._lock:
            if self._token and time.time() < self._until - 300:
                return self._token
            url = os.environ["IDENTITY_ENDPOINT"] + "?" + urllib.parse.urlencode(
                {"resource": self.RESOURCE, "api-version": "2019-08-01"})
            req = urllib.request.Request(url, headers={"X-IDENTITY-HEADER": os.environ["IDENTITY_HEADER"]})
            with urllib.request.urlopen(req, timeout=10) as r:
                got = json.load(r)
            self._token, self._until = got["access_token"], float(got["expires_on"])
            return self._token

    def _call(self, method: str, url: str, body: dict | None = None, extra: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Authorization": "Bearer " + self._bearer(), "Accept": "application/json", **(extra or {})}
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read() or b"{}")

    def send(self, subject: str, text: str, reply_to: str) -> str:
        op = str(uuid.uuid4())
        message = {
            "senderAddress": self.sender,
            "content": {"subject": subject, "plainText": text},
            "recipients": {"to": [{"address": a} for a in self.to]},
            "replyTo": [{"address": reply_to}],
            "userEngagementTrackingDisabled": True,
        }
        try:
            _, got = self._call("POST", f"{self.endpoint}/emails:send?api-version={self.API}", message,
                                {"Operation-Id": op, "x-ms-client-request-id": op})
        except urllib.error.HTTPError as e:
            raise MailFailed(f"send refused {e.code} {e.headers.get('x-ms-error-code', '')}", busy=e.code == 429) from None
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            raise MailFailed(f"send not reached: {type(e).__name__}") from None
        op = got.get("id", op)
        # Taken is not delivered. Look twice, briefly; a message still on its way is let through.
        for wait in (2.5, 4.0):
            if got.get("status") in ("Succeeded", "Failed", "Canceled"):
                break
            time.sleep(wait)
            try:
                _, got = self._call("GET", f"{self.endpoint}/emails/operations/{op}?api-version={self.API}")
            except (urllib.error.URLError, TimeoutError, ValueError):
                break
        if got.get("status") in ("Failed", "Canceled"):
            raise MailFailed(f"mail {got.get('status')} {(got.get('error') or {}).get('code', '')}")
        return f"{op} {got.get('status', 'Running')}"


class DryMail:
    """For a desk run: sends nothing. Writes the message to a file if one is named."""

    def __init__(self, to: list[str], path: str = ""):
        self.to, self.path = to, path

    def send(self, subject: str, text: str, reply_to: str) -> str:
        if self.path:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(f"To: {', '.join(self.to)}\nReply-To: {reply_to}\nSubject: {subject}\n\n{text}\n\f\n")
        return "dry-run"


def log(event: str, **more) -> None:
    print(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": event, **more}), flush=True)


class Service:
    def __init__(self, mail, limits: Limits, origins: set[str]):
        self.mail, self.limits, self.origins = mail, limits, origins

    def apply(self, origin: str, ip: str, content_type: str, raw: bytes) -> tuple[int, dict]:
        try:
            if origin not in self.origins:
                raise Refused(403, "origin")
            if content_type.split(";")[0].strip().lower() != "application/json":
                raise Refused(415, "type")
            try:
                body = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                raise Refused(400, "json") from None
            if not isinstance(body, dict):
                raise Refused(400, "json")
            if body.get("_gotcha"):
                log("trap")  # a form-filling robot: told it worked, nothing sent
                return 200, {"ok": True}
            answers = clean(body)
            digest = hashlib.sha256(json.dumps(answers, sort_keys=True).encode()).hexdigest()
            if self.limits.already(digest):
                log("repeat")
                return 200, {"ok": True}
            self.limits.check(ip)
            subject, text = compose(answers)
            ref = self.mail.send(subject, text, answers["email"])
            self.limits.count(ip, digest)
            log("sent", ref=ref)
            return 200, {"ok": True}
        except Refused as e:
            log("refused", why=e.error, fields=len(e.fields))
            return e.status, {"ok": False, "error": e.error, **({"fields": e.fields} if e.fields else {})}
        except MailFailed as e:
            log("mail-failed", why=str(e))
            return (503 if e.busy else 502), {"ok": False, "error": "mail"}


def handler(service: Service):
    class H(BaseHTTPRequestHandler):
        server_version, sys_version, protocol_version = "lv", "", "HTTP/1.1"
        timeout = 20  # a slow or stalled sender is dropped

        def log_message(self, *_):  # the default line carries the caller's address
            pass

        def _reply(self, status: int, body: dict | None = None):
            data = json.dumps(body).encode() if body is not None else b""
            origin = self.headers.get("Origin", "")
            self.send_response(status)
            if origin in service.origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")
                self.send_header("Access-Control-Max-Age", "86400")
            self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if data:
                self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self._reply(204 if self.path == "/apply" else 404)

        def do_GET(self):  # the page calls this to wake the service before the send
            self._reply(200, {"ok": True}) if self.path == "/healthz" else self._reply(404)

        def do_POST(self):
            if self.path != "/apply":
                return self._reply(404)
            try:
                size = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return self._reply(411, {"ok": False, "error": "length"})
            if size < 2 or size > MAX_BODY:
                self.close_connection = True
                return self._reply(413, {"ok": False, "error": "size"})
            raw = self.rfile.read(size)
            # The platform's front door adds the caller as the last entry.
            ip = self.headers.get("X-Forwarded-For", "").split(",")[-1].strip() or self.client_address[0]
            status, body = service.apply(self.headers.get("Origin", ""), ip, self.headers.get("Content-Type", ""), raw)
            self._reply(status, body)

    return H


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # the default prints the caller's address
        log("dropped", why=type(sys.exc_info()[1]).__name__)


def from_env() -> Service:
    to = [a.strip() for a in os.environ.get("MAIL_TO", "").split(",") if a.strip()]
    origins = {o.strip().rstrip("/") for o in os.environ.get(
        "ALLOWED_ORIGINS", "https://levenhall.com,https://www.levenhall.com").split(",") if o.strip()}
    if not to or not all(EMAIL.match(a) for a in to):
        sys.exit("MAIL_TO must list the addresses applications go to.")
    if os.environ.get("MAIL_DRY_RUN") == "1":
        mail = DryMail(to, os.environ.get("MAIL_DRY_RUN_FILE", ""))
    else:
        endpoint, sender = os.environ.get("ACS_ENDPOINT", ""), os.environ.get("MAIL_FROM", "")
        if not endpoint.startswith("https://") or not EMAIL.match(sender):
            sys.exit("ACS_ENDPOINT and MAIL_FROM must be set (or MAIL_DRY_RUN=1 for a desk run).")
        mail = AcsMail(endpoint, sender, to)
    limits = Limits(int(os.environ.get("LIMIT_PER_SENDER_HOUR", "3")),
                    int(os.environ.get("LIMIT_PER_HOUR", "8")),
                    int(os.environ.get("LIMIT_PER_DAY", "40")))
    return Service(mail, limits, origins)


if __name__ == "__main__":
    svc = from_env()
    port = int(os.environ.get("PORT", "8080"))
    log("start", dry_run=isinstance(svc.mail, DryMail), recipients=len(svc.mail.to), origins=len(svc.origins))
    Server((os.environ.get("HOST", "0.0.0.0"), port), handler(svc)).serve_forever()
