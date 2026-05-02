"""Weather routes — sync and query regional weather."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, AnalystDep, CurrentUserDep
from app.integrations.weather.client import WeatherAPIClient
from app.services.weather_service import (
    get_current_weather_for_region,
    get_weather_factor_for_region,
    sync_weather_for_all_regions,
)
from app.utils.enums import ProductCategory

router = APIRouter(tags=["weather"])

# All product categories for per-category factor response
_ALL_CATEGORIES = [cat.value for cat in ProductCategory]


@router.post("/sync")
async def sync_weather(
    db: Session = Depends(get_db),
    current_user: AnalystDep = None,
) -> dict:
    """Trigger a live weather sync for all geo-regions with coordinates.

    Upserts today's weather into the weather_data table.
    Requires at least Analyst role.
    """
    result = await sync_weather_for_all_regions(db)
    return result


@router.get("/current/{region_id}")
def get_weather(
    region_id: str,
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
) -> dict:
    """Return today's weather for a region plus the demand factor per product category.

    Returns:
        {
            "region_id": str,
            "weather": dict | None,
            "demand_factors": {category: float, ...}
        }
    """
    weather = get_current_weather_for_region(db, region_id)

    if weather is None:
        # Region may not have weather data yet — return neutral factors
        demand_factors = {cat: 1.0 for cat in _ALL_CATEGORIES}
        return {
            "region_id": region_id,
            "weather": None,
            "demand_factors": demand_factors,
        }

    weather_type = weather.get("weather_type", "sunny")
    demand_factors = {
        cat: WeatherAPIClient.get_weather_factor(weather_type, cat)
        for cat in _ALL_CATEGORIES
    }

    return {
        "region_id": region_id,
        "weather": weather,
        "demand_factors": demand_factors,
    }
