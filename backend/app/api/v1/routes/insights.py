"""DemandIQ AI Insights routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep, AnalystDep
from app.schemas.insight import InsightResponse, InsightItem
from app.services.ai_insight_service import get_insights, mark_insight_applied
from app.utils.enums import InsightType

router = APIRouter(tags=["insights"])


@router.get("/", response_model=InsightResponse)
def list_insights(
    region_id: Optional[str] = Query(None),
    insight_type: Optional[InsightType] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """List AI-generated insights, filterable by region and type."""
    return get_insights(db, region_id=region_id, insight_type=insight_type, limit=limit)


@router.post("/{insight_id}/apply", response_model=InsightItem)
def apply_insight(
    insight_id: str,
    db: Session = Depends(get_db),
    current_user: AnalystDep = None,
):
    """Mark an insight as applied (acted upon)."""
    result = mark_insight_applied(db, insight_id)
    if not result:
        raise HTTPException(status_code=404, detail="Insight not found")
    return result
