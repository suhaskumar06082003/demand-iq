"""DemandIQ Tenant model."""
import uuid

from sqlalchemy import Boolean, Column, Enum as SAEnum, String, TIMESTAMP, func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Tenant(Base):
    """A company / organisation that uses DemandIQ.

    Each tenant has its own users, outlets, and data isolation.
    """

    __tablename__ = "tenants"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    plan = Column(SAEnum("free", "pro", "enterprise"), default="free")
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    users = relationship("User", back_populates="tenant")

    def __repr__(self) -> str:
        return f"<Tenant {self.slug}>"
