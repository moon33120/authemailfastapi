import logging
from pathlib import Path
from typing import Dict

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema
from fastapi_mail.errors import ConnectionErrors
from pydantic import EmailStr

from config import settings


config = ConnectionConfig(
    MAIL_USERNAME=settings.mail_username,
    MAIL_PASSWORD=settings.mail_password,
    MAIL_FROM=settings.mail_from,
    MAIL_PORT=settings.mail_port,
    MAIL_SERVER=settings.mail_server,
    # fastapi-mail >=1.4 uses STARTTLS/SSL_TLS flags
    MAIL_STARTTLS=settings.mail_tls,
    MAIL_SSL_TLS=settings.mail_ssl,
    TEMPLATE_FOLDER=Path(settings.templates_dir),
)


async def send_email_async(
    subject: str, email_to: EmailStr, body: Dict, template: str
) -> bool:
    """Send an email using the configured SMTP settings.

    Returns True on success, False on connection errors.
    """
    message = MessageSchema(
        subject=subject,
        recipients=[email_to],
        template_body=body,
        subtype="html",
    )

    fm = FastMail(config)
    try:
        await fm.send_message(message, template_name=template)
        return True
    except ConnectionErrors as exc:
        logging.warning("Email send failed: %s", exc)
        return False
