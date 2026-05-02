"""DemandIQ SalesTransaction model."""
import uuid

from sqlalchemy import (
    Column,
    Date,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    String,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import ChannelType


class SalesTransaction(Base):
    """Records a single sales event at an outlet or aggregated by region/channel."""

    __tablename__ = "sales_transactions"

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
    tenant_id = Column(
        String(36),
        ForeignKey("tenants.id"),
        nullable=False,
    )
    date = Column(Date, nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    revenue = Column(DECIMAL(12, 2), nullable=False)
    channel = Column(SAEnum(ChannelType, values_callable=lambda x: [e.value for e in x]), default=ChannelType.GENERAL_TRADE)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_sales_region_date", "region_id", "date"),
        Index("ix_sales_product_date", "product_id", "date"),
        Index("ix_sales_tenant_date", "tenant_id", "date"),
    )

    outlet = relationship("Outlet", back_populates="sales_transactions")
    product = relationship("Product")
    region = relationship("GeoRegion")

    def __repr__(self) -> str:
        return f"<SalesTransaction {self.date} qty={self.quantity}>"
