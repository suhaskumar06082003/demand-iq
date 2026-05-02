"""DemandIQ Promotion model."""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    String,
    Text,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import PromotionType


class Promotion(Base):
    """A sales promotion applied to a product, optionally scoped to a region."""

    __tablename__ = "promotions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=True)
    name = Column(String(255), nullable=False)
    promotion_type = Column(SAEnum(PromotionType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    discount_pct = Column(DECIMAL(5, 2), nullable=True)
    bundle_description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    expected_lift_pct = Column(DECIMAL(6, 2), default=0.0)
    actual_lift_pct = Column(DECIMAL(6, 2), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    product = relationship("Product", back_populates="promotions")
    region = relationship("GeoRegion")

    def __repr__(self) -> str:
        return f"<Promotion {self.name} type={self.promotion_type.value}>"
