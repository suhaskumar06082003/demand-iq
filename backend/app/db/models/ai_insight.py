"""DemandIQ AIInsight model — AI-generated demand intelligence insights."""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    Index,
    String,
    Text,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import InsightType


class AIInsight(Base):
    """An AI-generated insight for a region/product pair.

    Includes the 'why' analysis and a recommended action with expected impact.
    """

    __tablename__ = "ai_insights"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=True)
    insight_type = Column(SAEnum(InsightType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    title = Column(String(500), nullable=False)
    summary = Column(Text, nullable=False)
    why_analysis = Column(Text, nullable=True)
    action_recommended = Column(Text, nullable=True)
    expected_impact_pct = Column(DECIMAL(6, 2), nullable=True)
    confidence_score = Column(DECIMAL(4, 3), default=0.8)
    is_applied = Column(Boolean, default=False)
    applied_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_insight_region", "region_id"),
        Index("ix_insight_type", "insight_type"),
    )

    region = relationship("GeoRegion", back_populates="ai_insights")
    product = relationship("Product", back_populates="ai_insights")
    action_tasks = relationship("ActionTask", back_populates="insight")

    def __repr__(self) -> str:
        return f"<AIInsight {self.insight_type.value} confidence={self.confidence_score}>"
