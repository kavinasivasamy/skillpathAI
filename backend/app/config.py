import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

# Base directories
APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
ROOT_DIR = BACKEND_DIR.parent
DATABASE_DIR = ROOT_DIR / "database"
UPLOAD_DIR = BACKEND_DIR / "uploads"

# Load .env from project root first, then backend/.env (override=False keeps shell env authoritative)
load_dotenv(ROOT_DIR / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)

DATABASE_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _normalize_database_url(raw_url: str) -> str:
    if raw_url.startswith("sqlite:///./"):
        rel = raw_url.replace("sqlite:///./", "", 1)
        abs_path = (ROOT_DIR / rel).resolve()
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{abs_path.as_posix()}"
    return raw_url


def _resolve_secret_key() -> str:
    env_key = os.getenv("SECRET_KEY", "").strip()
    if env_key and env_key != "replace-with-a-strong-random-64-char-hex-secret":
        return env_key
    # Persist a generated local dev key so restarts don't invalidate active sessions
    key_file = DATABASE_DIR / ".dev_secret_key"
    if key_file.exists():
        stored = key_file.read_text(encoding="utf-8").strip()
        if stored:
            return stored
    generated = secrets.token_hex(32)
    try:
        key_file.write_text(generated, encoding="utf-8")
    except OSError:
        pass
    return generated


class Settings:
    APP_NAME: str = "SkillPath AI"
    VERSION: str = "1.0.0"

    SECRET_KEY: str = _resolve_secret_key()
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

    DATABASE_URL: str = _normalize_database_url(
        os.getenv("DATABASE_URL", f"sqlite:///{(DATABASE_DIR / 'skillpath_ai.db').as_posix()}")
    )

    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"

    MAX_RESUME_SIZE_MB: int = int(os.getenv("MAX_RESUME_SIZE_MB", "5"))
    MAX_RESUME_SIZE_BYTES: int = MAX_RESUME_SIZE_MB * 1024 * 1024

    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ]

    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@skillpath.ai").strip().lower()
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "ChangeMeAdmin123!")
    ADMIN_NAME: str = os.getenv("ADMIN_NAME", "SkillPath Admin").strip()

    @property
    def ai_configured(self) -> bool:
        key = self.GEMINI_API_KEY
        return bool(key) and not key.startswith("your-") and len(key) > 10


settings = Settings()
