from coldreach import config


def test_scopes():
    assert config.SCOPES == [
        "https://www.googleapis.com/auth/gmail.send",
        "https://www.googleapis.com/auth/gmail.readonly",
    ]


def test_app_dir_under_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    import importlib
    importlib.reload(config)
    assert str(config.APP_DIR).startswith(str(tmp_path))
