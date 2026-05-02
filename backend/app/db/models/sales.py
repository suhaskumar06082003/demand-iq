from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from ..base import Base


class SalesTransaction(Base):
    __tablename__ = 'sales_transactions'

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    date = Column(Date, nullable=False)
    quantity = Column(Float, nullable=False)
    revenue = Column(Float, nullable=False)

    region = relationship('Region')
    product = relationship('Product')
