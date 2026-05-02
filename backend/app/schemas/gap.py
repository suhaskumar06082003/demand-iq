"""DemandIQ gap alert schemas."""
from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import AlertSeverity, GapType


class RegionGap(BaseModel):
    """Aggregated gap summary for a geographic region."""

    region_id: str
    region_name: str
    state_name: Optional[str] = None
    gap_count: int
    total_opportunity_value: float
    highest_severity: AlertSeverity


class ProductGap(BaseModel):
    """Aggregated gap summary for a product."""

    product_id: str
    product_name: str
    brand: str
    gap_count: int
    total_opportunity_value: float
    avg_gap_pct: float


class GapAlertResponse(BaseModel):
    """Full gap alert detail response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    region_id: str
    product_id: Optional[str] = None
    gap_type: GapType
    severity: AlertSeverity
    title: str
    description: Optional[str] = None
    expected_demand: float
    actual_value: float
    gap_pct: float
    opportunity_value: float
    is_resolved: bool
    created_at: datetime


class GapOverviewResponse(BaseModel):
    """Dashboard-level gap overview with aggregated counts and top offenders."""

    total_gaps: int
    critical_gaps: int
    high_gaps: int
    total_opportunity_value: float
    top_regions: List[RegionGap]
    top_products: List[ProductGap]
    gap_type_breakdown: Dict[str, int]
