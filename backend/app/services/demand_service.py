"""DemandIQ Demand Estimation Service."""
from datetime import date
from typing import Optional
from sqlalchemy.orm import Session

from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.weather_data import WeatherData
from app.db.models.promotion import Promotion
from app.engines.demand.formulas import DemandInput, calculate_demand
from app.engines.demand.scoring import calculate_opportunity_score
from app.repositories.demand_repository import DemandRepository
from app.schemas.demand import DemandEstimateResponse, DemandFactors
from app.utils.enums import ProductCategory, IncomeClass
from app.utils.dates import get_today
import uuid


# Default brand market share when not provided (20% is a typical mid-tier brand)
DEFAULT_BRAND_SHARE = 0.20
DEFAULT_AVG_PRICE = 20.0


def get_demand_estimate(
    db: Session,
    region_id: str,
    product_id: Optional[str] = None,
    calc_date: Optional[date] = None,
) -> DemandEstimateResponse:
    calc_date = calc_date or get_today()

    region: GeoRegion = db.query(GeoRegion).filter(GeoRegion.id == region_id).first()
    if not region:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Region", region_id)

    product: Optional[Product] = None
    category = ProductCategory.BEVERAGES
    avg_price = DEFAULT_AVG_PRICE
    if product_id:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            category = product.category
            avg_price = float(product.price)

    # Get weather factor if available
    weather = db.query(WeatherData).filter(
        WeatherData.region_id == region_id,
        WeatherData.date == calc_date,
    ).first()
    weather_type = weather.weather_type.value if weather else None

    # Get active promotion factor
    promo_discount = 0.0
    if product_id:
        promo = db.query(Promotion).filter(
            Promotion.product_id == product_id,
            Promotion.is_active == True,
            Promotion.start_date <= calc_date,
            Promotion.end_date >= calc_date,
        ).first()
        if promo and promo.discount_pct:
            promo_discount = float(promo.discount_pct)

    income_class = region.income_class or IncomeClass.MIDDLE
    urban_pct = float(region.urban_population_pct or 30.0) / 100.0

    demand_input = DemandInput(
        population=int(region.population or 100_000),
        income_class=income_class,
        urban_pct=urban_pct,
        category=category,
        brand_market_share=DEFAULT_BRAND_SHARE,
        calculation_date=calc_date,
        weather_type=weather_type,
        promo_discount_pct=promo_discount,
        competitor_factor=1.0,
    )
    result = calculate_demand(demand_input)

    # Get actual sales from DB snapshot if available
    repo = DemandRepository(db)
    snapshot = repo.get_latest_by_region(region_id, product_id)
    actual_sales = float(snapshot.actual_sales) if snapshot and snapshot.actual_sales else None

    gap = (result.adjusted_demand - actual_sales) if actual_sales is not None else None
    gap_pct = (gap / result.adjusted_demand * 100) if (gap is not None and result.adjusted_demand > 0) else None

    # Use existing gap_score from latest snapshot when no actual_sales available
    coverage_score = float(snapshot.coverage_score) if snapshot else 0.5
    existing_gap_score = float(snapshot.gap_score) if (snapshot and snapshot.gap_score is not None) else None

    opp_score = calculate_opportunity_score(
        estimated_demand=result.adjusted_demand,
        actual_sales=actual_sales or 0.0,
        coverage_score=coverage_score,
        avg_price=avg_price,
        population=int(region.population or 100_000),
    )

    # Persist snapshot
    repo.upsert(
        region_id=region_id,
        product_id=product_id,
        snapshot_date=calc_date,
        data={
            "base_demand": result.base_demand,
            "weather_factor": result.weather_factor,
            "season_factor": result.season_factor,
            "promo_factor": result.promo_factor,
            "competitor_factor": result.competitor_factor,
            "adjusted_demand": result.adjusted_demand,
            "actual_sales": actual_sales,
            "coverage_score": coverage_score,
            "gap_score": max(0.0, gap_pct / 100.0) if gap_pct is not None else (existing_gap_score or 0.0),
            "opportunity_value": opp_score.opportunity_value,
        },
    )

    return DemandEstimateResponse(
        region_id=region_id,
        region_name=region.name,
        product_id=product_id,
        product_name=product.name if product else None,
        date=calc_date,
        base_demand=result.base_demand,
        adjusted_demand=result.adjusted_demand,
        actual_sales=actual_sales,
        gap=round(gap, 2) if gap is not None else None,
        gap_pct=round(gap_pct, 2) if gap_pct is not None else None,
        opportunity_value=opp_score.opportunity_value,
        factors=DemandFactors(
            weather_factor=result.weather_factor,
            season_factor=result.season_factor,
            promo_factor=result.promo_factor,
            competitor_factor=result.competitor_factor,
            coverage_score=coverage_score,
        ),
        data_quality_score=float(snapshot.data_quality_score) if snapshot else 0.8,
    )
