from sqlalchemy.orm import Session
from ..db.models.region import Region


def get_regional_demand(db: Session, region_id: int):
    region = db.query(Region).filter(Region.id == region_id).first()
    if not region:
        raise ValueError('Region not found')
    estimated_demand = region.population * 1.2 * 0.28 * region.growth_rate
    coverage_score = min(100.0, max(0.0, region.population / 1000.0 * 10.0))
    opportunity_score = max(0.0, estimated_demand * 0.08 + (100 - coverage_score) * 1.5)
    return {
        'region_id': region.id,
        'region_name': region.name,
        'estimated_demand': round(estimated_demand, 2),
        'coverage_score': round(coverage_score, 1),
        'opportunity_score': round(opportunity_score, 2),
    }
