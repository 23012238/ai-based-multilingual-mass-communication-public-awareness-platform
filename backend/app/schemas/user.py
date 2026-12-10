from uuid import UUID
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict
from backend.app.models.user import UserRole

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    department: Optional[str] = "Public Awareness"

class UserCreate(UserBase):
    password: str
    role: Optional[UserRole] = UserRole.CAMPAIGN_PERSON

class UserLogin(BaseModel):
    email: EmailStr
    password: str
    role: Optional[UserRole] = None

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    department: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None

class AdminUserUpdate(UserUpdate):
    role: Optional[UserRole] = None
    role_id: Optional[UUID] = None
    organization_id: Optional[UUID] = None

class UserResponse(UserBase):
    id: UUID
    role: UserRole
    role_id: Optional[UUID] = None
    organization_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenRefreshRequest(BaseModel):
    refresh_token: str

class TokenRefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class MessageResponse(BaseModel):
    message: str

class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    token_type: Optional[str] = None

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class VerifyResetCodeRequest(BaseModel):
    email: EmailStr
    code: str

class VerifyResetCodeResponse(BaseModel):
    verified: bool = True

class ResendResetCodeRequest(BaseModel):
    email: EmailStr

class ResetPasswordOTPRequest(BaseModel):
    email: EmailStr
    newPassword: str
    confirmPassword: str

class ResetPasswordRequest(BaseModel):
    token: Optional[str] = None
    new_password: Optional[str] = None

class RegistrationInitiateRequest(BaseModel):
    full_name: str
    email: EmailStr
    department: Optional[str] = "Public Awareness"
    role: Optional[UserRole] = UserRole.CAMPAIGN_PERSON
    password: str

class RegistrationVerifyRequest(BaseModel):
    email: EmailStr
    code: str

class RegistrationStatusResponse(BaseModel):
    pending: bool
    expires_at: Optional[str] = None
    remaining_seconds: int = 0


