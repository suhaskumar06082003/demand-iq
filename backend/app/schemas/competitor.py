"""DemandIQ competitor intelligence schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import CompetitorDataSource, ProductCategory


class CompetitorResponse(BaseModel):
    """Full competitor detail response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    brand: str
    category: ProductCategory
    region_id: Optional[str] = None
    market_share_pct: float
    avg_price: Optional[float] = None
    distribution_score: float
    ecommerce_rating: Optional[float] = None
    ecommerce_reviews_count: int
    quick_commerce_available: bool
    stock_availability_pct: float
    data_source: CompetitorDataSource
    scraped_at: Optional[datetime] = None


class WhyCompetitorWinning(BaseModel):
    """A single reason why a competitor is outperforming us in a market."""

    reason: str
    impact: str  # 'high', 'medium', 'low'
    evidence: str


class CompetitorAnalysisResponse(BaseModel):
    """Full competitor analysis for a region/category combination."""

    region_id: Optional[str] = None
    category: ProductCategory
    our_market_share: float
    competitors: List[CompetitorResponse]
    market_position: str  # e.g. '#2 in category with 18% share'
    why_competitors_winning: List[WhyCompetitorWinning]
    quick_commerce_gap: bool
    ecommerce_gap: bool
    recommended_actions: List[str]
    total_market_value_cr: Optional[float] = None
