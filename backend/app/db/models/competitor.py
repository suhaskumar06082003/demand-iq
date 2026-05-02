"""DemandIQ Competitor model — competitor intelligence data."""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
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
from app.utils.enums import CompetitorDataSource, ProductCategory


class Competitor(Base):
    """A competitor brand/product observed in the market.

    May be linked to one of our products (the one we compete with) and/or
    a geographic region for regional intelligence.
    """

    __tablename__ = "competitors"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    brand = Column(String(100), nullable=False)
    category = Column(SAEnum(ProductCategory, values_callable=lambda x: [e.value for e in x]), nullable=False)
    product_id = Column(
        String(36),
        ForeignKey("products.id"),
        nullable=True,
        comment="Our competing product",
    )
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=True)

    # Intelligence metrics
    market_share_pct = Column(DECIMAL(6, 3), default=0.0)
    avg_price = Column(DECIMAL(10, 2), nullable=True)
    distribution_score = Column(DECIMAL(4, 3), default=0.0)
    ecommerce_rating = Column(DECIMAL(3, 2), nullable=True)
    ecommerce_reviews_count = Column(Integer, default=0)
    quick_commerce_available = Column(Boolean, default=False)
    stock_availability_pct = Column(DECIMAL(5, 2), default=0.0)
    data_source = Column(SAEnum(CompetitorDataSource, values_callable=lambda x: [e.value for e in x]), default=CompetitorDataSource.MANUAL)
    scraped_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("ix_competitor_category", "category"),
        Index("ix_competitor_region", "region_id"),
    )

    region = relationship("GeoRegion")
    product = relationship(
        "Product",
        back_populates="competitors",
        foreign_keys=[product_id],
    )

    def __repr__(self) -> str:
        return f"<Competitor {self.brand} share={self.market_share_pct}%>"
