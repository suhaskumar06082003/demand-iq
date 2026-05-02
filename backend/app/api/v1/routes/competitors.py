"""DemandIQ Competitor Intelligence routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.schemas.competitor import CompetitorAnalysisResponse
from app.services.competitor_service import get_competitor_analysis
from app.utils.enums import ProductCategory

router = APIRouter(tags=["competitors"])


@router.get("/analysis", response_model=CompetitorAnalysisResponse)
def competitor_analysis(
    category: ProductCategory = Query(..., description="FMCG category to analyse"),
    region_id: Optional[str] = Query(None, description="Filter by region"),
    our_market_share: float = Query(20.0, ge=0, le=100, description="Our brand's current market share %"),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Competitive intelligence analysis for a category, showing why competitors are winning."""
    return get_competitor_analysis(
        db,
        category=category,
        region_id=region_id,
        our_market_share=our_market_share,
    )
