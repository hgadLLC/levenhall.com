"""Run with: python3 -m unittest -v   (from this folder). Sends nothing."""

import json
import re
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import app

app.log = lambda *a, **k: None  # the tests read results, not the log

SITE = "https://levenhall.com"
GOOD = {
    "Company": "Northwind Sensing", "Website": "https://northwind-sensing.co.uk", "Country": "United Kingdom",
    "Year founded": "2019", "Sector": "ISR",
    "What it does": "Passive radar that tracks small drones.\nFielded on two ranges.", "Stage": "In production",
    "People on the team": "34", "Customers today": "One airport operator.",
    "What they want from the US": "A first US customer.", "US presence today": "None yet", "Raising now": "No",
    "Name": "Sample Applicant", "Role": "Chief executive", "email": "sample.applicant@example.com",
}


class Outbox:
    def __init__(self, fail=None):
        self.sent, self.fail, self.to = [], fail, ["a@example.com", "b@example.com"]

    def send(self, subject, text, reply_to):
        if self.fail:
            raise self.fail
        self.sent.append((subject, text, reply_to))
        return "test"


def service(mail=None, **limits):
    limits = {"per_ip_hour": 3, "per_hour": 8, "per_day": 40, **limits}
    return app.Service(mail or Outbox(), app.Limits(**limits), {SITE})


def post(svc, body, origin=SITE, ip="203.0.113.7", ctype="application/json"):
    return svc.apply(origin, ip, ctype, body if isinstance(body, bytes) else json.dumps(body).encode())


class Apply(unittest.TestCase):
    def test_a_good_application_is_sent_once_to_the_set_recipients(self):
        svc = service()
        status, body = post(svc, GOOD)
        self.assertEqual((status, body), (200, {"ok": True}))
        subject, text, reply_to = svc.mail.sent[0]
        self.assertEqual(subject, "Ventures application: Northwind Sensing")
        self.assertEqual(reply_to, "sample.applicant@example.com")
        self.assertIn("Work email: sample.applicant@example.com", text)
        self.assertIn("What it does:\nPassive radar that tracks small drones.\nFielded on two ranges.", text)
        self.assertLess(text.index("THE COMPANY"), text.index("THE APPLICANT"))

    def test_recipients_never_come_from_the_request(self):
        svc = service()
        post(svc, {**GOOD, "to": "attacker@example.net", "MAIL_TO": "attacker@example.net", "cc": "x@example.net"})
        self.assertNotIn("attacker", json.dumps(svc.mail.sent))
        self.assertEqual(svc.mail.to, ["a@example.com", "b@example.com"])

    def test_the_same_answers_twice_send_one_message(self):
        svc = service()
        self.assertEqual(post(svc, GOOD)[0], 200)
        self.assertEqual(post(svc, GOOD)[0], 200)
        self.assertEqual(len(svc.mail.sent), 1)

    def test_a_missing_answer_is_named_and_nothing_is_sent(self):
        svc = service()
        status, body = post(svc, {k: v for k, v in GOOD.items() if k != "Country"})
        self.assertEqual((status, body["fields"]), (422, ["Country"]))
        self.assertEqual(svc.mail.sent, [])

    def test_raising_needs_the_round(self):
        self.assertEqual(post(service(), {**GOOD, "Raising now": "Yes"})[1]["fields"], ["Round"])
        self.assertEqual(post(service(), {**GOOD, "Raising now": "Yes", "Round": "USD 5m by June"})[0], 200)

    def test_bad_email_long_answers_and_wrong_types_are_refused(self):
        for change in ({"email": "not-an-address"}, {"email": "a@b.co\nBcc: x@example.net"},
                       {"Company": "x" * 121}, {"What it does": "x" * 601}, {"Company": ["a"]}, {"Sector": 3}):
            with self.subTest(change=change):
                svc = service()
                self.assertEqual(post(svc, {**GOOD, **change})[0], 422)
                self.assertEqual(svc.mail.sent, [])

    def test_line_breaks_cannot_reach_the_subject(self):
        svc = service()
        post(svc, {**GOOD, "Company": "Acme\r\nBcc: someone@example.net"})
        self.assertNotRegex(svc.mail.sent[0][0], r"[\r\n]")

    def test_other_sites_wrong_types_and_broken_bodies_are_refused(self):
        self.assertEqual(post(service(), GOOD, origin="https://example.net")[0], 403)
        self.assertEqual(post(service(), GOOD, origin="")[0], 403)
        self.assertEqual(post(service(), GOOD, ctype="text/plain")[0], 415)
        self.assertEqual(post(service(), b"{not json")[0], 400)
        self.assertEqual(post(service(), b"[1,2]")[0], 400)

    def test_the_trap_field_gets_a_yes_and_no_mail(self):
        svc = service()
        self.assertEqual(post(svc, {**GOOD, "_gotcha": "1-800-FAX"}), (200, {"ok": True}))
        self.assertEqual(svc.mail.sent, [])

    def test_limits_per_sender_and_in_all(self):
        svc = service(per_ip_hour=2)
        for n in range(2):
            self.assertEqual(post(svc, {**GOOD, "Company": f"Co {n}"})[0], 200)
        self.assertEqual(post(svc, {**GOOD, "Company": "Co 2"})[0], 429)
        self.assertEqual(post(svc, {**GOOD, "Company": "Co 3"}, ip="203.0.113.8")[0], 200)
        svc = service(per_hour=1)
        self.assertEqual(post(svc, GOOD, ip="198.51.100.1")[0], 200)
        self.assertEqual(post(svc, {**GOOD, "Company": "Other"}, ip="198.51.100.2")[0], 429)

    def test_a_mail_failure_is_told_and_not_counted(self):
        svc = service(Outbox(fail=app.MailFailed("mail Failed EmailDropped")))
        self.assertEqual(post(svc, GOOD), (502, {"ok": False, "error": "mail"}))
        self.assertEqual(post(service(Outbox(fail=app.MailFailed("send refused 429", busy=True))), GOOD)[0], 503)
        svc.mail.fail = None
        self.assertEqual(post(svc, GOOD)[0], 200)  # the retry goes out: the failure was not kept as "sent"
        self.assertEqual(len(svc.mail.sent), 1)


