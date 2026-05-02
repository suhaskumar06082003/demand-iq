"""DemandIQ GeoRegion repository."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.db.models.geo_region import GeoRegion
from app.repositories.base import BaseRepository
from app.utils.enums import RegionLevel


class RegionRepository(BaseRepository[GeoRegion]):
    def __init__(self, db: Session):
        super().__init__(GeoRegion, db)

    def get_by_code(self, code: str) -> Optional[GeoRegion]:
        """Return the region with the given unique code."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.code == code)
            .first()
        )

    def get_by_level(
        self, level: RegionLevel, skip: int = 0, limit: int = 100
    ) -> List[GeoRegion]:
        """Return all regions at the given geographic level."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.level == level)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_pincode(self, pincode: str) -> Optional[GeoRegion]:
        """Return the pincode-level region that matches the given pincode string."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.pincode == pincode)
            .first()
        )

    def get_children(self, parent_id: str) -> List[GeoRegion]:
        """Return all direct children of the given parent region."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.parent_id == parent_id)
            .all()
        )

    def get_states(self) -> List[GeoRegion]:
        """Return all state-level regions ordered by name."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.level == RegionLevel.STATE)
            .order_by(GeoRegion.name)
            .all()
        )

    def get_districts_by_state(self, state_name: str) -> List[GeoRegion]:
        """Return all district-level regions that belong to the given state."""
        return (
            self.db.query(GeoRegion)
            .filter(
                GeoRegion.level == RegionLevel.DISTRICT,
                GeoRegion.state_name == state_name,
            )
            .order_by(GeoRegion.name)
            .all()
        )

    def search(self, query: str, limit: int = 20) -> List[GeoRegion]:
        """Full-text style search across name, code, and pincode fields."""
        pattern = f"%{query}%"
        return (
            self.db.query(GeoRegion)
            .filter(
                or_(
                    GeoRegion.name.ilike(pattern),
                    GeoRegion.code.ilike(pattern),
                    GeoRegion.pincode.ilike(pattern),
                )
            )
            .limit(limit)
            .all()
        )

    def get_by_state_name(self, state_name: str) -> List[GeoRegion]:
        """Return all regions (any level) that belong to the given state."""
        return (
            self.db.query(GeoRegion)
            .filter(GeoRegion.state_name == state_name)
            .order_by(GeoRegion.level, GeoRegion.name)
            .all()
        )
