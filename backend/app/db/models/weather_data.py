"""DemandIQ WeatherData model."""
import uuid

from sqlalchemy import (
    Column,
    Date,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    String,
    TIMESTAMP,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import WeatherType


class WeatherData(Base):
    """Daily weather observation or forecast for a geographic region.

    Used as a demand-adjustment factor in the demand engine.
    """

    __tablename__ = "weather_data"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    region_id = Column(String(36), ForeignKey("geo_regions.id"), nullable=False)
    date = Column(Date, nullable=False)
    temperature_max = Column(DECIMAL(5, 2), nullable=True)
    temperature_min = Column(DECIMAL(5, 2), nullable=True)
    rainfall_mm = Column(DECIMAL(8, 2), default=0.0)
    humidity_pct = Column(DECIMAL(5, 2), nullable=True)
    weather_type = Column(SAEnum(WeatherType, values_callable=lambda x: [e.value for e in x]), default=WeatherType.SUNNY)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("region_id", "date", name="uq_weather_region_date"),
    )

    region = relationship("GeoRegion")

    def __repr__(self) -> str:
        return f"<WeatherData {self.region_id} {self.date} type={self.weather_type.value}>"
