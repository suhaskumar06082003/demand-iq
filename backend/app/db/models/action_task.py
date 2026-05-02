"""DemandIQ ActionTask model — field action tracking."""
import uuid

from sqlalchemy import (
    Column,
    Date,
    Enum as SAEnum,
    ForeignKey,
    String,
    Text,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import TaskPriority, TaskStatus


class ActionTask(Base):
    """A field or operational task created from an AI insight or gap alert."""

    __tablename__ = "action_tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=True)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=True)
    insight_id = Column(String(36), ForeignKey("ai_insights.id"), nullable=True)
    assignee_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    status = Column(SAEnum(TaskStatus, values_callable=lambda x: [e.value for e in x]), default=TaskStatus.PENDING)
    priority = Column(SAEnum(TaskPriority, values_callable=lambda x: [e.value for e in x]), default=TaskPriority.MEDIUM)
    due_date = Column(Date, nullable=True)
    completed_at = Column(TIMESTAMP, nullable=True)
    result_notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    region = relationship("GeoRegion")
    product = relationship("Product", back_populates="action_tasks")
    insight = relationship("AIInsight", back_populates="action_tasks")
    assignee = relationship(
        "User",
        back_populates="action_tasks",
        foreign_keys=[assignee_id],
    )

    def __repr__(self) -> str:
        return f"<ActionTask {self.title[:30]} status={self.status.value}>"
