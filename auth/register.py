from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import database
import models
import schemas
import security
from auth.token import token as generate_token
from config import settings
from fast_email import send_email_async


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.RegistrationUserResponse,
)
async def register(
    user_credentials: schemas.UserCreate, db: Session = Depends(database.get_db)
) -> dict:
    """Create a new user and send a verification email.

    - Ensures the email is unique.
    - Hashes the password before storing.
    - Sends a verification link via email (best-effort).
    """
    normalized_email = user_credentials.email.lower()
    email_check = (
        db.query(models.User).filter(models.User.email == normalized_email).first()
    )
    if email_check is not None:
        raise HTTPException(
            detail="Email is already registered",
            status_code=status.HTTP_409_CONFLICT,
        )

    # Hash the password
    hashed_password = security.hash_password(user_credentials.password)

    new_user = models.User(
        email=normalized_email,
        password=hashed_password,
        is_verified=False,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Generate verification token and send email
    try:
        verify_token = generate_token(new_user.email)
        verify_url = (
            settings.frontend_url.rstrip("/") + f"/auth/confirm-email/{verify_token}"
        )
        await send_email_async(
            subject=f"Verify your email — {settings.app_name}",
            email_to=new_user.email,
            body={
                "project_name": settings.app_name,
                "url": verify_url,
                "email": new_user.email,
            },
            template="email/email_verification.html",
        )
    except Exception:
        # Do not fail registration on email issues; clients can retry verification
        pass

    return {"message": "User registration successful", "data": new_user}
