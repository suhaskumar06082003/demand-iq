"""DemandIQ Gap Detection Service."""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from app.db.models.gap_alert import GapAlert
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.outlet import Outlet
from app.repositories.gap_repository import GapRepository
from app.schemas.gap import GapAlertResponse, GapOverviewResponse, RegionGap, ProductGap
from app.utils.enums import GapType, AlertSeverity
import uuid


def get_gap_overview(db: Session) -> GapOverviewResponse:
    repo = GapRepository(db)
    overview = repo.get_overview()
    top_regions = repo.get_top_regions_by_opportunity(limit=5)
    top_products = repo.get_top_products_by_opportunity(limit=5)

    return GapOverviewResponse(
        total_gaps=overview["total_gaps"],
        critical_gaps=overview["critical_gaps"],
        high_gaps=overview["high_gaps"],
        total_opportunity_value=overview["total_opportunity_value"],
        top_regions=[
            RegionGap(
                region_id=r["region_id"],
                region_name=r["region_name"],
                state_name=r.get("state_name"),
                gap_count=r["gap_count"],
                total_opportunity_value=r["total_opportunity_value"],
                highest_severity=AlertSeverity(
                    r["highest_severity"].value
                    if hasattr(r["highest_severity"], "value")
                    else r["highest_severity"]
                ),
            )
            for r in top_regions
        ],
        top_products=[
            ProductGap(
                product_id=p["product_id"],
                product_name=p["product_name"],
                brand=p["brand"],
                gap_count=p["gap_count"],
                total_opportunity_value=p["total_opportunity_value"],
                avg_gap_pct=p["avg_gap_pct"],
            )
            for p in top_products
        ],
        gap_type_breakdown=overview["gap_type_breakdown"],
    )


def get_gaps_for_region(db: Session, region_id: str, resolved: bool = False) -> List[GapAlertResponse]:
    repo = GapRepository(db)
    gaps = repo.get_by_region(region_id, resolved=resolved)
    return [_to_response(g) for g in gaps]


def resolve_gap(db: Session, gap_id: str) -> Optional[GapAlertResponse]:
    repo = GapRepository(db)
    gap = repo.mark_resolved(gap_id)
    return _to_response(gap) if gap else None


def create_gap_alert(
    db: Session,
    region_id: str,
    gap_type: GapType,
    severity: AlertSeverity,
    title: str,
    description: str,
    expected_demand: float,
    actual_value: float,
    gap_pct: float,
    opportunity_value: float,
    product_id: Optional[str] = None,
) -> GapAlertResponse:
    alert = GapAlert(
        id=str(uuid.uuid4()),
        region_id=region_id,
        product_id=product_id,
        gap_type=gap_type,
        severity=severity,
        title=title,
        description=description,
        expected_demand=expected_demand,
        actual_value=actual_value,
        gap_pct=gap_pct,
        opportunity_value=opportunity_value,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return _to_response(alert)


def _to_response(g: GapAlert) -> GapAlertResponse:
    return GapAlertResponse(
        id=g.id,
        region_id=g.region_id,
        product_id=g.product_id,
        gap_type=g.gap_type,
        severity=g.severity,
        title=g.title,
        description=g.description,
        expected_demand=float(g.expected_demand),
        actual_value=float(g.actual_value),
        gap_pct=float(g.gap_pct),
        opportunity_value=float(g.opportunity_value),
        is_resolved=g.is_resolved,
        created_at=g.created_at,
    )
