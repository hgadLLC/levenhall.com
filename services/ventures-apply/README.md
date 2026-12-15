# Ventures application endpoint

levenhall.com is a static site. The form at `/ventures/apply` posts each
application here, and this service emails it to the partners.

- `app.py`: the whole service. Python standard library only.
- `test_app.py`: `python3 -m unittest` from this folder. Sends nothing.
- `Dockerfile`: the image that runs on Azure Container Apps.
- `deploy.sh`: creates or updates everything on Azure. `REGISTRY=<name> MAIL_TO=a@x,b@y ./deploy.sh`

## What it does with an application

1. Refuses anything not posted by the site's own pages, anything over 16 KB,
   and any answer that is missing or too long.
2. Emails the answers, as plain text, to the addresses in `MAIL_TO`. The reply
   address is the applicant's, so a reply goes to them.
3. Tells the page it worked only once the mail service has taken the message.
   If it has not, the page offers the applicant their own email instead.

It keeps nothing. There is no database and no file. The log records outcomes
(sent, refused, failed) and never an answer, a name or an address.

## Settings

| Name | Meaning |
| --- | --- |
| `MAIL_TO` | Who receives applications, comma-separated. Never taken from a request. |
| `MAIL_FROM` | The sending address on the mail service's domain. |
| `ACS_ENDPOINT` | The Communication Services resource. The app signs in as its own identity; there is no key. |
| `ALLOWED_ORIGINS` | Sites whose pages may post. Default: levenhall.com and www.levenhall.com. |
| `LIMIT_PER_SENDER_HOUR`, `LIMIT_PER_HOUR`, `LIMIT_PER_DAY` | 3, 8 and 40 by default. The Azure-managed mail domain itself allows 10 an hour. |
| `MAIL_DRY_RUN=1` | For a desk run: sends nothing. `MAIL_DRY_RUN_FILE` names a file to write the message to. |

## Turning it off

`az containerapp ingress disable --name ventures-apply --resource-group rg-levenhall-site`
stops it taking applications. The form then offers each applicant their own email.
