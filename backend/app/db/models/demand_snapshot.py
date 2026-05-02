"""DemandIQ DemandSnapshot model."""
import uuid

from sqlalchemy import (
    Column,
    Date,
    DECIMAL,
    ForeignKey,
    Index,
    String,
    TIMESTAMP,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base


class DemandSnapshot(Base):
    """Daily demand estimate for a region/product combination.

    Stores both model inputs (weather/season/promo factors) and outputs
    (adjusted demand, gap score, opportunity value).
    """

    __tablename__ = "demand_snapshots"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=True)
    date = Column(Date, nullable=False, index=True)

    # Demand model inputs
    base_demand = Column(DECIMAL(12, 2), nullable=False)
    weather_factor = Column(DECIMAL(4, 3), default=1.0)
    season_factor = Column(DECIMAL(4, 3), default=1.0)
    promo_factor = Column(DECIMAL(4, 3), default=1.0)
    competitor_factor = Column(DECIMAL(4, 3), default=1.0)

    # Demand model outputs
    adjusted_demand = Column(DECIMAL(12, 2), nullable=False)
    actual_sales = Column(DECIMAL(12, 2), nullable=True)
    coverage_score = Column(DECIMAL(4, 3), default=0.0)
    gap_score = Column(DECIMAL(4, 3), default=0.0)
    opportunity_value = Column(DECIMAL(14, 2), default=0.0)
    data_quality_score = Column(DECIMAL(4, 3), default=1.0)

    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "region_id",
            "product_id",
            "date",
            name="uq_demand_region_product_date",
        ),
        Index("ix_demand_region_date", "region_id", "date"),
    )

    region = relationship("GeoRegion", back_populates="demand_snapshots")
    product = relationship("Product", back_populates="demand_snapshots")

    def __repr__(self) -> str:
        return (
            f"<DemandSnapshot {self.region_id} {self.date} demand={self.adjusted_demand}>"
        )
