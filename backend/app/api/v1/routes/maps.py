"""Maps and geospatial data routes for the Leaflet frontend."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.gap_alert import GapAlert
from app.db.models.geo_region import GeoRegion
from app.db.models.outlet import Outlet
from app.utils.enums import RegionLevel

router = APIRouter(tags=["maps"])


@router.get("/heatmap")
def get_heatmap(
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
) -> list[dict]:
    """Return all district-level geo regions with demand heatmap data.

    Joins GeoRegion with:
    - The latest DemandSnapshot per region (for gap_score, coverage_score,
      opportunity_value, and adjusted_demand)
    - A COUNT of currently open GapAlerts per region

    Regions without any demand snapshot still appear with zeroed metrics.
    """
    # Sub-query: latest snapshot date per region
    latest_date_sq = (
        db.query(
            DemandSnapshot.region_id,
            func.max(DemandSnapshot.date).label("max_date"),
        )
        .group_by(DemandSnapshot.region_id)
        .subquery("latest_snap_date")
    )

    # Sub-query: actual latest snapshot row
    latest_snap_sq = (
        db.query(DemandSnapshot)
        .join(
            latest_date_sq,
            (DemandSnapshot.region_id == latest_date_sq.c.region_id)
            & (DemandSnapshot.date == latest_date_sq.c.max_date),
        )
        .subquery("latest_snap")
    )

    # Sub-query: open gap count per region
    gap_count_sq = (
        db.query(
            GapAlert.region_id,
            func.count(GapAlert.id).label("open_gaps"),
        )
        .filter(GapAlert.is_resolved == False)
        .group_by(GapAlert.region_id)
        .subquery("gap_count")
    )

    # Main query — district-level regions only, must have lat/lon
    rows = (
        db.query(
            GeoRegion,
            latest_snap_sq.c.gap_score,
            latest_snap_sq.c.coverage_score,
            latest_snap_sq.c.opportunity_value,
            latest_snap_sq.c.adjusted_demand,
            gap_count_sq.c.open_gaps,
        )
        .outerjoin(latest_snap_sq, GeoRegion.id == latest_snap_sq.c.region_id)
        .outerjoin(gap_count_sq, GeoRegion.id == gap_count_sq.c.region_id)
        .filter(
            GeoRegion.level == RegionLevel.DISTRICT.value,
            GeoRegion.latitude.isnot(None),
            GeoRegion.longitude.isnot(None),
        )
        .all()
    )

    result: list[dict] = []
    for row in rows:
        region: GeoRegion = row[0]
        gap_score = float(row[1]) if row[1] is not None else 0.0
        coverage_score = float(row[2]) if row[2] is not None else 0.0
        opportunity_value = float(row[3]) if row[3] is not None else 0.0
        open_gaps = int(row[5]) if row[5] is not None else 0

        result.append(
            {
                "region_id": region.id,
                "name": region.name,
                "lat": float(region.latitude),
                "lon": float(region.longitude),
                "population": int(region.population or 0),
                "level": region.level.value,
                "state_name": region.state_name or "",
                "opportunity_value": opportunity_value,
                "gap_score": gap_score,
                "coverage_score": coverage_score,
                "open_gaps": open_gaps,
                "income_class": region.income_class.value if region.income_class else "middle",
                "tier": region.tier,
            }
        )

    return result


@router.get("/outlets")
def get_outlets(
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
) -> list[dict]:
    """Return all active outlets with lat/lon for map rendering.

    If an outlet has no coordinates, the parent region's lat/lon is used
    as a fallback so every outlet always appears on the map.
    """
    rows = (
        db.query(Outlet, GeoRegion)
        .join(GeoRegion, Outlet.region_id == GeoRegion.id)
        .filter(Outlet.is_active == True)
        .all()
    )

    result: list[dict] = []
    for outlet, region in rows:
        # Resolve coordinates: outlet own coords first, then region fallback
        lat: Optional[float] = None
        lon: Optional[float] = None

        if outlet.latitude is not None and outlet.longitude is not None:
            lat = float(outlet.latitude)
            lon = float(outlet.longitude)
        elif region.latitude is not None and region.longitude is not None:
            lat = float(region.latitude)
            lon = float(region.longitude)

        if lat is None or lon is None:
            # Skip outlets where neither the outlet nor region have coordinates
            continue

        result.append(
            {
                "id": outlet.id,
                "name": outlet.name,
                "lat": lat,
                "lon": lon,
                "outlet_type": outlet.outlet_type.value,
                "region_name": region.name,
                "monthly_footfall": outlet.monthly_footfall or 0,
            }
        )

    return result
