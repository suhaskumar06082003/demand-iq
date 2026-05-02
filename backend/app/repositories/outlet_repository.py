"""DemandIQ Outlet repository."""
from typing import Dict, List

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.outlet import Outlet
from app.repositories.base import BaseRepository
from app.utils.enums import ChannelType


class OutletRepository(BaseRepository[Outlet]):
    def __init__(self, db: Session):
        super().__init__(Outlet, db)

    def get_by_region(self, region_id: str, active_only: bool = True) -> List[Outlet]:
        """Return outlets for a region, optionally restricted to active ones."""
        q = self.db.query(Outlet).filter(Outlet.region_id == region_id)
        if active_only:
            q = q.filter(Outlet.is_active == True)  # noqa: E712
        return q.order_by(Outlet.name).all()

    def get_coverage_by_region(self, region_id: str) -> Dict:
        """Return outlet coverage statistics for a region.

        Returns:
            {
                total_outlets: int,
                active_outlets: int,
                by_type: {channel_value: int, ...},
                coverage_pct: float,
            }
        """
        total = (
            self.db.query(Outlet)
            .filter(Outlet.region_id == region_id)
            .count()
        )
        active = (
            self.db.query(Outlet)
            .filter(Outlet.region_id == region_id, Outlet.is_active == True)  # noqa: E712
            .count()
        )

        type_rows = (
            self.db.query(
                Outlet.outlet_type,
                func.count(Outlet.id).label("cnt"),
            )
            .filter(Outlet.region_id == region_id, Outlet.is_active == True)  # noqa: E712
            .group_by(Outlet.outlet_type)
            .all()
        )
        by_type: Dict[str, int] = {
            row.outlet_type.value if row.outlet_type else "unknown": int(row.cnt)
            for row in type_rows
        }
        # Ensure all channel types appear even if zero
        for ct in ChannelType:
            by_type.setdefault(ct.value, 0)

        coverage_pct = round((active / total * 100) if total > 0 else 0.0, 2)

        return {
            "total_outlets": total,
            "active_outlets": active,
            "by_type": by_type,
            "coverage_pct": coverage_pct,
        }

    def count_by_tenant(self, tenant_id: str) -> int:
        """Return the total number of outlets belonging to a tenant."""
        return (
            self.db.query(Outlet)
            .filter(Outlet.tenant_id == tenant_id)
            .count()
        )
