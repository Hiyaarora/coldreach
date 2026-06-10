"""Generate a personalized AI-Engineer cold email (Groq) + validate it."""
import html as _html
from . import config
from .profile import signature

# Tasteful set of phrases to bold in the HTML version (kept short on purpose —
# over-bolding looks spammy). Edit this list to change what gets highlighted.
KEY_PHRASES = (
    "AI Engineer",
    "LLM-powered tools and agents in Python",
    "AI-structured Jira bug reports",
    "Google Sheets",
    "evaluation suite that scores the model's accuracy",
    "AI engineering full-time",
)


def _to_html(plain: str) -> str:
    """Plain body -> simple HTML with key phrases bolded (plain-text stays the fallback)."""
    esc = _html.escape(plain, quote=False)
    for phrase in KEY_PHRASES:
        ep = _html.escape(phrase, quote=False)
        esc = esc.replace(ep, f"<b>{ep}</b>")
    return "<div style=\"font-family:Arial,sans-serif;font-size:14px\">" + \
           esc.replace("\n", "<br>") + "</div>"

_BANNED = ("hope this email finds you well", "hope this finds you well",
           "quick question", "valuable asset", "esteemed organization",
           "to whom it may concern")
_MAX_WORDS = 170

SUBJECT = "Application for AI Engineer — Hiya Arora (Python, LLMs)"


def checklist(email: dict) -> list:
    """Cheap pre-send checks; returns a list of human-readable issues (empty = ok)."""
    issues = []
    body = email.get("body", "")
    subject = email.get("subject", "")
    low = body.lower()
    for phrase in _BANNED:
        if phrase in low or phrase in subject.lower():
            issues.append(f"Banned phrase: '{phrase}'")
    words = len(body.split())
    if words > _MAX_WORDS:
        issues.append(f"Body too long: {words} words (max {_MAX_WORDS})")
    if not subject.strip():
        issues.append("Missing subject")
    if "resume" not in low:
        issues.append("Body doesn't mention the resume")
    return issues


def build_email(contact: dict, profile: dict, hook: str) -> dict:
    """Assemble the final email from the fixed template + the per-company hook.

    Returns {subject, body (plain text), html (bolded key terms)}.
    """
    greeting = f"Hi {contact['hr_name'].split()[0]}," if contact.get("hr_name") else "Hi there,"
    body = (
        f"{greeting}\n\n"
        f"{hook.strip()}\n\n"
        f"At {profile['current_company']} ({profile['months']} months) I do "
        f"{profile['day_job']}. Alongside that, driven by my own interest in AI, I build "
        f"LLM-powered tools and agents in Python. {profile['proof']} "
        f"Moving into AI engineering full-time is what I'm focused on now.\n\n"
        f"I'd love to be considered for {profile['target_role']} roles at "
        f"{contact['company']}, and I'm happy to jump on a quick 15-minute chat if "
        f"there's a fit. My resume is attached — thank you for your time!\n\n"
        f"{signature()}"
    )
    return {"subject": SUBJECT, "body": body, "html": _to_html(body)}


def _hook_prompt(company: str) -> str:
    return (
        "Write ONE warm, specific sentence (max 30 words) to open a cold job email to a "
        f"recruiter at '{company}'. Reference what {company} actually does or a known "
        "product, and connect it to the writer's interest in AI engineering. "
        "Do NOT greet, do NOT use 'I hope this finds you well', no flattery cliches. "
        "Return ONLY the sentence."
    )


def company_hook(company: str, client=None) -> str:
    """Ask Groq for the one company-specific opening line. `client` injectable for tests."""
    if client is None:
        from groq import Groq
        if not config.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY not set. Add it to your .env.")
        client = Groq(api_key=config.GROQ_API_KEY)
    resp = client.chat.completions.create(
        model=config.GROQ_MODEL,
        messages=[{"role": "user", "content": _hook_prompt(company)}],
        temperature=0.7, max_tokens=80,
    )
    return resp.choices[0].message.content.strip().strip('"')
