"""DemandIQ Gap Detection routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep, AnalystDep
from app.schemas.gap import GapOverviewResponse, GapAlertResponse
from app.services.gap_detection_service import get_gap_overview, get_gaps_for_region, resolve_gap
from app.utils.enums import AlertSeverity

router = APIRouter(tags=["gaps"])


@router.get("/", response_model=GapOverviewResponse)
def gap_overview(
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Get gap overview with KPIs, top regions, and top products by opportunity."""
    return get_gap_overview(db)


@router.get("/region/{region_id}", response_model=list[GapAlertResponse])
def gaps_for_region(
    region_id: str,
    resolved: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Get all gap alerts for a specific region."""
    return get_gaps_for_region(db, region_id=region_id, resolved=resolved)


@router.post("/{gap_id}/resolve", response_model=GapAlertResponse)
def resolve_gap_alert(
    gap_id: str,
    db: Session = Depends(get_db),
    current_user: AnalystDep = None,
):
    """Mark a gap alert as resolved."""
    result = resolve_gap(db, gap_id)
    if not result:
        raise HTTPException(status_code=404, detail="Gap alert not found")
    return result
