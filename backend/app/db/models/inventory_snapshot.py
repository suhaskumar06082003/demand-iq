"""DemandIQ InventorySnapshot model."""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DECIMAL,
    ForeignKey,
    Index,
    Integer,
    String,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base


class InventorySnapshot(Base):
    """Point-in-time inventory snapshot for a product at an outlet/region."""

    __tablename__ = "inventory_snapshots"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    outlet_id = Column(
        String(36),
        ForeignKey("outlets.id", ondelete="SET NULL"),
        nullable=True,
    )
    product_id = Column(
        String(36),
        ForeignKey("products.id"),
        nullable=False,
    )
    region_id = Column(
        String(36),
        ForeignKey("geo_regions.id"),
        nullable=False,
    )
    date = Column(Date, nullable=False)
    stock_level = Column(Integer, default=0)
    days_of_supply = Column(DECIMAL(6, 2), default=0.0)
    reorder_needed = Column(Boolean, default=False)
    stockout_risk = Column(DECIMAL(4, 3), default=0.0)  # 0.000–1.000 probability
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_inv_region_date", "region_id", "date"),
        Index("ix_inv_product_date", "product_id", "date"),
    )

    outlet = relationship("Outlet", back_populates="inventory_snapshots")
    product = relationship("Product")
    region = relationship("GeoRegion")

    def __repr__(self) -> str:
        return f"<InventorySnapshot {self.product_id} stock={self.stock_level}>"
