"""Gmail send with an optional file attachment."""
import base64
import mimetypes
import os
from email.message import EmailMessage

_RETRIES = 3


def send_email(service, to: str, subject: str, body: str, attachment_path=None,
               html=None) -> dict:
    msg = EmailMessage()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)                       # plain-text fallback
    if html:
        msg.add_alternative(html, subtype="html")
    if attachment_path:
        ctype, _ = mimetypes.guess_type(attachment_path)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        with open(attachment_path, "rb") as fh:
            msg.add_attachment(fh.read(), maintype=maintype, subtype=subtype,
                               filename=os.path.basename(attachment_path))
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return (service.users().messages()
            .send(userId="me", body={"raw": raw})
            .execute(num_retries=_RETRIES))
