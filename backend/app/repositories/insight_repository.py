"""DemandIQ AIInsight repository."""
from datetime import datetime, timezone
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.db.models.ai_insight import AIInsight
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.repositories.base import BaseRepository
from app.utils.enums import InsightType


class InsightRepository(BaseRepository[AIInsight]):
    def __init__(self, db: Session):
        super().__init__(AIInsight, db)

    def get_by_region(self, region_id: str, limit: int = 20) -> List[AIInsight]:
        """Return the most recent insights for a region."""
        return (
            self.db.query(AIInsight)
            .filter(AIInsight.region_id == region_id)
            .order_by(AIInsight.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_by_type(self, insight_type: InsightType, limit: int = 20) -> List[AIInsight]:
        """Return the most recent insights of a given type."""
        return (
            self.db.query(AIInsight)
            .filter(AIInsight.insight_type == insight_type)
            .order_by(AIInsight.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_recent(self, limit: int = 20) -> List[AIInsight]:
        """Return the most recently created insights across all regions and types."""
        return (
            self.db.query(AIInsight)
            .order_by(AIInsight.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_unapplied(self, limit: int = 20) -> List[AIInsight]:
        """Return insights that have not yet been applied, ordered by confidence desc."""
        return (
            self.db.query(AIInsight)
            .filter(AIInsight.is_applied == False)  # noqa: E712
            .order_by(AIInsight.confidence_score.desc(), AIInsight.created_at.desc())
            .limit(limit)
            .all()
        )

    def mark_applied(self, insight_id: str) -> Optional[AIInsight]:
        """Set is_applied=True and record the applied_at timestamp."""
        insight = self.get(insight_id)
        if insight is None:
            return None
        insight.is_applied = True
        insight.applied_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(insight)
        return insight

    def get_with_region_product(self, insight_id: str) -> Optional[Dict]:
        """Return an insight enriched with region name and product name.

        Returns a dict with all insight fields plus 'region_name' and
        'product_name', or None if the insight does not exist.
        """
        row = (
            self.db.query(
                AIInsight,
                GeoRegion.name.label("region_name"),
                Product.name.label("product_name"),
            )
            .join(GeoRegion, GeoRegion.id == AIInsight.region_id)
            .outerjoin(Product, Product.id == AIInsight.product_id)
            .filter(AIInsight.id == insight_id)
            .first()
        )
        if row is None:
            return None
        insight, region_name, product_name = row
        return {
            "id": insight.id,
            "region_id": insight.region_id,
            "region_name": region_name,
            "product_id": insight.product_id,
            "product_name": product_name,
            "insight_type": insight.insight_type,
            "title": insight.title,
            "summary": insight.summary,
            "why_analysis": insight.why_analysis,
            "action_recommended": insight.action_recommended,
            "expected_impact_pct": float(insight.expected_impact_pct or 0),
            "confidence_score": float(insight.confidence_score or 0),
            "is_applied": insight.is_applied,
            "applied_at": insight.applied_at,
            "created_at": insight.created_at,
        }
