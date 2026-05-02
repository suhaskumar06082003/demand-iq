"""DemandIQ authentication schemas."""
from pydantic import BaseModel, ConfigDict

from app.utils.enums import UserRole


class LoginRequest(BaseModel):
    """Payload for POST /auth/login."""

    email: str
    password: str


class UserInfo(BaseModel):
    """Serialised user info returned in token responses and /me endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    username: str
    role: UserRole
    tenant_id: str | None = None


class TokenResponse(BaseModel):
    """JWT token response returned on successful login."""

    access_token: str
    token_type: str = "bearer"
    user: UserInfo
