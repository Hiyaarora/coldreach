import base64
from unittest.mock import MagicMock
from coldreach import gmail_client


def test_send_email_builds_message_with_attachment(tmp_path):
    resume = tmp_path / "resume.pdf"; resume.write_bytes(b"%PDF-1.4 fake")
    svc = MagicMock()
    send = svc.users.return_value.messages.return_value.send
    send.return_value.execute.return_value = {"id": "sent1"}
    out = gmail_client.send_email(svc, "to@x.com", "Subj", "Body text", str(resume))
    assert out == {"id": "sent1"}
    raw = send.call_args.kwargs["body"]["raw"]
    decoded = base64.urlsafe_b64decode(raw).decode(errors="replace")
    assert "to@x.com" in decoded and "Subj" in decoded and "resume.pdf" in decoded


def test_send_email_without_attachment():
    svc = MagicMock()
    svc.users.return_value.messages.return_value.send.return_value.execute.return_value = {"id": "s2"}
    assert gmail_client.send_email(svc, "to@x.com", "S", "B", None) == {"id": "s2"}


def test_send_email_includes_html_alternative():
    svc = MagicMock()
    send = svc.users.return_value.messages.return_value.send
    send.return_value.execute.return_value = {"id": "s3"}
    gmail_client.send_email(svc, "to@x.com", "S", "plain body", None,
                            html="<div><b>AI Engineer</b> body</div>")
    raw = send.call_args.kwargs["body"]["raw"]
    decoded = base64.urlsafe_b64decode(raw).decode(errors="replace")
    assert "text/html" in decoded and "<b>AI Engineer</b>" in decoded
    assert "plain body" in decoded                              # plain fallback kept
