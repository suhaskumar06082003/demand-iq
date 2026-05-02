"""DemandIQ SalesTransaction repository."""
from datetime import date
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.db.models.sales_transaction import SalesTransaction
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.repositories.base import BaseRepository
from app.utils.enums import ChannelType


class SalesRepository(BaseRepository[SalesTransaction]):
    def __init__(self, db: Session):
        super().__init__(SalesTransaction, db)

    def get_by_region_and_date_range(
        self, region_id: str, start: date, end: date
    ) -> List[SalesTransaction]:
        """All transactions for a region within the inclusive date range."""
        return (
            self.db.query(SalesTransaction)
            .filter(
                SalesTransaction.region_id == region_id,
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
            .order_by(SalesTransaction.date)
            .all()
        )

    def get_by_product_and_date_range(
        self, product_id: str, start: date, end: date
    ) -> List[SalesTransaction]:
        """All transactions for a product within the inclusive date range."""
        return (
            self.db.query(SalesTransaction)
            .filter(
                SalesTransaction.product_id == product_id,
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
            .order_by(SalesTransaction.date)
            .all()
        )

    def get_daily_aggregates(
        self,
        region_id: str,
        product_id: Optional[str],
        start: date,
        end: date,
    ) -> List[Dict]:
        """Return daily totals of quantity and revenue for the given region/product/range.

        Each dict has keys: date, total_quantity, total_revenue.
        """
        q = (
            self.db.query(
                SalesTransaction.date,
                func.sum(SalesTransaction.quantity).label("total_quantity"),
                func.sum(SalesTransaction.revenue).label("total_revenue"),
            )
            .filter(
                SalesTransaction.region_id == region_id,
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
        )
        if product_id is not None:
            q = q.filter(SalesTransaction.product_id == product_id)

        rows = q.group_by(SalesTransaction.date).order_by(SalesTransaction.date).all()
        return [
            {
                "date": row.date,
                "total_quantity": int(row.total_quantity or 0),
                "total_revenue": float(row.total_revenue or 0),
            }
            for row in rows
        ]

    def get_monthly_aggregates(self, region_id: str, year: int) -> List[Dict]:
        """Return monthly totals of quantity and revenue for a region in a calendar year.

        Each dict has keys: month (1-12), total_quantity, total_revenue.
        """
        rows = (
            self.db.query(
                func.month(SalesTransaction.date).label("month"),
                func.sum(SalesTransaction.quantity).label("total_quantity"),
                func.sum(SalesTransaction.revenue).label("total_revenue"),
            )
            .filter(
                SalesTransaction.region_id == region_id,
                func.year(SalesTransaction.date) == year,
            )
            .group_by(func.month(SalesTransaction.date))
            .order_by(func.month(SalesTransaction.date))
            .all()
        )
        return [
            {
                "month": int(row.month),
                "total_quantity": int(row.total_quantity or 0),
                "total_revenue": float(row.total_revenue or 0),
            }
            for row in rows
        ]

    def get_top_products_by_region(
        self,
        region_id: str,
        limit: int,
        start: date,
        end: date,
    ) -> List[Dict]:
        """Top products by total revenue in a region over the date range.

        Returns a list of dicts with keys:
        product_id, product_name, total_quantity, total_revenue, rank.
        """
        rows = (
            self.db.query(
                SalesTransaction.product_id,
                Product.name.label("product_name"),
                func.sum(SalesTransaction.quantity).label("total_quantity"),
                func.sum(SalesTransaction.revenue).label("total_revenue"),
            )
            .join(Product, Product.id == SalesTransaction.product_id)
            .filter(
                SalesTransaction.region_id == region_id,
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
            .group_by(SalesTransaction.product_id, Product.name)
            .order_by(func.sum(SalesTransaction.revenue).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "total_quantity": int(row.total_quantity or 0),
                "total_revenue": float(row.total_revenue or 0),
                "rank": idx + 1,
            }
            for idx, row in enumerate(rows)
        ]

    def get_channel_split(self, region_id: str, start: date, end: date) -> Dict:
        """Return sales breakdown by channel type for a region.

        Returns:
            {channel_type_value: {quantity, revenue, pct}, ...}
        """
        rows = (
            self.db.query(
                SalesTransaction.channel,
                func.sum(SalesTransaction.quantity).label("quantity"),
                func.sum(SalesTransaction.revenue).label("revenue"),
            )
            .filter(
                SalesTransaction.region_id == region_id,
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
            .group_by(SalesTransaction.channel)
            .all()
        )

        total_revenue = sum(float(r.revenue or 0) for r in rows)
        result: Dict = {}
        for row in rows:
            channel_key = row.channel.value if row.channel else ChannelType.GENERAL_TRADE.value
            rev = float(row.revenue or 0)
            result[channel_key] = {
                "quantity": int(row.quantity or 0),
                "revenue": rev,
                "pct": round((rev / total_revenue * 100) if total_revenue > 0 else 0.0, 2),
            }
        return result

    def get_total_revenue_by_region(
        self, start: date, end: date, limit: int = 20
    ) -> List[Dict]:
        """Top regions by total revenue in the date range.

        Returns a list of dicts:
        [{region_id, region_name, state_name, total_revenue}]
        sorted descending by total_revenue.
        """
        rows = (
            self.db.query(
                SalesTransaction.region_id,
                GeoRegion.name.label("region_name"),
                GeoRegion.state_name,
                func.sum(SalesTransaction.revenue).label("total_revenue"),
            )
            .join(GeoRegion, GeoRegion.id == SalesTransaction.region_id)
            .filter(
                SalesTransaction.date >= start,
                SalesTransaction.date <= end,
            )
            .group_by(
                SalesTransaction.region_id,
                GeoRegion.name,
                GeoRegion.state_name,
            )
            .order_by(func.sum(SalesTransaction.revenue).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "region_id": row.region_id,
                "region_name": row.region_name,
                "state_name": row.state_name,
                "total_revenue": float(row.total_revenue or 0),
            }
            for row in rows
        ]
