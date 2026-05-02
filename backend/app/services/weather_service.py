"""Weather service — syncs live weather to DB and provides demand factors."""
from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models.geo_region import GeoRegion
from app.db.models.weather_data import WeatherData
from app.integrations.weather.client import WeatherAPIClient
from app.utils.enums import RegionLevel, WeatherType


# ---------------------------------------------------------------------------
# Sync
# ---------------------------------------------------------------------------

async def sync_weather_for_all_regions(db: Session) -> dict:
    """Fetch live weather for every geo-region that has coordinates.

    Only queries regions at district and pincode levels (the most granular
    levels that have reliable lat/lon data and matter for demand modelling).

    Upserts into the weather_data table — updates today's row if it already
    exists, inserts a new row otherwise.

    Returns:
        {"synced": int, "errors": int, "source": "live" | "mock"}
    """
    client = WeatherAPIClient()
    today = date.today()

    regions: list[GeoRegion] = (
        db.query(GeoRegion)
        .filter(
            GeoRegion.latitude.isnot(None),
            GeoRegion.level.in_([RegionLevel.DISTRICT.value, RegionLevel.PINCODE.value]),
        )
        .all()
    )

    synced = 0
    errors = 0
    sources: list[str] = []

    for region in regions:
        try:
            lat = float(region.latitude)
            lon = float(region.longitude)
            weather_dict = await client.get_current_weather(lat, lon)
            sources.append(weather_dict.get("source", "mock"))

            weather_type_str = weather_dict.get("weather_type", "sunny")
            # Coerce to WeatherType enum safely
            try:
                weather_type = WeatherType(weather_type_str)
            except ValueError:
                weather_type = WeatherType.SUNNY

            # Check for existing row for today
            existing: Optional[WeatherData] = (
                db.query(WeatherData)
                .filter(
                    WeatherData.region_id == region.id,
                    WeatherData.date == today,
                )
                .first()
            )

            if existing:
                existing.temperature_max = weather_dict.get("temp_max")
                existing.temperature_min = weather_dict.get("temp_min")
                existing.rainfall_mm = weather_dict.get("rainfall_mm", 0.0)
                existing.humidity_pct = weather_dict.get("humidity_pct")
                existing.weather_type = weather_type
            else:
                new_record = WeatherData(
                    id=str(uuid.uuid4()),
                    region_id=region.id,
                    date=today,
                    temperature_max=weather_dict.get("temp_max"),
                    temperature_min=weather_dict.get("temp_min"),
                    rainfall_mm=weather_dict.get("rainfall_mm", 0.0),
                    humidity_pct=weather_dict.get("humidity_pct"),
                    weather_type=weather_type,
                )
                db.add(new_record)

            db.commit()
            synced += 1

        except IntegrityError:
            db.rollback()
            # Race condition — row already inserted concurrently; not an error
            synced += 1
        except Exception:
            db.rollback()
            errors += 1

    # Determine dominant source
    live_count = sources.count("live")
    dominant_source = "live" if live_count > len(sources) / 2 else "mock"

    return {
        "synced": synced,
        "errors": errors,
        "source": dominant_source if sources else "mock",
    }


# ---------------------------------------------------------------------------
# Query helpers
# ---------------------------------------------------------------------------

def get_weather_factor_for_region(
    db: Session,
    region_id: str,
    category: str,
) -> float:
    """Return the demand multiplier for today's weather in a region.

    Args:
        db: Active SQLAlchemy session.
        region_id: GeoRegion primary key.
        category: ProductCategory enum value string (e.g. "beverages").

    Returns:
        Float multiplier; 1.0 if no weather data is available for today.
    """
    today = date.today()
    record: Optional[WeatherData] = (
        db.query(WeatherData)
        .filter(
            WeatherData.region_id == region_id,
            WeatherData.date == today,
        )
        .first()
    )

    if not record:
        return 1.0

    return WeatherAPIClient.get_weather_factor(record.weather_type.value, category)


def get_current_weather_for_region(
    db: Session,
    region_id: str,
) -> Optional[dict]:
    """Return today's weather_data record as a dict, or None if absent.

    Args:
        db: Active SQLAlchemy session.
        region_id: GeoRegion primary key.

    Returns:
        Dict with weather fields or None.
    """
    today = date.today()
    record: Optional[WeatherData] = (
        db.query(WeatherData)
        .filter(
            WeatherData.region_id == region_id,
            WeatherData.date == today,
        )
        .first()
    )

    if not record:
        return None

    return {
        "id": record.id,
        "region_id": record.region_id,
        "date": record.date.isoformat(),
        "temperature_max": float(record.temperature_max) if record.temperature_max is not None else None,
        "temperature_min": float(record.temperature_min) if record.temperature_min is not None else None,
        "rainfall_mm": float(record.rainfall_mm) if record.rainfall_mm is not None else 0.0,
        "humidity_pct": float(record.humidity_pct) if record.humidity_pct is not None else None,
        "weather_type": record.weather_type.value,
    }
