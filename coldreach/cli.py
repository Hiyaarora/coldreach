"""CLI for coldreach."""
import argparse
import os
import subprocess
import tempfile
import time
from . import auth, config, contacts, log, writer
from .profile import PROFILE
from .spinner import Spinner


def _require_groq() -> bool:
    if not config.GROQ_API_KEY:
        print("GROQ_API_KEY is not set. Add it to your .env (free key at console.groq.com).")
        return False
    return True


def _edit(body: str) -> str:
    editor = os.environ.get("EDITOR", "nano")
    with tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False) as fh:
        fh.write(body)
        path = fh.name
    try:
        subprocess.run([editor, path])
        with open(path) as fh:
            return fh.read().strip()
    finally:
        os.unlink(path)


def cmd_login(args):
    auth.login()
    print("Login successful. Token stored in ~/.coldreach/")


def _do_draft(sheet, resume, company=None, send_all=False, max_n=None):
    """Shared drafting engine used by both the menu and the --flag CLI."""
    if not _require_groq():
        return
    if not sheet:
        print("No sheet given.")
        return
    if not resume:
        print("No resume given.")
        return
    if not os.path.exists(resume):
        print(f"Resume not found: {resume}")
        return
    if not os.path.exists(sheet):
        print(f"Sheet not found: {sheet}")
        return
    rows = contacts.load_contacts(sheet)
    if company:
        rows = contacts.filter_by_company(rows, company)
        if not rows:
            print(f"No contact found for a company matching '{company}'.")
            return
        print(f"Found {len(rows)} contact(s) for '{company}'.")
    else:
        print(f"Loaded {len(rows)} contacts from {sheet}")
    from . import outreach, gmail_client
    config.ensure_app_dir()
    with Spinner("Connecting to Gmail"):
        service = auth.gmail_service()

    def hook_fn(co):
        with Spinner(f"Researching {co}"):
            return writer.company_hook(co)

    def send_fn(to, subj, body, att, html):
        with Spinner(f"Sending to {to}"):
            return gmail_client.send_email(service, to, subj, body, att, html=html)

    if send_all and not company:
        outreach.run_send_all(
            rows, PROFILE, resume_path=resume,
            hook_fn=hook_fn, send_fn=send_fn, confirm_fn=input,
            preview_path=str(config.APP_DIR / "last_preview.txt"),
            delay_fn=lambda: time.sleep(8), max_n=max_n,
        )
        return

    def next_count(remaining):
        raw = input(
            f"\n{remaining} contact(s) left. How many next? "
            "(enter a number, or press Enter to stop): ").strip()
        if not raw:
            return 0
        try:
            return int(raw)
        except ValueError:
            return 0

    result = outreach.run(
        rows, PROFILE, resume_path=resume,
        hook_fn=hook_fn, send_fn=send_fn,
        prompt_fn=input, edit_fn=_edit, max_n=max_n,
        next_fn=next_count,
    )
    print(f"\nSent {result['sent']}, skipped {result['skipped']}.")


def cmd_draft(args):
    _do_draft(
        args.sheet, args.resume,
        company=args.company, send_all=args.send_all, max_n=args.max,
    )


def cmd_status(args):
    rows = log.load()
    sent = sum(1 for r in rows if r["status"] == "sent")
    print(f"Outreach log: {len(rows)} entries | sent {sent} | skipped {len(rows) - sent}")


def cmd_menu(args):
    """Interactive wizard: ask for resume + sheet, then pick an action with arrows."""
    import questionary

    def _cancelled(val):  # questionary returns None on Esc/Ctrl+C
        if val is None:
            print("\nCancelled. Bye!")
            return True
        return False

    print("\ncoldreach — recruiter cold emails\n")
    resume = questionary.path("Resume:").ask()
    if _cancelled(resume):
        return
    sheet = questionary.path("Excel sheet:").ask()
    if _cancelled(sheet):
        return
    resume, sheet = os.path.expanduser(resume.strip()), os.path.expanduser(sheet.strip())

    action = questionary.select(
        "What do you want to do?  (use ↑ ↓ then Enter)",
        choices=[
            questionary.Choice("Send all — preview every email, then send", value="all"),
            questionary.Choice("One company — draft for a single company", value="company"),
            questionary.Choice("Some emails — do a chosen number", value="number"),
            questionary.Choice("Status — view your log", value="status"),
        ],
    ).ask()
    if _cancelled(action):
        return

    if action == "status":
        cmd_status(args)
    elif action == "all":
        _do_draft(sheet, resume, send_all=True)
    elif action == "company":
        company = questionary.text("Company name:").ask()
        if _cancelled(company) or not company.strip():
            print("No company entered.")
            return
        _do_draft(sheet, resume, company=company.strip())
    elif action == "number":
        raw = questionary.text(
            "How many emails?",
            validate=lambda v: v.strip().isdigit() or "Enter a whole number",
        ).ask()
        if _cancelled(raw):
            return
        _do_draft(sheet, resume, max_n=int(raw))


def build_parser():
    p = argparse.ArgumentParser(prog="coldreach", description="Personalized recruiter cold emails")
    p.set_defaults(func=cmd_menu)  # `coldreach` with no subcommand -> interactive menu
    sub = p.add_subparsers(dest="command")
    sub.add_parser("menu", help="Interactive wizard (default)").set_defaults(func=cmd_menu)
    sub.add_parser("login", help="Authenticate with Google").set_defaults(func=cmd_login)
    d = sub.add_parser("draft", help="Draft + approve + send cold emails")
    d.add_argument("--sheet", help="Path to the recruiter .xlsx (default: SHEET_PATH in .env)")
    d.add_argument("--resume", help="Path to the resume PDF (default: RESUME_PATH in .env)")
    d.add_argument("--max", type=int, default=None, help="Max emails this run")
    d.add_argument("--send-all", action="store_true", dest="send_all",
                   help="Preview ALL drafts first, then send them all after one 'SEND' confirmation (rate-limited)")
    d.add_argument("--company", help="Draft for ONE company by name (preview -> approve/edit/skip)")
    d.set_defaults(func=cmd_draft)
    sub.add_parser("status", help="Show outreach log summary").set_defaults(func=cmd_status)
    return p


def main():
    args = build_parser().parse_args()
    try:
        args.func(args)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled. Nothing further was sent. Bye!")
        raise SystemExit(0)
