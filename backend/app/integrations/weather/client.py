"""OpenWeatherMap API client for real-time weather data."""
from __future__ import annotations

import httpx

from app.core.config import settings
from app.utils.enums import WeatherType

# ---------------------------------------------------------------------------
# Mock / fallback response used when the API key is absent or the request fails
# ---------------------------------------------------------------------------
_MOCK_WEATHER: dict = {
    "temp_max": 34.0,
    "temp_min": 22.0,
    "rainfall_mm": 0.0,
    "humidity_pct": 45.0,
    "weather_type": "sunny",
    "source": "mock",
}

# ---------------------------------------------------------------------------
# OWM condition-code → WeatherType mapping
# ---------------------------------------------------------------------------
# Full OWM condition-code table: https://openweathermap.org/weather-conditions
# We apply temperature thresholds after the code check for cold/hot overrides.

def _map_owm_code_to_weather_type(condition_id: int, temp: float) -> str:
    """Derive a WeatherType value from an OWM condition ID and temperature."""
    if 200 <= condition_id <= 232:
        return WeatherType.STORMY.value
    if 500 <= condition_id <= 531:
        return WeatherType.RAINY.value
    if condition_id == 800:
        if temp > 35:
            return WeatherType.HOT.value
        if temp < 15:
            return WeatherType.COLD.value
        return WeatherType.SUNNY.value
    if 801 <= condition_id <= 804:
        if temp < 15:
            return WeatherType.COLD.value
        return WeatherType.CLOUDY.value
    # Remaining groups: drizzle (300-321), atmosphere (701-781), snow (600-622)
    if temp > 35:
        return WeatherType.HOT.value
    if temp < 15:
        return WeatherType.COLD.value
    return WeatherType.CLOUDY.value


# ---------------------------------------------------------------------------
# Demand multiplier table: (weather_type, category) → factor
# ---------------------------------------------------------------------------
_WEATHER_DEMAND_FACTORS: dict[tuple[str, str], float] = {
    # HOT weather boosts cold drinks, suppresses dairy
    ("hot", "beverages"): 1.12,
    ("hot", "dairy"): 0.92,
    ("hot", "frozen"): 1.10,
    ("hot", "snacks"): 0.95,
    ("hot", "personal_care"): 1.05,
    # RAINY weather boosts comfort food / snacks, suppresses field visits
    ("rainy", "snacks"): 1.08,
    ("rainy", "beverages"): 1.04,
    ("rainy", "staples"): 1.06,
    ("rainy", "home_care"): 1.03,
    ("rainy", "frozen"): 0.90,
    # COLD weather: hot beverages up, cold drinks down
    ("cold", "beverages"): 0.88,
    ("cold", "dairy"): 1.05,
    ("cold", "snacks"): 1.06,
    ("cold", "staples"): 1.08,
    ("cold", "personal_care"): 1.04,
    # STORMY: heavy suppression on most categories (people stay home)
    ("stormy", "beverages"): 0.85,
    ("stormy", "snacks"): 1.10,
    ("stormy", "staples"): 1.12,
    ("stormy", "frozen"): 0.80,
    # CLOUDY: mild positive effect on most
    ("cloudy", "beverages"): 0.97,
    ("cloudy", "snacks"): 1.02,
    # SUNNY: default positive for most
    ("sunny", "beverages"): 1.05,
    ("sunny", "personal_care"): 1.02,
}


class WeatherAPIClient:
    """Thin async wrapper around the OpenWeatherMap current-weather endpoint."""

    _BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self) -> None:
        self.api_key: str = settings.openweathermap_api_key

    async def get_current_weather(self, lat: float, lon: float) -> dict:
        """Fetch current weather for the given coordinates.

        Returns a normalised dict with keys:
            temp_max, temp_min, rainfall_mm, humidity_pct, weather_type, source

        Falls back to mock data when the API key is empty or the request fails.
        """
        if not self.api_key:
            return _MOCK_WEATHER.copy()

        url = (
            f"{self._BASE_URL}"
            f"?lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
        )
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()

            main = data.get("main", {})
            rain = data.get("rain", {})
            weather_list = data.get("weather", [{}])
            condition_id = weather_list[0].get("id", 800)

            temp_max = float(main.get("temp_max", main.get("temp", 30.0)))
            temp_min = float(main.get("temp_min", main.get("temp", 20.0)))
            temp_avg = (temp_max + temp_min) / 2
            rainfall_mm = float(rain.get("1h", 0.0))
            humidity_pct = float(main.get("humidity", 50.0))
            weather_type = _map_owm_code_to_weather_type(condition_id, temp_avg)

            return {
                "temp_max": temp_max,
                "temp_min": temp_min,
                "rainfall_mm": rainfall_mm,
                "humidity_pct": humidity_pct,
                "weather_type": weather_type,
                "source": "live",
            }

        except Exception:
            return _MOCK_WEATHER.copy()

    @staticmethod
    def get_weather_factor(weather_type: str, category: str) -> float:
        """Return the demand multiplier for a given weather/category combination.

        Args:
            weather_type: A WeatherType enum value string (e.g. "sunny").
            category: A ProductCategory enum value string (e.g. "beverages").

        Returns:
            A float multiplier; 1.0 means no weather-driven adjustment.
        """
        key = (weather_type.lower(), category.lower())
        return _WEATHER_DEMAND_FACTORS.get(key, 1.0)
