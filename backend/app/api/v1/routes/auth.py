"""DemandIQ Auth routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.schemas.auth import LoginRequest, TokenResponse, UserInfo
from app.services.auth_service import authenticate_user, create_token_response

router = APIRouter(tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate with email + password, returns JWT token."""
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    return create_token_response(user)


@router.get("/me", response_model=UserInfo)
def me(current_user: CurrentUserDep):
    """Return the currently authenticated user's profile."""
    return UserInfo(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        role=current_user.role,
        tenant_id=current_user.tenant_id,
    )
