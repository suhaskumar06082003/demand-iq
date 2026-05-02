"""DemandIQ authentication service."""
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models.user import User
from app.core.security import verify_password, create_access_token, hash_password
from app.schemas.auth import TokenResponse, UserInfo
from app.utils.enums import UserRole
import uuid


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.query(User).filter(User.email == email, User.is_active == True).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    # Update last_login
    user.last_login = datetime.utcnow()
    db.commit()
    return user


def create_token_response(user: User) -> TokenResponse:
    token = create_access_token(data={"sub": user.id, "role": user.role.value})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserInfo(
            id=user.id,
            email=user.email,
            username=user.username,
            role=user.role,
            tenant_id=user.tenant_id,
        ),
    )


def create_user(
    db: Session,
    email: str,
    username: str,
    password: str,
    role: UserRole = UserRole.VIEWER,
    tenant_id: str | None = None,
) -> User:
    user = User(
        id=str(uuid.uuid4()),
        email=email,
        username=username,
        password_hash=hash_password(password),
        role=role,
        tenant_id=tenant_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
