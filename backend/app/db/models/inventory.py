from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from ..base import Base


class InventorySnapshot(Base):
    __tablename__ = 'inventory_snapshots'

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    date = Column(Date, nullable=False)
    stock_level = Column(Float, nullable=False)

    region = relationship('Region')
    product = relationship('Product')
