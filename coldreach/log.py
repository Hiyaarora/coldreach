"""CSV sent-log so no recruiter is emailed twice."""
import csv
from datetime import datetime, timezone
from . import config

_FIELDS = ["timestamp", "company", "email", "subject", "status"]


def load() -> list:
    if not config.LOG_FILE.exists():
        return []
    with open(config.LOG_FILE, newline="") as fh:
        return list(csv.DictReader(fh))


def already_sent(email: str) -> bool:
    return any(r["email"].lower() == email.lower() and r["status"] == "sent"
               for r in load())


def record(company: str, email: str, subject: str, status: str) -> None:
    config.ensure_app_dir()
    new = not config.LOG_FILE.exists()
    with open(config.LOG_FILE, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=_FIELDS)
        if new:
            w.writeheader()
        w.writerow({"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "company": company, "email": email, "subject": subject, "status": status})
