"""DemandIQ GapAlert model — demand/coverage/supply gap signals."""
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
from app.utils.enums import AlertSeverity, GapType


class GapAlert(Base):
    """An actionable gap signal surfaced by the demand intelligence engine."""

    __tablename__ = "gap_alerts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=True)
    gap_type = Column(SAEnum(GapType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    severity = Column(SAEnum(AlertSeverity, values_callable=lambda x: [e.value for e in x]), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    expected_demand = Column(DECIMAL(12, 2), nullable=False)
    actual_value = Column(DECIMAL(12, 2), nullable=False)
    gap_pct = Column(DECIMAL(6, 2), nullable=False)
    opportunity_value = Column(DECIMAL(14, 2), default=0.0)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_gap_region", "region_id"),
        Index("ix_gap_type_severity", "gap_type", "severity"),
        Index("ix_gap_resolved", "is_resolved"),
    )

    region = relationship("GeoRegion", back_populates="gap_alerts")
    product = relationship("Product", back_populates="gap_alerts")

    def __repr__(self) -> str:
        return (
            f"<GapAlert {self.gap_type.value} severity={self.severity.value} gap={self.gap_pct}%>"
        )
