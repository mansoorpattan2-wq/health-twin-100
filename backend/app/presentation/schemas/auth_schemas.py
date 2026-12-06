from __future__ import annotations
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field
from app.domain.entities.user import UserRole


class RegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="Unique login email")
    password: str = Field(..., min_length=8, description="Plaintext password (min 8 chars, letters+numbers)")
    full_name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = Field(default=UserRole.VIEWER, description="Requested role (admins can reassign later)")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str | None = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8)


class UpdateProfileRequest(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)


class RoleAssignmentRequest(BaseModel):
    role: UserRole


class StatusUpdateRequest(BaseModel):
    is_active: bool


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class ErrorResponse(BaseModel):
    error: str
    detail: str
    request_id: str | None = None


class FirebaseExchangeRequest(BaseModel):
    id_token: str = Field(..., min_length=20, description="Firebase ID token obtained from Firebase Auth SDK")
    full_name: str | None = Field(default=None, max_length=255)


class FirebaseConfigResponse(BaseModel):
    enabled: bool
    project_id: str | None = None
    auth_domain: str | None = None
    web_api_key_configured: bool = False
    providers: list[str] = Field(default_factory=list)


class DemoConfigResponse(BaseModel):
    enabled: bool
    roles: list[str] = Field(default_factory=list)


class DemoSessionRequest(BaseModel):
    role: Literal["viewer", "analyst"] = Field(
        default="analyst",
        description="Strictly scoped sandbox demo role (viewer or analyst only; never administrator).",
    )
