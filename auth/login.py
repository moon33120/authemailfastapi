from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import database
import models
import security
from auth.token import verify_token


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", status_code=status.HTTP_200_OK)
def login(
    user_credentials: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(database.get_db),
) -> dict:
    """Authenticate a verified user using email and password.

    The OAuth2PasswordRequestForm provides the email as `username`.
    """
    # Find user by email (username field carries email in OAuth2PasswordRequestForm)
    normalized_email = user_credentials.username.lower()
    user = (
        db.query(models.User)
        .filter(models.User.email == normalized_email)
        .first()
    )

    # Validate credentials
    if not user or not security.verify_password(user_credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account not verified",
        )

    # Token generation is not implemented yet; return a success message for now
    return {"message": "Login successful"}


@router.get("/confirm-email/{token}")
def confirm_email(token: str, db: Session = Depends(database.get_db)) -> dict:
    email = verify_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token"
        )

    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.is_verified:
        return {"message": "Email already verified"}

    user.is_verified = True
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "Email verification successful"}
