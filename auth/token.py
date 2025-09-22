from typing import Optional

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from pydantic import EmailStr

from config import settings


_serializer = URLSafeTimedSerializer(settings.secret_key, salt="email-verify")


def token(email: EmailStr) -> str:
    """Create a time-limited token encoding the user's email address."""
    # Cast to str for serializer compatibility
    return _serializer.dumps(str(email))


def verify_token(token: str, max_age: int = 3600) -> Optional[str]:
    """Validate a token and return the encoded email if valid; otherwise None."""
    try:
        email = _serializer.loads(token, max_age=max_age)
        return str(email)
    except (SignatureExpired, BadSignature):
        return None
