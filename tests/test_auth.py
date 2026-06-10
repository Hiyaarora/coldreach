from coldreach import auth, config


def _iso(tmp_path, mp):
    mp.setattr(config, "APP_DIR", tmp_path)
    mp.setattr(config, "KEY_FILE", tmp_path / "key")
    mp.setattr(config, "TOKEN_FILE", tmp_path / "token.enc")


def test_token_roundtrip(tmp_path, monkeypatch):
    _iso(tmp_path, monkeypatch)
    auth._save_encrypted({"token": "abc"})
    assert auth._load_encrypted() == {"token": "abc"}


def test_load_none_when_absent(tmp_path, monkeypatch):
    _iso(tmp_path, monkeypatch)
    assert auth._load_encrypted() is None
