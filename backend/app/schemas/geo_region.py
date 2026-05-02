"""DemandIQ GeoRegion schemas."""
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import IncomeClass, RegionLevel


class GeoRegionCreate(BaseModel):
    """Payload for creating a new geographic region."""

    name: str
    code: str
    level: RegionLevel
    parent_id: Optional[str] = None
    state_name: Optional[str] = None
    district_name: Optional[str] = None
    taluk_name: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    population: Optional[int] = 0
    area_sqkm: Optional[float] = None
    urban_population_pct: Optional[float] = 0.0
    income_class: Optional[IncomeClass] = IncomeClass.MIDDLE
    tier: Optional[int] = None


class GeoRegionSummary(BaseModel):
    """Lightweight region representation for list views."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    code: str
    level: RegionLevel
    population: Optional[int] = 0
    state_name: Optional[str] = None
    district_name: Optional[str] = None
    pincode: Optional[str] = None
    income_class: Optional[IncomeClass] = None
    tier: Optional[int] = None


class GeoRegionResponse(GeoRegionSummary):
    """Full region detail response including geographic and demographic fields."""

    area_sqkm: Optional[float] = None
    urban_population_pct: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    parent_id: Optional[str] = None
