"""DemandIQ security utilities — password hashing, JWT, and FastAPI dependencies."""
from datetime import datetime, timedelta
from typing import Optional, Callable

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.utils.enums import UserRole, has_role_or_above

# ---------------------------------------------------------------------------
# Password hashing — use bcrypt directly (passlib incompatible with Python 3.14)
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain-text password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


# ---------------------------------------------------------------------------
# JWT tokens
# ---------------------------------------------------------------------------
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a signed JWT access token.

    Args:
        data: Payload dict (should include ``"sub"`` with the user's UUID string).
        expires_delta: Optional custom expiry duration. Defaults to
            ``settings.access_token_expire_minutes`` minutes.

    Returns:
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode["exp"] = expire
    to_encode["iat"] = datetime.utcnow()
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict:
    """Decode and validate a JWT token.

    Raises:
        HTTPException 401 if the token is invalid or expired.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        raise credentials_exception


# ---------------------------------------------------------------------------
# FastAPI dependencies
# ---------------------------------------------------------------------------
_http_bearer = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_http_bearer),
    # db injected by caller via Depends chain — imported lazily to avoid circular
):
    """Base dependency — decode token and return payload (no DB lookup here).

    The actual user fetch is done in ``app.api.deps.get_current_user`` which
    adds the DB lookup. This function is kept here so security logic stays
    centralised.
    """
    return decode_token(credentials.credentials)


def require_roles(*roles: UserRole) -> Callable:
    """Dependency factory: restrict access to users holding one of the given roles.

    Usage::

        @router.get("/admin-only")
        def admin_view(user=Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN))):
            ...
    """

    def _check(
        credentials: HTTPAuthorizationCredentials = Depends(_http_bearer),
    ):
        from app.db.session import SessionLocal
        from app.db.models.user import User

        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        db: Session = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        finally:
            db.close()

        if not user:
            raise HTTPException(status_code=401, detail="User not found or inactive")

        # Accept if user has *any* of the specified roles (or higher in hierarchy)
        if not any(has_role_or_above(user.role, required) for required in roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {[r.value for r in roles]}",
            )
        return user

    return _check
