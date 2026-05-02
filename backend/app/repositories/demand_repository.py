"""DemandIQ DemandSnapshot repository."""
from datetime import date
from typing import Dict, List, Optional
import uuid

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.geo_region import GeoRegion
from app.repositories.base import BaseRepository


class DemandRepository(BaseRepository[DemandSnapshot]):
    def __init__(self, db: Session):
        super().__init__(DemandSnapshot, db)

    def get_latest_by_region(
        self, region_id: str, product_id: Optional[str] = None
    ) -> Optional[DemandSnapshot]:
        """Return the most recent DemandSnapshot for a region (and optional product)."""
        q = self.db.query(DemandSnapshot).filter(
            DemandSnapshot.region_id == region_id
        )
        if product_id is not None:
            q = q.filter(DemandSnapshot.product_id == product_id)
        else:
            q = q.filter(DemandSnapshot.product_id.is_(None))
        return q.order_by(DemandSnapshot.date.desc()).first()

    def get_by_region_date_range(
        self, region_id: str, start: date, end: date
    ) -> List[DemandSnapshot]:
        """All snapshots for a region in the inclusive date range, ordered by date."""
        return (
            self.db.query(DemandSnapshot)
            .filter(
                DemandSnapshot.region_id == region_id,
                DemandSnapshot.date >= start,
                DemandSnapshot.date <= end,
            )
            .order_by(DemandSnapshot.date)
            .all()
        )

    def get_top_opportunity_regions(
        self, limit: int = 10, min_gap_pct: float = 10.0
    ) -> List[Dict]:
        """Return regions ranked by opportunity_value where gap_score meets threshold.

        Each dict has keys:
        region_id, region_name, state_name, opportunity_value, gap_pct, coverage_score.
        """
        # Use the most recent snapshot per region (subquery via window function is complex in
        # SQLAlchemy ORM; instead aggregate by taking MAX date per region then join).
        subq = (
            self.db.query(
                DemandSnapshot.region_id,
                func.max(DemandSnapshot.date).label("max_date"),
            )
            .filter(DemandSnapshot.gap_score >= (min_gap_pct / 100.0))
            .group_by(DemandSnapshot.region_id)
            .subquery()
        )

        rows = (
            self.db.query(
                DemandSnapshot.region_id,
                GeoRegion.name.label("region_name"),
                GeoRegion.state_name,
                DemandSnapshot.opportunity_value,
                DemandSnapshot.gap_score,
                DemandSnapshot.coverage_score,
            )
            .join(
                subq,
                (DemandSnapshot.region_id == subq.c.region_id)
                & (DemandSnapshot.date == subq.c.max_date),
            )
            .join(GeoRegion, GeoRegion.id == DemandSnapshot.region_id)
            .order_by(DemandSnapshot.opportunity_value.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "region_id": row.region_id,
                "region_name": row.region_name,
                "state_name": row.state_name,
                "opportunity_value": float(row.opportunity_value or 0),
                "gap_pct": round(float(row.gap_score or 0) * 100, 2),
                "coverage_score": float(row.coverage_score or 0),
            }
            for row in rows
        ]

    def upsert(
        self,
        region_id: str,
        product_id: Optional[str],
        snapshot_date: date,
        data: dict,
    ) -> DemandSnapshot:
        """Create or update a DemandSnapshot for the unique (region_id, product_id, date) key."""
        existing = (
            self.db.query(DemandSnapshot)
            .filter(
                DemandSnapshot.region_id == region_id,
                DemandSnapshot.product_id == product_id,
                DemandSnapshot.date == snapshot_date,
            )
            .first()
        )
        if existing:
            for field, value in data.items():
                if hasattr(existing, field):
                    setattr(existing, field, value)
            self.db.commit()
            self.db.refresh(existing)
            return existing

        snapshot = DemandSnapshot(
            id=str(uuid.uuid4()),
            region_id=region_id,
            product_id=product_id,
            date=snapshot_date,
            **{k: v for k, v in data.items() if hasattr(DemandSnapshot, k)},
        )
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)
        return snapshot

    def get_trend(
        self,
        region_id: str,
        product_id: Optional[str],
        days: int = 30,
    ) -> List[DemandSnapshot]:
        """Return the last N days of demand snapshots for a region/product, oldest-first."""
        q = self.db.query(DemandSnapshot).filter(
            DemandSnapshot.region_id == region_id,
        )
        if product_id is not None:
            q = q.filter(DemandSnapshot.product_id == product_id)
        else:
            q = q.filter(DemandSnapshot.product_id.is_(None))

        return (
            q.order_by(DemandSnapshot.date.desc())
            .limit(days)
            .all()[::-1]  # reverse so result is oldest → newest
        )
