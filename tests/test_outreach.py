from coldreach import outreach, config
from coldreach.profile import PROFILE


def test_run_sends_approved_skips_seen(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    contacts = [
        {"company": "Honeywell", "hr_name": "Gazala", "email": "g@h.com"},
        {"company": "GitLab", "hr_name": "Sam", "email": "s@g.com"},
    ]
    sent = []
    outreach.run(
        contacts, PROFILE, resume_path="/tmp/r.pdf",
        hook_fn=lambda company: f"{company} hook.",
        send_fn=lambda to, subj, body, att, html: sent.append(to),
        prompt_fn=lambda _m: "a",
        out=lambda *a, **k: None,
    )
    assert sent == ["g@h.com", "s@g.com"]
    sent.clear()
    outreach.run(contacts, PROFILE, "/tmp/r.pdf",
                 hook_fn=lambda c: "x", send_fn=lambda *a: sent.append(a),
                 prompt_fn=lambda _m: "a", out=lambda *a, **k: None)
    assert sent == []


def test_run_batches_with_user_entered_next(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    contacts = [{"company": c, "hr_name": "X", "email": f"{c}@x.com"}
                for c in ("A", "B", "C", "D")]
    sent = []
    # batch 1 (max_n=1) -> A; next_fn says 2 -> B,C; next_fn says 0 -> stop.
    nexts = iter([2, 0])
    res = outreach.run(
        contacts, PROFILE, "/tmp/r.pdf",
        hook_fn=lambda c: "h", send_fn=lambda to, *a: sent.append(to),
        prompt_fn=lambda _m: "a", max_n=1,
        next_fn=lambda remaining: next(nexts),
        out=lambda *a, **k: None,
    )
    assert sent == ["A@x.com", "B@x.com", "C@x.com"] and res["sent"] == 3


def test_send_all_sends_on_confirm(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    contacts = [{"company": "A", "hr_name": "X", "email": "x@a.com"},
                {"company": "B", "hr_name": "Y", "email": "y@b.com"}]
    sent, delays = [], []
    res = outreach.run_send_all(
        contacts, PROFILE, "/tmp/r.pdf",
        hook_fn=lambda c: f"{c} hook.",
        send_fn=lambda to, s, b, a, h: sent.append(to),
        confirm_fn=lambda _m: "SEND",
        preview_path=str(tmp_path / "prev.txt"),
        delay_fn=lambda: delays.append(1),
        out=lambda *a, **k: None,
    )
    assert sent == ["x@a.com", "y@b.com"] and res["sent"] == 2
    assert (tmp_path / "prev.txt").exists()
    assert len(delays) == 2


def test_send_all_cancels_when_not_SEND(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    sent = []
    res = outreach.run_send_all(
        [{"company": "A", "hr_name": "X", "email": "x@a.com"}], PROFILE, "/tmp/r.pdf",
        hook_fn=lambda c: "h", send_fn=lambda *a: sent.append(a),
        confirm_fn=lambda _m: "no", out=lambda *a, **k: None,
    )
    assert sent == [] and res["cancelled"] is True


def test_skip_choice_does_not_send(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    sent = []
    outreach.run([{"company": "A", "hr_name": "X", "email": "x@a.com"}], PROFILE, "/tmp/r.pdf",
                 hook_fn=lambda c: "h", send_fn=lambda *a: sent.append(a),
                 prompt_fn=lambda _m: "s", out=lambda *a, **k: None)
    assert sent == []