class OverHttp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svc = service()
        cls.httpd = app.Server(("127.0.0.1", 0), app.handler(cls.svc))
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def call(self, method, path, body=None, headers=None):
        req = urllib.request.Request(self.base + path, data=body, method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, dict(e.headers), e.read()

    def test_the_browser_exchange(self):
        status, headers, _ = self.call("OPTIONS", "/apply", headers={
            "Origin": SITE, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
        self.assertEqual((status, headers["Access-Control-Allow-Origin"]), (204, SITE))
        status, headers, body = self.call("POST", "/apply", json.dumps(GOOD).encode(),
                                          {"Origin": SITE, "Content-Type": "application/json"})
        self.assertEqual((status, json.loads(body)), (200, {"ok": True}))
        self.assertEqual(headers["Access-Control-Allow-Origin"], SITE)
        self.assertNotIn("Python", headers.get("Server", ""))

    def test_another_site_gets_no_permission_header(self):
        status, headers, _ = self.call("POST", "/apply", json.dumps(GOOD).encode(),
                                       {"Origin": "https://example.net", "Content-Type": "application/json"})
        self.assertEqual(status, 403)
        self.assertNotIn("Access-Control-Allow-Origin", headers)

    def test_size_paths_and_wake_call(self):
        big = json.dumps({**GOOD, "pad": "x" * app.MAX_BODY}).encode()
        self.assertEqual(self.call("POST", "/apply", big, {"Origin": SITE, "Content-Type": "application/json"})[0], 413)
        self.assertEqual(self.call("POST", "/other", b"{}", {"Origin": SITE})[0], 404)
        self.assertEqual(self.call("GET", "/")[0], 404)
        self.assertEqual(self.call("GET", "/healthz")[0], 200)

    def test_a_dropped_connection_leaves_no_address_in_the_log(self):
        import contextlib, io, socket
        seen = []
        keep, app.log = app.log, lambda event, **more: seen.append((event, more))
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                s = socket.create_connection(self.httpd.server_address)
                s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00")
                s.send(b"POST /apply HTTP/1.1\r\nContent-Length: 50\r\n\r\n{")
                s.close()  # reset mid-request
                import time; time.sleep(0.3)
        finally:
            app.log = keep
        self.assertNotIn("127.0.0.1", err.getvalue() + json.dumps(seen))


class InStepWithTheForm(unittest.TestCase):
    def test_every_question_on_the_form_is_known_here_with_the_same_limit(self):
        page = (Path(__file__).parents[2] / "src/pages/ventures/apply.astro").read_text()
        fieldsets = page[page.index("<fieldset"):page.rindex("</fieldset>")]
        on_form = {}
        for tag in re.findall(r"<(?:input|select|textarea)\b[^>]*>", fieldsets):
            name = re.search(r'name="([^"]+)"', tag).group(1)
            longest = re.search(r'maxlength="(\d+)"', tag)
            on_form[name] = (int(longest.group(1)) if longest else None, " required" in tag)
        here = {n: (longest, needed) for _, fs in app.GROUPS for n, longest, needed, _ in fs}
        self.assertEqual(list(on_form), list(here))
        for name, (longest, needed) in on_form.items():
            if longest is not None:
                self.assertEqual(longest, here[name][0], name)
            self.assertEqual(needed, here[name][1], name)


if __name__ == "__main__":
    unittest.main()
