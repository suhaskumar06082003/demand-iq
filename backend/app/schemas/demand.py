"""DemandIQ demand estimation schemas."""
from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DemandFactors(BaseModel):
    """Multiplicative demand factors applied by the demand engine."""

    weather_factor: float = 1.0
    season_factor: float = 1.0
    promo_factor: float = 1.0
    competitor_factor: float = 1.0
    coverage_score: float = 0.0


class DemandEstimateRequest(BaseModel):
    """Request payload for on-demand estimation."""

    region_id: str
    product_id: Optional[str] = None
    date: Optional[date] = None


class DemandEstimateResponse(BaseModel):
    """Full demand estimate response for a region/product/date combination."""

    model_config = ConfigDict(from_attributes=True)

    region_id: str
    region_name: str
    product_id: Optional[str] = None
    product_name: Optional[str] = None
    date: date
    base_demand: float
    adjusted_demand: float
    actual_sales: Optional[float] = None
    gap: Optional[float] = None
    gap_pct: Optional[float] = None
    opportunity_value: float = 0.0
    factors: DemandFactors
    data_quality_score: float = 1.0
