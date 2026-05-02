"""DemandIQ dashboard summary schemas."""
from typing import Dict, List, Optional

from pydantic import BaseModel


class KPISummary(BaseModel):
    """Top-level KPI cards for the DemandIQ dashboard."""

    total_regions_tracked: int
    active_outlets: int
    open_gaps: int
    critical_gaps: int
    total_opportunity_value_cr: float
    avg_coverage_score: float
    top_state: str


class DemandVsActualPoint(BaseModel):
    """Single data point for the demand-vs-actual time series chart."""

    label: str  # date string or region name
    estimated_demand: float
    actual_sales: float
    gap: float


class OpportunityRegion(BaseModel):
    """A region ranked by opportunity value for the opportunity map."""

    region_id: str
    region_name: str
    state_name: Optional[str] = None
    opportunity_value: float
    gap_pct: float
    coverage_score: float
    action_count: int


class CoverageSummary(BaseModel):
    """Outlet coverage summary across channels."""

    total_outlets: int
    active_outlets: int
    coverage_pct: float
    by_channel: Dict[str, int]


class DashboardSummaryResponse(BaseModel):
    """Complete dashboard payload returned by GET /dashboard/summary."""

    kpis: KPISummary
    demand_vs_actual: List[DemandVsActualPoint]
    top_opportunities: List[OpportunityRegion]
    recent_insights: List[dict]
    coverage_summary: CoverageSummary
