"""Orchestrate: per un-sent contact -> hook -> build -> approve/edit/skip -> send -> log."""
from . import log, writer


def run(contacts, profile, resume_path, hook_fn, send_fn, prompt_fn,
        edit_fn=None, max_n=None, next_fn=None, out=print) -> dict:
    """Drive the outreach loop. All I/O is injected so this is unit-testable.

    hook_fn(company)->str, send_fn(to,subject,body,attachment)->None,
    prompt_fn(msg)->'a'/'e'/'s', edit_fn(body)->str.
    next_fn(remaining:int)->int: after a batch, how many to do next (0 = stop).
    Only loops when next_fn is provided; without it, runs one pass of max_n.
    """
    done = skipped = 0
    batch = max_n
    while True:
        todo = [c for c in contacts if not log.already_sent(c["email"])]
        if not todo:
            out("\nNo un-sent contacts left.")
            break
        if batch:
            todo = todo[:batch]
        for c in todo:
            hook = hook_fn(c["company"])
            email = writer.build_email(c, profile, hook)
            out("\n" + "=" * 60)
            out(f"To: {c['hr_name']} <{c['email']}>  ({c['company']})")
            out(f"Subject: {email['subject']}\n")
            out(email["body"])
            for issue in writer.checklist(email):
                out(f"  ! {issue}")
            choice = prompt_fn("[a]pprove & send / [e]dit / [s]kip? ").strip().lower()
            if choice == "e" and edit_fn:
                email["body"] = edit_fn(email["body"])
            elif choice != "a":
                log.record(c["company"], c["email"], email["subject"], "skipped")
                skipped += 1
                continue
            send_fn(c["email"], email["subject"], email["body"], resume_path, email.get("html"))
            log.record(c["company"], c["email"], email["subject"], "sent")
            done += 1
        remaining = sum(1 for c in contacts if not log.already_sent(c["email"]))
        if remaining == 0 or next_fn is None:
            break
        n = next_fn(remaining)
        if not n or n <= 0:
            out("Stopped.")
            break
        batch = n
    return {"sent": done, "skipped": skipped}


def run_send_all(contacts, profile, resume_path, hook_fn, send_fn, confirm_fn,
                 preview_path=None, delay_fn=None, max_n=None, out=print) -> dict:
    """Generate ALL un-sent emails, write a preview, then send them all after ONE
    confirmation (type SEND). Rate-limited via delay_fn between sends."""
    todo = [c for c in contacts if not log.already_sent(c["email"])]
    if max_n:
        todo = todo[:max_n]
    drafts = [(c, writer.build_email(c, profile, hook_fn(c["company"]))) for c in todo]
    if not drafts:
        out("No un-sent contacts left.")
        return {"sent": 0, "cancelled": False}

    # PREVIEW FIRST — print every full email to the terminal (and save a copy).
    blocks = []
    for i, (c, email) in enumerate(drafts, 1):
        warns = writer.checklist(email)
        wline = ("\n  !! " + "; ".join(warns)) if warns else ""
        block = (f"=== [{i}/{len(drafts)}] {c['company']} <{c['email']}> ===\n"
                 f"Subject: {email['subject']}\n\n{email['body']}{wline}")
        blocks.append(block)
        out("\n" + block)
    if preview_path:
        with open(preview_path, "w") as fh:
            fh.write("\n\n".join(blocks))
        out(f"\n(Full preview also saved to: {preview_path})")

    # ...then, only after the preview, offer to send.
    out(f"\nAll {len(drafts)} emails previewed above.")
    confirm = confirm_fn(f"Type SEND to send all {len(drafts)} now (anything else cancels): ").strip()
    if confirm != "SEND":
        out("Cancelled — nothing sent.")
        return {"sent": 0, "cancelled": True}

    sent = 0
    for c, email in drafts:
        send_fn(c["email"], email["subject"], email["body"], resume_path, email.get("html"))
        log.record(c["company"], c["email"], email["subject"], "sent")
        sent += 1
        out(f"  sent -> {c['company']}")
        if delay_fn:
            delay_fn()
    out(f"\nSent {sent} emails.")
    return {"sent": sent, "cancelled": False}
