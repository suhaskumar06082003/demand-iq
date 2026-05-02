"""DemandIQ Outlet model — physical or digital retail points."""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import ChannelType


class Outlet(Base):
    """A retail outlet tracked by DemandIQ (kirana, supermarket, etc.)."""

    __tablename__ = "outlets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    region_id = Column(
        String(36),
        ForeignKey("geo_regions.id"),
        nullable=False,
        index=True,
    )
    tenant_id = Column(
        String(36),
        ForeignKey("tenants.id"),
        nullable=False,
        index=True,
    )
    outlet_type = Column(SAEnum(ChannelType, values_callable=lambda x: [e.value for e in x]), default=ChannelType.GENERAL_TRADE)
    address = Column(String(500), nullable=True)
    latitude = Column(DECIMAL(9, 6), nullable=True)
    longitude = Column(DECIMAL(9, 6), nullable=True)
    contact_phone = Column(String(15), nullable=True)
    is_active = Column(Boolean, default=True)
    monthly_footfall = Column(Integer, default=0)
    shelf_space_sqft = Column(DECIMAL(8, 2), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    region = relationship("GeoRegion", back_populates="outlets")
    inventory_snapshots = relationship("InventorySnapshot", back_populates="outlet")
    sales_transactions = relationship("SalesTransaction", back_populates="outlet")

    def __repr__(self) -> str:
        return f"<Outlet {self.name} ({self.outlet_type.value})>"
