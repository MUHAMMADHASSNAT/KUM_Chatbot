"""Application settings."""
import os
import secrets
from datetime import timedelta


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CSRF tokens stay valid for the whole session (no 1-hour expiry surprise).
    WTF_CSRF_TIME_LIMIT = None

    # Cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    # NLP decision thresholds (see docs/Project_Report.md, "NLP method").
    # A match must score at least CONFIDENCE_THRESHOLD to be answered.
    CONFIDENCE_THRESHOLD = 0.42
    # Intents scoring above SUGGESTION_MIN are offered as "Did you mean...?"
    SUGGESTION_MIN = 0.12

    # Login brute-force protection
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_LOCK_MINUTES = 5

    MAX_MESSAGE_LENGTH = 500

    @staticmethod
    def load_secret_key(instance_path: str) -> str:
        """Use SECRET_KEY from the environment, otherwise a random key that is
        generated once and kept in instance/secret_key.txt."""
        env_key = os.environ.get("SECRET_KEY")
        if env_key:
            return env_key
        path = os.path.join(instance_path, "secret_key.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                key = fh.read().strip()
                if key:
                    return key
        key = secrets.token_hex(32)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(key)
        return key
