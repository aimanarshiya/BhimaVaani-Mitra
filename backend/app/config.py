"""
BhimaVaani — Application Configuration
Works with python-dotenv (available) instead of pydantic-settings.
"""
import os
from functools import lru_cache
from pathlib import Path


class Settings:
    def __init__(self):
        # Try to load .env file if present
        try:
            from dotenv import load_dotenv
            env_path = Path(__file__).parent.parent / ".env"
            if env_path.exists():
                load_dotenv(str(env_path))
        except ImportError:
            pass  # dotenv not available — use env vars directly

        # Application
        self.app_name: str = os.getenv("APP_NAME", "BhimaVaani")
        self.app_env: str = os.getenv("APP_ENV", "development")
        self.demo_mode: bool = os.getenv("DEMO_MODE", "true").lower() == "true"
        self.secret_key: str = os.getenv("SECRET_KEY", "change-me-in-production")
        self.allowed_origins: str = os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost,http://localhost:3000,http://localhost:5173"
        )
        self.log_level: str = os.getenv("LOG_LEVEL", "info")

        # Database
        self.database_url: str = os.getenv(
            "DATABASE_URL",
            "mysql+aiomysql://bhima:bhimapass@mysql:3306/bhimavaani"
        )

        # File storage
        self.upload_dir: str = os.getenv("UPLOAD_DIR", "/app/uploads")
        self.pdf_dir: str = os.getenv("PDF_DIR", "/app/pdfs")
        self.tts_cache_dir: str = os.getenv("TTS_CACHE_DIR", "/app/tts_cache")
        self.max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "10"))

        # TTS provider: gtts | browser | demo
        self.tts_provider: str = os.getenv("TTS_PROVIDER", "gtts")

        # Optional paid services
        self.google_application_credentials: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
        self.google_cloud_project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "")

        # Optional Gemini integration for contextual follow-up question generation
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    @property
    def cors_origins(self) -> list:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
