"""DemandIQ AI insight schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import InsightType


class InsightItem(BaseModel):
    """A single AI-generated insight."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    region_id: str
    region_name: Optional[str] = None
    product_id: Optional[str] = None
    product_name: Optional[str] = None
    insight_type: InsightType
    title: str
    summary: str
    why_analysis: Optional[str] = None
    action_recommended: Optional[str] = None
    expected_impact_pct: Optional[float] = None
    confidence_score: float
    is_applied: bool
    created_at: datetime


class InsightResponse(BaseModel):
    """Paginated list of AI insights."""

    items: List[InsightItem]
    total: int
