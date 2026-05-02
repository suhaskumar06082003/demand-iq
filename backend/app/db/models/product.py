"""DemandIQ Product model."""
import uuid

from sqlalchemy import Column, DECIMAL, Enum as SAEnum, String, TIMESTAMP, func
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import ProductCategory


class Product(Base):
    """An FMCG product tracked within DemandIQ."""

    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    brand = Column(String(100), nullable=False)
    sku = Column(String(100), unique=True, nullable=False)
    category = Column(SAEnum(ProductCategory, values_callable=lambda x: [e.value for e in x]), nullable=False)
    sub_category = Column(String(100), nullable=True)
    unit = Column(String(20), default="piece")
    price = Column(DECIMAL(10, 2), nullable=False)
    mrp = Column(DECIMAL(10, 2), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    demand_snapshots = relationship("DemandSnapshot", back_populates="product")
    gap_alerts = relationship("GapAlert", back_populates="product")
    ai_insights = relationship("AIInsight", back_populates="product")
    action_tasks = relationship("ActionTask", back_populates="product")
    competitors = relationship(
        "Competitor",
        back_populates="product",
        foreign_keys="Competitor.product_id",
    )
    promotions = relationship("Promotion", back_populates="product")

    def __repr__(self) -> str:
        return f"<Product {self.sku} - {self.name}>"
