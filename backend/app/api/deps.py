"""DemandIQ FastAPI dependencies — DB session, auth, and role guards."""
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.models.user import User
from app.db.session import SessionLocal
from app.utils.enums import UserRole, has_role_or_above
from app.utils.pagination import PaginationParams, get_pagination_params

security = HTTPBearer()


# ---------------------------------------------------------------------------
# Database session
# ---------------------------------------------------------------------------

def get_db():
    """Yield a SQLAlchemy session and close it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Decode the Bearer token and return the corresponding User object.

    Raises HTTP 401 if the token is invalid or the user is not found.
    """
    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing subject",
        )
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Return the current user, ensuring the account is active."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account",
        )
    return current_user


# ---------------------------------------------------------------------------
# Role-based access guards
# ---------------------------------------------------------------------------

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require at least ADMIN role."""
    if not has_role_or_above(current_user.role, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


def require_analyst(current_user: User = Depends(get_current_user)) -> User:
    """Require at least ANALYST role."""
    if not has_role_or_above(current_user.role, UserRole.ANALYST):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Analyst access required",
        )
    return current_user


def require_field_agent(current_user: User = Depends(get_current_user)) -> User:
    """Require at least FIELD_AGENT role."""
    if not has_role_or_above(current_user.role, UserRole.FIELD_AGENT):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Field agent access required",
        )
    return current_user


# ---------------------------------------------------------------------------
# Typed dependency aliases (Annotated shorthand for route signatures)
# ---------------------------------------------------------------------------

DBDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_active_user)]
AdminDep = Annotated[User, Depends(require_admin)]
AnalystDep = Annotated[User, Depends(require_analyst)]
FieldAgentDep = Annotated[User, Depends(require_field_agent)]
PaginationDep = Annotated[PaginationParams, Depends(get_pagination_params)]
