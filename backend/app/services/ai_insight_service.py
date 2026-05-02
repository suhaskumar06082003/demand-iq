"""DemandIQ AI Insight Service — generates and retrieves AI insights."""
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session

from app.db.models.ai_insight import AIInsight
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.db.models.gap_alert import GapAlert
from app.repositories.insight_repository import InsightRepository
from app.repositories.gap_repository import GapRepository
from app.schemas.insight import InsightItem, InsightResponse
from app.utils.enums import InsightType, AlertSeverity
from app.engines.gap_detection.explainers import explain_gap
import uuid


def get_insights(
    db: Session,
    region_id: Optional[str] = None,
    insight_type: Optional[InsightType] = None,
    limit: int = 20,
) -> InsightResponse:
    repo = InsightRepository(db)

    if region_id:
        items = repo.get_by_region(region_id, limit=limit)
    elif insight_type:
        items = repo.get_by_type(insight_type, limit=limit)
    else:
        items = repo.get_recent(limit=limit)

    result = []
    for i in items:
        region_name = None
        product_name = None
        if i.region_id:
            r = db.query(GeoRegion).filter(GeoRegion.id == i.region_id).first()
            region_name = r.name if r else None
        if i.product_id:
            p = db.query(Product).filter(Product.id == i.product_id).first()
            product_name = p.name if p else None

        result.append(InsightItem(
            id=i.id,
            region_id=i.region_id,
            region_name=region_name,
            product_id=i.product_id,
            product_name=product_name,
            insight_type=i.insight_type,
            title=i.title,
            summary=i.summary,
            why_analysis=i.why_analysis,
            action_recommended=i.action_recommended,
            expected_impact_pct=float(i.expected_impact_pct) if i.expected_impact_pct else None,
            confidence_score=float(i.confidence_score),
            is_applied=i.is_applied,
            created_at=i.created_at,
        ))

    return InsightResponse(items=result, total=len(result))


def generate_insight_for_gap(db: Session, gap: GapAlert) -> AIInsight:
    """Auto-generate an AI insight from a gap alert."""
    explanation = explain_gap(
        gap_type=gap.gap_type,
        severity=gap.severity,
        gap_pct=float(gap.gap_pct),
        region_name=gap.region.name if gap.region else "Unknown",
        product_name=gap.product.name if gap.product else None,
        extra={
            "coverage_score": 0.5,
            "competitor_share": 25,
        },
    )

    gap_to_insight = {
        "demand_gap": InsightType.DEMAND_GAP,
        "coverage_gap": InsightType.COVERAGE_ISSUE,
        "supply_gap": InsightType.SUPPLY_ISSUE,
        "market_share_gap": InsightType.COMPETITOR_THREAT,
    }
    insight_type = gap_to_insight.get(gap.gap_type.value, InsightType.OPPORTUNITY)

    insight = AIInsight(
        id=str(uuid.uuid4()),
        region_id=gap.region_id,
        product_id=gap.product_id,
        insight_type=insight_type,
        title=gap.title,
        summary=gap.description or "",
        why_analysis=explanation["why"],
        action_recommended=explanation["what_to_do"],
        expected_impact_pct=float(gap.gap_pct) * 0.5,
        confidence_score=0.82,
    )
    db.add(insight)
    db.commit()
    db.refresh(insight)
    return insight


def mark_insight_applied(db: Session, insight_id: str) -> Optional[InsightItem]:
    repo = InsightRepository(db)
    insight = repo.mark_applied(insight_id)
    if not insight:
        return None
    return InsightItem(
        id=insight.id,
        region_id=insight.region_id,
        region_name=None,
        product_id=insight.product_id,
        product_name=None,
        insight_type=insight.insight_type,
        title=insight.title,
        summary=insight.summary,
        why_analysis=insight.why_analysis,
        action_recommended=insight.action_recommended,
        expected_impact_pct=float(insight.expected_impact_pct) if insight.expected_impact_pct else None,
        confidence_score=float(insight.confidence_score),
        is_applied=insight.is_applied,
        created_at=insight.created_at,
    )
