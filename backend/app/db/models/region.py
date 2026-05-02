from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from ..base import Base


class Region(Base):
    __tablename__ = 'regions'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    pincode = Column(String(16), unique=True, nullable=False)
    population = Column(Integer, nullable=False, default=0)
    growth_rate = Column(Float, default=1.0)

    outlets = relationship('Outlet', back_populates='region')
