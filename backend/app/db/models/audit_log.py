"""DemandIQ AuditLog model — immutable user action audit trail."""
import uuid

from sqlalchemy import (
    Column,
    ForeignKey,
    Index,
    JSON,
    String,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base


class AuditLog(Base):
    """Immutable record of a user action on a resource.

    Used for compliance, debugging, and activity monitoring.
    Never updated — only appended.
    """

    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    action = Column(String(100), nullable=False)
    resource_type = Column(String(100), nullable=True)
    resource_id = Column(String(36), nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)  # supports IPv6
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_audit_user", "user_id"),
        Index("ix_audit_resource", "resource_type", "resource_id"),
        Index("ix_audit_created", "created_at"),
    )

    user = relationship("User")

    def __repr__(self) -> str:
        return f"<AuditLog {self.action} by {self.user_id}>"
