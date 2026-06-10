"""Configuration: env loading, paths, constants."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
]

APP_DIR = Path(os.path.expanduser("~")) / ".coldreach"
KEY_FILE = APP_DIR / "key"
TOKEN_FILE = APP_DIR / "token.enc"
LOG_FILE = APP_DIR / "outreach_log.csv"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
CLIENT_SECRETS_FILE = os.getenv("GOOGLE_CLIENT_SECRETS_FILE", "client_secret.json")


def ensure_app_dir() -> None:
    APP_DIR.mkdir(mode=0o700, exist_ok=True)
