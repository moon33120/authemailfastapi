from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_verified: bool
    created_at: datetime

    # Pydantic v2 config
    model_config = ConfigDict(from_attributes=True)


class RegistrationUserResponse(BaseModel):
    """Response returned by the registration endpoint."""

    message: str
    data: UserResponse
