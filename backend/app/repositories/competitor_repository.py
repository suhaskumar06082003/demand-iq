"""DemandIQ Competitor repository."""
from typing import Dict, List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.competitor import Competitor
from app.repositories.base import BaseRepository
from app.utils.enums import ProductCategory


class CompetitorRepository(BaseRepository[Competitor]):
    def __init__(self, db: Session):
        super().__init__(Competitor, db)

    def get_by_category(self, category: ProductCategory) -> List[Competitor]:
        """Return all competitors in the given product category."""
        return (
            self.db.query(Competitor)
            .filter(Competitor.category == category)
            .order_by(Competitor.market_share_pct.desc())
            .all()
        )

    def get_by_product(self, product_id: str) -> List[Competitor]:
        """Return competitors linked to a specific product (our competing SKU)."""
        return (
            self.db.query(Competitor)
            .filter(Competitor.product_id == product_id)
            .order_by(Competitor.market_share_pct.desc())
            .all()
        )

    def get_by_region_and_category(
        self, region_id: str, category: ProductCategory
    ) -> List[Competitor]:
        """Return competitors in a category filtered to a specific region."""
        return (
            self.db.query(Competitor)
            .filter(
                Competitor.region_id == region_id,
                Competitor.category == category,
            )
            .order_by(Competitor.market_share_pct.desc())
            .all()
        )

    def get_market_analysis(
        self,
        category: ProductCategory,
        region_id: Optional[str] = None,
    ) -> Dict:
        """Summarise competitive landscape for a category (and optional region).

        Returns:
            {
                total_market_share_accounted: float,
                leaders: [{brand, market_share, why_winning}],
                our_position: str,
            }
        """
        q = self.db.query(Competitor).filter(Competitor.category == category)
        if region_id is not None:
            q = q.filter(Competitor.region_id == region_id)

        competitors = q.order_by(Competitor.market_share_pct.desc()).all()

        total_accounted = sum(float(c.market_share_pct or 0) for c in competitors)

        leaders = []
        for c in competitors[:5]:  # top 5 leaders
            why_winning_parts = []
            if c.quick_commerce_available:
                why_winning_parts.append("quick commerce presence")
            if c.ecommerce_rating and float(c.ecommerce_rating) >= 4.0:
                why_winning_parts.append(
                    f"strong ecommerce rating ({float(c.ecommerce_rating):.1f})"
                )
            if float(c.distribution_score or 0) >= 0.7:
                why_winning_parts.append("wide distribution network")
            if not why_winning_parts:
                why_winning_parts.append("strong brand recall")

            leaders.append(
                {
                    "brand": c.brand,
                    "market_share": float(c.market_share_pct or 0),
                    "why_winning": "; ".join(why_winning_parts),
                }
            )

        if total_accounted >= 70:
            our_position = "Market dominated by tracked competitors — limited headroom"
        elif total_accounted >= 50:
            our_position = "Competitive market — focus on differentiation and distribution"
        else:
            our_position = "Fragmented market — opportunity to capture unaccounted share"

        return {
            "total_market_share_accounted": round(total_accounted, 2),
            "leaders": leaders,
            "our_position": our_position,
        }

    def get_quick_commerce_leaders(self, category: ProductCategory) -> List[Competitor]:
        """Return competitors with quick commerce presence sorted by ecommerce rating desc."""
        return (
            self.db.query(Competitor)
            .filter(
                Competitor.category == category,
                Competitor.quick_commerce_available == True,  # noqa: E712
            )
            .order_by(Competitor.ecommerce_rating.desc().nullslast())
            .all()
        )
