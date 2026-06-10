"""A tiny terminal spinner to show the agent is busy during slow calls."""
import itertools
import sys
import threading
import time


class Spinner:
    """Animate a spinner on a background thread while a blocking call runs.

    Usage:
        with Spinner("Researching Acme"):
            do_slow_thing()

    Falls back to a single printed line when output isn't a TTY (e.g. tests,
    piped output) so it never spews control characters into logs.
    """

    FRAMES = "|/-\\"

    def __init__(self, message, stream=sys.stdout, interval=0.1):
        self.message = message
        self.stream = stream
        self.interval = interval
        self._stop = threading.Event()
        self._thread = None

    def __enter__(self):
        if not getattr(self.stream, "isatty", lambda: False)():
            self.stream.write(f"{self.message}...\n")
            self.stream.flush()
            return self
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()
        return self

    def _spin(self):
        for frame in itertools.cycle(self.FRAMES):
            if self._stop.is_set():
                break
            self.stream.write(f"\r{frame} {self.message}...")
            self.stream.flush()
            time.sleep(self.interval)

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread:
            self._thread.join()
            self.stream.write("\r" + " " * (len(self.message) + 6) + "\r")
            self.stream.flush()
        return False


def with_spinner(message, fn, *args, **kwargs):
    """Run fn(*args, **kwargs) under a spinner and return its result."""
    with Spinner(message):
        return fn(*args, **kwargs)
