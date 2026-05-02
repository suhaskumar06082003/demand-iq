"""DemandIQ GeoRegion model — India geographic hierarchy."""
import uuid

from sqlalchemy import (
    BigInteger,
    Column,
    DECIMAL,
    Enum as SAEnum,
    ForeignKey,
    SmallInteger,
    String,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.utils.enums import IncomeClass, RegionLevel


class GeoRegion(Base):
    """Represents a node in the India geographic hierarchy.

    Levels: country → state → district → taluk → pincode.
    """

    __tablename__ = "geo_regions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    level = Column(SAEnum(RegionLevel, values_callable=lambda x: [e.value for e in x]), nullable=False)
    parent_id = Column(
        String(36),
        ForeignKey("geo_regions.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Denormalised location fields for quick filtering
    state_name = Column(String(100), nullable=True)
    district_name = Column(String(100), nullable=True)
    taluk_name = Column(String(100), nullable=True)
    pincode = Column(String(6), nullable=True, index=True)

    # Geospatial
    latitude = Column(DECIMAL(9, 6), nullable=True)
    longitude = Column(DECIMAL(9, 6), nullable=True)

    # Demographics
    population = Column(BigInteger, default=0)
    area_sqkm = Column(DECIMAL(12, 4), nullable=True)
    urban_population_pct = Column(DECIMAL(5, 2), default=0.0)
    income_class = Column(SAEnum(IncomeClass, values_callable=lambda x: [e.value for e in x]), default=IncomeClass.MIDDLE)
    tier = Column(
        SmallInteger,
        nullable=True,
        comment="1=Metro, 2=Tier2, 3=Tier3",
    )

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    parent = relationship("GeoRegion", remote_side=[id], backref="children")
    outlets = relationship("Outlet", back_populates="region")
    demand_snapshots = relationship("DemandSnapshot", back_populates="region")
    gap_alerts = relationship("GapAlert", back_populates="region")
    ai_insights = relationship("AIInsight", back_populates="region")

    def __repr__(self) -> str:
        return f"<GeoRegion {self.code} ({self.level.value})>"
