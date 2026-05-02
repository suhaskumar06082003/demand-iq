"""DemandIQ Region routes."""
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.schemas.geo_region import GeoRegionResponse, GeoRegionSummary
from app.services.region_service import get_regions, get_region_detail, get_states
from app.utils.enums import RegionLevel

router = APIRouter(tags=["regions"])


@router.get("/states", response_model=List[GeoRegionSummary])
def list_states(db: Session = Depends(get_db), current_user: CurrentUserDep = None):
    """List all Indian states and UTs."""
    return get_states(db)


@router.get("/", response_model=List[GeoRegionSummary])
def list_regions(
    level: Optional[RegionLevel] = Query(None),
    state_name: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """List regions with optional filters."""
    return get_regions(db, level=level, state_name=state_name, search=search, skip=skip, limit=limit)


@router.get("/{region_id}", response_model=GeoRegionResponse)
def get_region(
    region_id: str,
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Get full detail for a specific region."""
    result = get_region_detail(db, region_id)
    if not result:
        raise HTTPException(status_code=404, detail="Region not found")
    return result
