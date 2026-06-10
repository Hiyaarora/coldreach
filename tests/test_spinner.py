import io
from coldreach.spinner import Spinner, with_spinner


def test_with_spinner_returns_value():
    assert with_spinner("working", lambda: 42) == 42


def test_with_spinner_passes_args():
    assert with_spinner("working", lambda a, b: a + b, 2, 3) == 5


def test_non_tty_prints_message_line():
    buf = io.StringIO()  # StringIO has no isatty -> non-TTY fallback
    with Spinner("Researching Acme", stream=buf):
        pass
    assert "Researching Acme..." in buf.getvalue()
