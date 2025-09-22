import os
from pathlib import Path

from dotenv import load_dotenv


# Load environment variables from .env if present
load_dotenv()


class Settings:
    def __init__(self) -> None:
        # App
        self.app_name: str = os.getenv("APP_NAME", "FastAPI Auth Email")
        self.frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:5173/")
        self.secret_key: str = os.getenv("SECRET_KEY", "change-me")

        # Email/SMTP
        # Support both MAIL_USERNAME and legacy MAIL_USER_NAME
        self.mail_username: str | None = os.getenv("MAIL_USERNAME") or os.getenv(
            "MAIL_USER_NAME"
        )
        self.mail_password: str | None = os.getenv("MAIL_PASSWORD")
        self.mail_from: str | None = os.getenv("MAIL_FROM") or os.getenv(
            "MAIL_USERNAME"
        )
        self.mail_port: int = int(os.getenv("MAIL_PORT", "587"))
        self.mail_server: str | None = os.getenv("MAIL_SERVER")
        # TLS/SSL flags (support both legacy and new fastapi-mail var names)
        mail_tls_val = os.getenv("MAIL_TLS") or os.getenv("MAIL_STARTTLS") or "true"
        mail_ssl_val = os.getenv("MAIL_SSL") or os.getenv("MAIL_SSL_TLS") or "false"
        self.mail_tls: bool = str(mail_tls_val).lower() in {"1", "true", "yes"}
        self.mail_ssl: bool = str(mail_ssl_val).lower() in {"1", "true", "yes"}

        # Paths
        self.templates_dir: Path = Path(__file__).parent / "templates"


settings = Settings()
