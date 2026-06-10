from coldreach import writer
from coldreach.profile import PROFILE

GOOD = {"subject": "Application for AI Engineer — Hiya Arora (Python, LLMs)",
        "body": "Hi Gazala,\n\nHoneywell line.\n\nI build AI tools.\n\nResume attached. Open to a chat?\n\nBest,\nHiya"}


def test_checklist_passes_good_email():
    assert writer.checklist(GOOD) == []


def test_checklist_flags_banned_phrase():
    bad = {**GOOD, "body": "Hi,\n\nI hope this email finds you well.\n\nResume attached."}
    issues = writer.checklist(bad)
    assert any("hope this" in i.lower() for i in issues)


def test_checklist_flags_missing_resume_mention():
    bad = {**GOOD, "body": "Hi Gazala,\n\nHoneywell line.\n\nOpen to a chat?\n\nBest,\nHiya"}
    assert any("resume" in i.lower() for i in writer.checklist(bad))


def test_checklist_flags_too_long():
    bad = {**GOOD, "body": "resume " + "word " * 200}
    assert any("long" in i.lower() for i in writer.checklist(bad))


def test_build_email_fills_dynamic_parts():
    contact = {"company": "Honeywell", "hr_name": "Gazala", "email": "g@h.com"}
    email = writer.build_email(contact, PROFILE,
                               hook="Honeywell Forge's applied-AI work is why I'm reaching out.")
    assert email["subject"] == "Application for AI Engineer — Hiya Arora (Python, LLMs)"
    assert email["body"].startswith("Hi Gazala,")
    assert "Honeywell Forge" in email["body"]                 # hook inserted
    assert "Honeywell" in email["body"]                        # company in the ask
    assert "driven by my own interest in AI" in email["body"]  # passion framing (static)
    assert "Thanks & regards," in email["body"]                # signature


def test_build_email_html_bolds_key_terms():
    contact = {"company": "Honeywell", "hr_name": "Gazala", "email": "g@h.com"}
    email = writer.build_email(contact, PROFILE, hook="Honeywell hook.")
    html = email["html"]
    assert "<b>AI Engineer</b>" in html
    assert "<b>LLM-powered tools and agents in Python</b>" in html
    assert "<br>" in html                                       # newlines -> <br>
    # plain body has no HTML tags
    assert "<b>" not in email["body"]
    assert writer.checklist(email) == []                       # passes its own checklist


def test_build_email_handles_missing_hr_name():
    contact = {"company": "Acme", "hr_name": "", "email": "x@a.com"}
    email = writer.build_email(contact, PROFILE, hook="Acme line.")
    assert email["body"].startswith("Hi there,")
