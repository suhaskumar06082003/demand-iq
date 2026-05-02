"""DemandIQ Dashboard routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard_service import get_dashboard_summary

router = APIRouter(tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def summary(db: Session = Depends(get_db), current_user: CurrentUserDep = None):
    """Executive dashboard summary with KPIs, demand trends, and top opportunities."""
    return get_dashboard_summary(db)
