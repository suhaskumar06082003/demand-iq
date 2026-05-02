"""DemandIQ User repository."""
from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.models.user import User
from app.repositories.base import BaseRepository
from app.utils.enums import UserRole


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_email(self, email: str) -> Optional[User]:
        """Return the active user with the given email, or None."""
        return (
            self.db.query(User)
            .filter(User.email == email, User.is_active == True)
            .first()
        )

    def get_by_tenant(self, tenant_id: str) -> List[User]:
        """Return all active users for the given tenant."""
        return (
            self.db.query(User)
            .filter(User.tenant_id == tenant_id, User.is_active == True)
            .order_by(User.username)
            .all()
        )

    def get_by_role(self, role: UserRole) -> List[User]:
        """Return all active users with the given role."""
        return (
            self.db.query(User)
            .filter(User.role == role, User.is_active == True)
            .order_by(User.email)
            .all()
        )

    def get_active_count(self) -> int:
        """Return the count of all active users."""
        return self.db.query(User).filter(User.is_active == True).count()
