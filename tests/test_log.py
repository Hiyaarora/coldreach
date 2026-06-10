from coldreach import log, config


def test_record_and_load(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LOG_FILE", tmp_path / "log.csv")
    assert log.already_sent("a@x.com") is False
    log.record("Acme", "a@x.com", "Subject", "sent")
    assert log.already_sent("a@x.com") is True
    assert log.already_sent("b@x.com") is False
    rows = log.load()
    assert rows[0]["email"] == "a@x.com" and rows[0]["status"] == "sent"
