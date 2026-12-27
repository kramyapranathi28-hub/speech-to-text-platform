import os, secrets
from pathlib import Path

BASE = Path(__file__).parent
INSTANCE = BASE / "instance"
INSTANCE.mkdir(exist_ok=True)
key_file = INSTANCE / "secret.key"
if not key_file.exists():
    key_file.write_text(secrets.token_hex(32))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or key_file.read_text()
    DATABASE = str(INSTANCE / "app.db")
    MAX_CONTENT_LENGTH = 25 * 1024 * 1024
    ALLOWED = {".mp3", ".wav", ".m4a", ".webm"}
    WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "base")
    SESSION_COOKIE_SAMESITE = "Lax"
