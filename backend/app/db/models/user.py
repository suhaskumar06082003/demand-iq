"""DemandIQ User model."""
import uuid

from sqlalchemy import Boolean, Column, Enum as SAEnum, ForeignKey, String, TIMESTAMP, func
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import UserRole


class User(Base):
    """Platform user.  Role determines access level across the application."""

    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole, values_callable=lambda x: [e.value for e in x]), default=UserRole.VIEWER)
    tenant_id = Column(
        String(36),
        ForeignKey("tenants.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    is_active = Column(Boolean, default=True)
    last_login = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    tenant = relationship("Tenant", back_populates="users")
    action_tasks = relationship(
        "ActionTask",
        back_populates="assignee",
        foreign_keys="ActionTask.assignee_id",
    )

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role.value})>"
