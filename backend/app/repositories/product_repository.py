"""DemandIQ Product repository."""
from typing import List, Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db.models.product import Product
from app.repositories.base import BaseRepository
from app.utils.enums import ProductCategory


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session):
        super().__init__(Product, db)

    def get_by_sku(self, sku: str) -> Optional[Product]:
        """Return the product with the given unique SKU, or None."""
        return self.db.query(Product).filter(Product.sku == sku).first()

    def get_by_category(
        self, category: ProductCategory, skip: int = 0, limit: int = 50
    ) -> List[Product]:
        """Return all products in the given category."""
        return (
            self.db.query(Product)
            .filter(Product.category == category)
            .order_by(Product.name)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_brand(self, brand: str) -> List[Product]:
        """Return all products from the given brand (case-insensitive)."""
        return (
            self.db.query(Product)
            .filter(Product.brand.ilike(f"%{brand}%"))
            .order_by(Product.name)
            .all()
        )

    def search(self, query: str, limit: int = 20) -> List[Product]:
        """Full-text style search across name, brand, SKU, and sub-category."""
        pattern = f"%{query}%"
        return (
            self.db.query(Product)
            .filter(
                or_(
                    Product.name.ilike(pattern),
                    Product.brand.ilike(pattern),
                    Product.sku.ilike(pattern),
                    Product.sub_category.ilike(pattern),
                )
            )
            .order_by(Product.name)
            .limit(limit)
            .all()
        )

    def get_price_range(
        self, min_price: float, max_price: float, category: Optional[ProductCategory] = None
    ) -> List[Product]:
        """Return products within the given MRP price range."""
        q = self.db.query(Product).filter(
            Product.mrp >= min_price, Product.mrp <= max_price
        )
        if category:
            q = q.filter(Product.category == category)
        return q.order_by(Product.mrp).all()
