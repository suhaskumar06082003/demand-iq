"""DemandIQ Pydantic schemas — centralised re-exports."""
from app.schemas.auth import LoginRequest, TokenResponse, UserInfo
from app.schemas.demand import DemandEstimateRequest, DemandEstimateResponse, DemandFactors
from app.schemas.gap import GapAlertResponse, GapOverviewResponse, RegionGap, ProductGap
from app.schemas.insight import InsightItem, InsightResponse
from app.schemas.action import ActionCreateRequest, ActionUpdateRequest, ActionResponse
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    KPISummary,
    DemandVsActualPoint,
    OpportunityRegion,
    CoverageSummary,
)
from app.schemas.competitor import CompetitorResponse, CompetitorAnalysisResponse
from app.schemas.geo_region import GeoRegionCreate, GeoRegionResponse, GeoRegionSummary

__all__ = [
    # Auth
    "LoginRequest",
    "TokenResponse",
    "UserInfo",
    # Demand
    "DemandEstimateRequest",
    "DemandEstimateResponse",
    "DemandFactors",
    # Gap
    "GapAlertResponse",
    "GapOverviewResponse",
    "RegionGap",
    "ProductGap",
    # Insights
    "InsightItem",
    "InsightResponse",
    # Actions
    "ActionCreateRequest",
    "ActionUpdateRequest",
    "ActionResponse",
    # Dashboard
    "DashboardSummaryResponse",
    "KPISummary",
    "DemandVsActualPoint",
    "OpportunityRegion",
    "CoverageSummary",
    # Competitor
    "CompetitorResponse",
    "CompetitorAnalysisResponse",
    # Geo
    "GeoRegionCreate",
    "GeoRegionResponse",
    "GeoRegionSummary",
]
