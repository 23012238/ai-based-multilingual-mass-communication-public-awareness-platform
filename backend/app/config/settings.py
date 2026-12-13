import os
from typing import List, Optional
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Absolute path resolution for project root directory and .env file
_CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_CONFIG_DIR, "..", "..", ".."))
_ROOT_ENV_FILE = os.path.join(_PROJECT_ROOT, ".env")

# Pre-load .env file into environment variables
if os.path.exists(_ROOT_ENV_FILE):
    load_dotenv(dotenv_path=_ROOT_ENV_FILE, override=False)

# Also attempt loading from current working directory fallback
load_dotenv(dotenv_path=".env", override=False)

class Settings(BaseSettings):
    # Application Info
    APP_NAME: str = "AI Multilingual Mass Communication Platform"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    SECRET_KEY: str = "super-secret-key-change-in-production-min-32-chars-long!"
    API_V1_STR: str = "/api/v1"

    # Database Settings
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "mass_comm_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    
    # We allow overriding with USE_POSTGRES
    USE_POSTGRES: str = "false"
    
    @property
    def DATABASE_URL(self) -> str:
        if self.USE_POSTGRES.lower() == "true":
            return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        return "sqlite+aiosqlite:///./mass_comm.db"

    @property
    def SYNC_DATABASE_URL(self) -> str:
        if self.USE_POSTGRES.lower() == "true":
            return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        return "sqlite:///./mass_comm.db"

    # Authentication & Security
    JWT_SECRET_KEY: str = "infosys-mass-comm-jwt-secret-key-2026-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis & Celery
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # AI Service Integrations Config
    OPENAI_API_KEY: Optional[str] = None
    INDICTRANS2_SERVICE_URL: Optional[str] = "http://localhost:5001/translate"
    HUGGINGFACE_API_TOKEN: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.6-flash"
    NGROK_TOKEN: Optional[str] = None
    # SMS Configuration (TextBee)
    TEXTBEE_API_KEY: Optional[str] = None
    TEXTBEE_DEVICE_ID: Optional[str] = None

    # WhatsApp Configuration
    WHATSAPP_ACCESS_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_BUSINESS_ACCOUNT_ID: Optional[str] = None

    # Push Notification Configuration
    PUSH_PROVIDER: Optional[str] = "webpush"
    PUSH_API_KEY: Optional[str] = None
    VAPID_PUBLIC_KEY: Optional[str] = None
    VAPID_PRIVATE_KEY: Optional[str] = None
    VAPID_CLAIM_EMAIL: str = "admin@masscomm.ai"

    # SMTP / Email Configuration
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = True
    EMAIL_FROM: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    SMTP_FROM_NAME: str = "MassComm AI Team"
    # Brevo Email API Configuration
    BREVO_API_KEY: Optional[str] = None
    BREVO_FROM_EMAIL: Optional[str] = None
    FRONTEND_URL: str = "http://localhost:3000"
    BACKEND_URL: str = "http://localhost:8000"

    @property
    def effective_email_from(self) -> str:
        return self.SMTP_FROM_EMAIL or self.EMAIL_FROM or self.SMTP_USERNAME or "noreply@masscomm.ai"

    def clean_smtp_password(self) -> str:
        """Strip spaces and surrounding quotes from SMTP password."""
        if not self.SMTP_PASSWORD:
            return ""
        return self.SMTP_PASSWORD.replace(" ", "").strip("'\"")

    def is_placeholder_password(self) -> bool:
        """Detect if SMTP_PASSWORD is set to a placeholder template string."""
        pwd = self.clean_smtp_password().lower()
        if not pwd:
            return True
        placeholders = [
            "your_16_character_app_password_here",
            "changeme",
            "password",
            "your_app_password",
            "your_password_here",
            "xxxx",
            "12345678"
        ]
        if pwd in placeholders or "placeholder" in pwd or "your_16_character" in pwd:
            return True
        return False

    def is_brevo_configured(self) -> bool:
        """Check if required Brevo API settings are populated."""
        return bool((self.BREVO_API_KEY or "").strip() and (self.BREVO_FROM_EMAIL or "").strip())

    def get_brevo_log_summary(self) -> str:
        """Generate formatted startup log summary for Brevo without exposing API key."""
        api_key = (self.BREVO_API_KEY or "").strip()
        from_email = (self.BREVO_FROM_EMAIL or "").strip()
        if api_key and from_email:
            return (
                f"Loaded Brevo Email API configuration successfully.\n"
                f"  BREVO_API_KEY_SET=True (length={len(api_key)})\n"
                f"  BREVO_FROM_EMAIL={self.mask_email_user(from_email)}"
            )
        missing = []
        if not api_key:
            missing.append("BREVO_API_KEY")
        if not from_email:
            missing.append("BREVO_FROM_EMAIL")
        return f"Brevo Email API configuration incomplete. Missing: {', '.join(missing)}"

    def is_smtp_configured(self) -> bool:
        """Check if all required SMTP settings are populated."""
        return bool(
            self.SMTP_HOST and
            self.SMTP_PORT and
            self.SMTP_USERNAME and
            self.SMTP_PASSWORD and
            self.EMAIL_FROM
        )

    def is_sms_configured(self) -> bool:
        """Check if required SMS settings are populated."""
        return bool(
            self.TEXTBEE_API_KEY and
            self.TEXTBEE_DEVICE_ID
        )

    def is_whatsapp_configured(self) -> bool:
        """Check if required WhatsApp settings are populated."""
        return bool(
            self.WHATSAPP_ACCESS_TOKEN and
            self.WHATSAPP_PHONE_NUMBER_ID and
            self.WHATSAPP_BUSINESS_ACCOUNT_ID
        )

    def is_push_configured(self) -> bool:
        """Check if required Push settings are populated."""
        has_vapid = bool(self.VAPID_PUBLIC_KEY and self.VAPID_PRIVATE_KEY)
        has_legacy = bool(self.PUSH_PROVIDER and self.PUSH_API_KEY)
        return has_vapid or has_legacy

    def mask_email_user(self, email_str: Optional[str]) -> str:
        """Mask sensitive email string for secure startup logging."""
        if not email_str:
            return "NOT_SET"
        if "@" in email_str:
            user_part, domain = email_str.split("@", 1)
            if len(user_part) <= 2:
                masked_user = user_part[0] + "*****"
            else:
                masked_user = user_part[0] + "*****" + user_part[-1]
            return f"{masked_user}@{domain}"
        return "*****"

    def get_smtp_log_summary(self) -> str:
        """Generate formatted startup log summary with password length and placeholder validation."""
        pwd = self.clean_smtp_password()
        pwd_len = len(pwd)

        if self.is_placeholder_password():
            pwd_status = f"PLACEHOLDER DETECTED (length={pwd_len}) - Real Gmail App Password required in .env!"
        elif pwd_len == 16:
            pwd_status = "VALID (16 characters)"
        else:
            pwd_status = f"CONFIGURED (length={pwd_len} characters)"

        if self.is_smtp_configured():
            return (
                f"Loaded SMTP configuration successfully.\n"
                f"  SMTP_HOST={self.SMTP_HOST}\n"
                f"  SMTP_PORT={self.SMTP_PORT}\n"
                f"  SMTP_USERNAME={self.mask_email_user(self.SMTP_USERNAME)}\n"
                f"  EMAIL_FROM={self.mask_email_user(self.EMAIL_FROM)}\n"
                f"  SMTP_TLS={self.SMTP_TLS}\n"
                f"  SMTP_PASSWORD_STATUS={pwd_status}\n"
                f"  FRONTEND_URL={self.FRONTEND_URL}"
            )
        else:
            missing = []
            if not self.SMTP_HOST: missing.append("SMTP_HOST")
            if not self.SMTP_PORT: missing.append("SMTP_PORT")
            if not self.SMTP_USERNAME: missing.append("SMTP_USERNAME")
            if not self.SMTP_PASSWORD: missing.append("SMTP_PASSWORD")
            if not self.EMAIL_FROM: missing.append("EMAIL_FROM")
            return f"SMTP configuration missing or incomplete. Missing: {', '.join(missing)}"

    class Config:
        env_file = (_ROOT_ENV_FILE, ".env")
        case_sensitive = True
        extra = "ignore"

settings = Settings()
