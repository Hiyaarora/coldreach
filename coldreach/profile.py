"""Hiya's fixed pitch — the static facts every email uses."""

PROFILE = {
    "name": "Hiya Arora",
    "role": "Software Test Engineer",
    "current_company": "Salescode.ai",
    "months": 9,
    "phone": "+91 9466326125",
    "email": "hiyaarora08@gmail.com",
    "linkedin": "linkedin.com/in/hiya-arora-5a0918288",
    "github": "github.com/HiyaArora",
    "target_role": "AI Engineer",
    "day_job": "QA automation with Playwright",
    "proof": ("One is a command-line tool for QA engineers that files AI-structured "
              "Jira bug reports, exports bug sheets to Google Sheets, and manages "
              "issues without leaving the terminal — saving the team hours of manual "
              "work. I've also built a Gmail-to-Sheets job tracker with an evaluation "
              "suite that scores the model's accuracy."),
    "stack": "Python, SQL, FastAPI, and RAG/LLM tooling",
    "availability": "weekday evenings or weekends",
}


def signature() -> str:
    p = PROFILE
    return (f"Thanks & regards,\n{p['name']}\n"
            f"{p['phone']} · {p['email']}")
