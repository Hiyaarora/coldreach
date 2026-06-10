"""Google OAuth (Desktop flow) with Fernet-encrypted token storage."""
import json
import os
from cryptography.fernet import Fernet
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from . import config


def _fernet() -> Fernet:
    config.ensure_app_dir()
    if not config.KEY_FILE.exists():
        config.KEY_FILE.write_bytes(Fernet.generate_key())
        os.chmod(config.KEY_FILE, 0o600)
    return Fernet(config.KEY_FILE.read_bytes())


def _save_encrypted(payload: dict) -> None:
    config.ensure_app_dir()
    config.TOKEN_FILE.write_bytes(_fernet().encrypt(json.dumps(payload).encode()))
    os.chmod(config.TOKEN_FILE, 0o600)


def _load_encrypted():
    if not config.TOKEN_FILE.exists():
        return None
    return json.loads(_fernet().decrypt(config.TOKEN_FILE.read_bytes()).decode())


def login() -> Credentials:
    flow = InstalledAppFlow.from_client_secrets_file(config.CLIENT_SECRETS_FILE, config.SCOPES)
    creds = flow.run_local_server(port=0)
    _save_encrypted(json.loads(creds.to_json()))
    return creds


def get_credentials() -> Credentials:
    payload = _load_encrypted()
    if payload is None:
        raise RuntimeError("Not logged in. Run: python main.py login")
    creds = Credentials.from_authorized_user_info(payload, config.SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save_encrypted(json.loads(creds.to_json()))
    return creds


def gmail_service():
    return build("gmail", "v1", credentials=get_credentials())
