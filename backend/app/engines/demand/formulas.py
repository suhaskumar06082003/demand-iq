"""DemandIQ Core Demand Calculation Engine.

Formula:
    adjusted_demand = base_demand × weather_factor × season_factor × promo_factor × competitor_factor

Base demand:
    base_demand = (population × per_capita_consumption × brand_share) / 365
"""
from dataclasses import dataclass
from datetime import date
from typing import Optional
from app.utils.enums import ProductCategory, IncomeClass
from app.utils.dates import get_season, is_festival_season
from app.core.constants import (
    PER_CAPITA_CONSUMPTION, SEASONAL_MULTIPLIERS, FESTIVAL_BOOST,
    URBAN_RURAL_RATIO, WEATHER_IMPACT, PRICE_ELASTICITY
)


@dataclass
class DemandInput:
    population: int
    income_class: IncomeClass
    urban_pct: float           # 0–1
    category: ProductCategory
    brand_market_share: float  # 0–1  (brand's estimated share of the category)
    calculation_date: date
    weather_type: Optional[str] = None   # e.g. 'rainy'
    promo_discount_pct: float = 0.0
    competitor_factor: float = 1.0       # <1 means competitor pressure


@dataclass
class DemandOutput:
    base_demand: float
    weather_factor: float
    season_factor: float
    promo_factor: float
    competitor_factor: float
    adjusted_demand: float
    annual_market_size: float
    monthly_opportunity: float


def calculate_base_demand(inp: DemandInput) -> float:
    cat_key = inp.category.value
    ic_key = inp.income_class.value
    cat_map: dict = PER_CAPITA_CONSUMPTION.get(cat_key, {})
    base_per_capita: float = float(cat_map.get(ic_key, cat_map.get("middle", 50)))

    urban_ratio: float = float(URBAN_RURAL_RATIO.get(cat_key, 1.2))
    # Weighted blend: urban fraction gets urban_ratio × base, rural gets 1×
    adjusted_per_capita = base_per_capita * (
        inp.urban_pct * urban_ratio + (1.0 - inp.urban_pct)
    )

    annual_category_demand = inp.population * adjusted_per_capita
    annual_brand_demand = annual_category_demand * inp.brand_market_share
    return annual_brand_demand / 365.0


def calculate_season_factor(category: ProductCategory, calc_date: date) -> float:
    cat_key = category.value
    season = get_season(calc_date)
    season_mult: dict = SEASONAL_MULTIPLIERS.get(cat_key, {})
    factor = float(season_mult.get(season, 1.0))
    if is_festival_season(calc_date):
        festival = float(FESTIVAL_BOOST.get(cat_key, 1.1))
        factor *= festival
    return round(min(factor, 3.0), 3)


def calculate_weather_factor(weather_type: Optional[str], category: ProductCategory) -> float:
    if not weather_type:
        return 1.0
    cat_key = category.value
    cat_weather: dict = WEATHER_IMPACT.get(cat_key, {})
    return float(cat_weather.get(weather_type, 1.0))


def calculate_promo_factor(discount_pct: float, category: ProductCategory) -> float:
    if discount_pct <= 0:
        return 1.0
    elasticity = abs(float(PRICE_ELASTICITY.get(category.value, -1.2)))
    lift = 1.0 + elasticity * (discount_pct / 100.0)
    return round(min(lift, 2.5), 3)


def calculate_demand(inp: DemandInput) -> DemandOutput:
    base = calculate_base_demand(inp)
    wf = calculate_weather_factor(inp.weather_type, inp.category)
    sf = calculate_season_factor(inp.category, inp.calculation_date)
    pf = calculate_promo_factor(inp.promo_discount_pct, inp.category)
    cf = inp.competitor_factor

    adjusted = base * wf * sf * pf * cf

    cat_map = PER_CAPITA_CONSUMPTION.get(inp.category.value, {})
    base_pc = float(cat_map.get(inp.income_class.value, 50))
    annual_market = inp.population * base_pc

    return DemandOutput(
        base_demand=round(base, 2),
        weather_factor=round(wf, 3),
        season_factor=round(sf, 3),
        promo_factor=round(pf, 3),
        competitor_factor=round(cf, 3),
        adjusted_demand=round(adjusted, 2),
        annual_market_size=round(annual_market, 2),
        monthly_opportunity=round(adjusted * 30, 2),
    )
