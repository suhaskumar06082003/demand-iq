"""DemandIQ Region Service."""
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.models.geo_region import GeoRegion
from app.repositories.region_repository import RegionRepository
from app.schemas.geo_region import GeoRegionResponse, GeoRegionSummary
from app.utils.enums import RegionLevel


def get_regions(
    db: Session,
    level: Optional[RegionLevel] = None,
    state_name: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[GeoRegionSummary]:
    repo = RegionRepository(db)
    if search:
        regions = repo.search(search, limit=limit)
    elif level and state_name:
        regions = repo.get_by_state_name(state_name)
        regions = [r for r in regions if r.level == level]
    elif level:
        regions = repo.get_by_level(level, skip=skip, limit=limit)
    elif state_name:
        regions = repo.get_by_state_name(state_name)
    else:
        regions = repo.get_all(skip=skip, limit=limit)

    return [
        GeoRegionSummary(
            id=r.id,
            name=r.name,
            code=r.code,
            level=r.level,
            population=r.population,
            state_name=r.state_name,
            district_name=r.district_name,
            pincode=r.pincode,
            income_class=r.income_class,
            tier=r.tier,
        )
        for r in regions
    ]


def get_region_detail(db: Session, region_id: str) -> Optional[GeoRegionResponse]:
    repo = RegionRepository(db)
    r = repo.get(region_id)
    if not r:
        return None
    return GeoRegionResponse(
        id=r.id,
        name=r.name,
        code=r.code,
        level=r.level,
        population=r.population,
        state_name=r.state_name,
        district_name=r.district_name,
        pincode=r.pincode,
        income_class=r.income_class,
        tier=r.tier,
        area_sqkm=float(r.area_sqkm) if r.area_sqkm else None,
        urban_population_pct=float(r.urban_population_pct) if r.urban_population_pct else None,
        latitude=float(r.latitude) if r.latitude else None,
        longitude=float(r.longitude) if r.longitude else None,
        parent_id=r.parent_id,
    )


def get_states(db: Session) -> List[GeoRegionSummary]:
    repo = RegionRepository(db)
    states = repo.get_states()
    return [
        GeoRegionSummary(
            id=r.id,
            name=r.name,
            code=r.code,
            level=r.level,
            population=r.population,
            state_name=r.state_name,
            income_class=r.income_class,
            tier=r.tier,
        )
        for r in states
    ]
