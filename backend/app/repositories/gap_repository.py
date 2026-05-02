"""DemandIQ GapAlert repository."""
from datetime import datetime, timezone
from typing import Dict, List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.gap_alert import GapAlert
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.repositories.base import BaseRepository
from app.utils.enums import AlertSeverity, GapType


class GapRepository(BaseRepository[GapAlert]):
    def __init__(self, db: Session):
        super().__init__(GapAlert, db)

    def get_open_gaps(self, skip: int = 0, limit: int = 100) -> List[GapAlert]:
        """Return all unresolved gap alerts ordered by severity (critical first)."""
        severity_order = {
            AlertSeverity.CRITICAL: 0,
            AlertSeverity.HIGH: 1,
            AlertSeverity.MEDIUM: 2,
            AlertSeverity.LOW: 3,
        }
        rows = (
            self.db.query(GapAlert)
            .filter(GapAlert.is_resolved == False)  # noqa: E712
            .order_by(GapAlert.opportunity_value.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        # Secondary sort by severity priority in Python (keeps SQL simple)
        rows.sort(key=lambda g: severity_order.get(g.severity, 4))
        return rows

    def get_by_severity(self, severity: AlertSeverity) -> List[GapAlert]:
        """Return all unresolved alerts of a given severity."""
        return (
            self.db.query(GapAlert)
            .filter(
                GapAlert.severity == severity,
                GapAlert.is_resolved == False,  # noqa: E712
            )
            .order_by(GapAlert.opportunity_value.desc())
            .all()
        )

    def get_by_region(self, region_id: str, resolved: bool = False) -> List[GapAlert]:
        """Return gap alerts for a specific region, optionally filtering by resolved state."""
        return (
            self.db.query(GapAlert)
            .filter(
                GapAlert.region_id == region_id,
                GapAlert.is_resolved == resolved,  # noqa: E712
            )
            .order_by(GapAlert.opportunity_value.desc())
            .all()
        )

    def get_top_regions_by_opportunity(self, limit: int = 10) -> List[Dict]:
        """Aggregate open gaps by region and rank by total opportunity value.

        Returns:
            [{region_id, region_name, gap_count, total_opportunity_value,
              highest_severity}]
        """
        rows = (
            self.db.query(
                GapAlert.region_id,
                GeoRegion.name.label("region_name"),
                GeoRegion.state_name.label("state_name"),
                func.count(GapAlert.id).label("gap_count"),
                func.sum(GapAlert.opportunity_value).label("total_opportunity_value"),
                func.max(GapAlert.severity).label("highest_severity"),
            )
            .join(GeoRegion, GeoRegion.id == GapAlert.region_id)
            .filter(GapAlert.is_resolved == False)  # noqa: E712
            .group_by(GapAlert.region_id, GeoRegion.name, GeoRegion.state_name)
            .order_by(func.sum(GapAlert.opportunity_value).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "region_id": row.region_id,
                "region_name": row.region_name,
                "state_name": row.state_name,
                "gap_count": int(row.gap_count or 0),
                "total_opportunity_value": float(row.total_opportunity_value or 0),
                "highest_severity": row.highest_severity,
            }
            for row in rows
        ]

    def get_top_products_by_opportunity(self, limit: int = 10) -> List[Dict]:
        """Aggregate open gaps by product and rank by total opportunity value.

        Returns:
            [{product_id, product_name, brand, gap_count,
              total_opportunity_value, avg_gap_pct}]
        """
        rows = (
            self.db.query(
                GapAlert.product_id,
                Product.name.label("product_name"),
                Product.brand,
                func.count(GapAlert.id).label("gap_count"),
                func.sum(GapAlert.opportunity_value).label("total_opportunity_value"),
                func.avg(GapAlert.gap_pct).label("avg_gap_pct"),
            )
            .join(Product, Product.id == GapAlert.product_id)
            .filter(
                GapAlert.is_resolved == False,  # noqa: E712
                GapAlert.product_id.isnot(None),
            )
            .group_by(GapAlert.product_id, Product.name, Product.brand)
            .order_by(func.sum(GapAlert.opportunity_value).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "brand": row.brand,
                "gap_count": int(row.gap_count or 0),
                "total_opportunity_value": float(row.total_opportunity_value or 0),
                "avg_gap_pct": round(float(row.avg_gap_pct or 0), 2),
            }
            for row in rows
        ]

    def mark_resolved(self, gap_id: str) -> Optional[GapAlert]:
        """Mark a gap alert as resolved and set the resolved_at timestamp."""
        gap = self.get(gap_id)
        if gap is None:
            return None
        gap.is_resolved = True
        gap.resolved_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(gap)
        return gap

    def get_overview(self) -> Dict:
        """Return a high-level summary of open gap alerts.

        Returns:
            {total_gaps, critical_gaps, high_gaps, total_opportunity_value,
             gap_type_breakdown}
        """
        base_q = self.db.query(GapAlert).filter(
            GapAlert.is_resolved == False  # noqa: E712
        )
        total_gaps = base_q.count()

        critical_gaps = base_q.filter(
            GapAlert.severity == AlertSeverity.CRITICAL
        ).count()
        high_gaps = (
            self.db.query(GapAlert)
            .filter(
                GapAlert.is_resolved == False,  # noqa: E712
                GapAlert.severity == AlertSeverity.HIGH,
            )
            .count()
        )
        total_opportunity = (
            self.db.query(func.sum(GapAlert.opportunity_value))
            .filter(GapAlert.is_resolved == False)  # noqa: E712
            .scalar()
            or 0.0
        )

        type_rows = (
            self.db.query(
                GapAlert.gap_type,
                func.count(GapAlert.id).label("cnt"),
            )
            .filter(GapAlert.is_resolved == False)  # noqa: E712
            .group_by(GapAlert.gap_type)
            .all()
        )
        gap_type_breakdown: Dict[str, int] = {}
        for row in type_rows:
            # The aggregation returns the raw DB string, not the enum object
            gt_key = row.gap_type.value if hasattr(row.gap_type, "value") else str(row.gap_type)
            gap_type_breakdown[gt_key] = int(row.cnt)
        # Ensure all gap types are present even if zero
        for gt in GapType:
            gap_type_breakdown.setdefault(gt.value, 0)

        return {
            "total_gaps": total_gaps,
            "critical_gaps": critical_gaps,
            "high_gaps": high_gaps,
            "total_opportunity_value": float(total_opportunity),
            "gap_type_breakdown": gap_type_breakdown,
        }
