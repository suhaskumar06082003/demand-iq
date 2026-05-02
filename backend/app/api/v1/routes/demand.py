"""DemandIQ Demand Estimation routes."""
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.schemas.demand import DemandEstimateResponse
from app.services.demand_service import get_demand_estimate

router = APIRouter(tags=["demand"])


@router.get("/region/{region_id}", response_model=DemandEstimateResponse)
def demand_for_region(
    region_id: str,
    product_id: Optional[str] = Query(None, description="Filter by product"),
    calc_date: Optional[date] = Query(None, description="Date for calculation (default: today)"),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Estimate demand for a region, optionally filtered by product and date."""
    return get_demand_estimate(db, region_id=region_id, product_id=product_id, calc_date=calc_date)
