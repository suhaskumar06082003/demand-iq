"""DemandIQ domain constants — consumption benchmarks, multipliers, and market data."""
from app.utils.enums import ProductCategory, IncomeClass, WeatherType, RegionLevel

# ---------------------------------------------------------------------------
# Per-capita annual consumption (units/year) by product category and income class
# Based on Nielsen/IRI India FMCG benchmarks and government household surveys
# ---------------------------------------------------------------------------
PER_CAPITA_CONSUMPTION: dict[str, dict[str, float]] = {
    ProductCategory.BEVERAGES: {
        IncomeClass.LOW: 24,
        IncomeClass.LOWER_MIDDLE: 48,
        IncomeClass.MIDDLE: 72,
        IncomeClass.UPPER_MIDDLE: 120,
        IncomeClass.HIGH: 180,
    },
    ProductCategory.SNACKS: {
        IncomeClass.LOW: 12,
        IncomeClass.LOWER_MIDDLE: 24,
        IncomeClass.MIDDLE: 48,
        IncomeClass.UPPER_MIDDLE: 84,
        IncomeClass.HIGH: 120,
    },
    ProductCategory.DAIRY: {
        IncomeClass.LOW: 36,
        IncomeClass.LOWER_MIDDLE: 60,
        IncomeClass.MIDDLE: 96,
        IncomeClass.UPPER_MIDDLE: 144,
        IncomeClass.HIGH: 192,
    },
    ProductCategory.PERSONAL_CARE: {
        IncomeClass.LOW: 6,
        IncomeClass.LOWER_MIDDLE: 12,
        IncomeClass.MIDDLE: 24,
        IncomeClass.UPPER_MIDDLE: 48,
        IncomeClass.HIGH: 72,
    },
    ProductCategory.HOME_CARE: {
        IncomeClass.LOW: 8,
        IncomeClass.LOWER_MIDDLE: 16,
        IncomeClass.MIDDLE: 24,
        IncomeClass.UPPER_MIDDLE: 36,
        IncomeClass.HIGH: 48,
    },
    ProductCategory.STAPLES: {
        IncomeClass.LOW: 120,
        IncomeClass.LOWER_MIDDLE: 144,
        IncomeClass.MIDDLE: 156,
        IncomeClass.UPPER_MIDDLE: 168,
        IncomeClass.HIGH: 180,
    },
    ProductCategory.CONFECTIONERY: {
        IncomeClass.LOW: 12,
        IncomeClass.LOWER_MIDDLE: 24,
        IncomeClass.MIDDLE: 48,
        IncomeClass.UPPER_MIDDLE: 84,
        IncomeClass.HIGH: 120,
    },
    ProductCategory.FROZEN: {
        IncomeClass.LOW: 4,
        IncomeClass.LOWER_MIDDLE: 12,
        IncomeClass.MIDDLE: 24,
        IncomeClass.UPPER_MIDDLE: 48,
        IncomeClass.HIGH: 84,
    },
    ProductCategory.BAKERY: {
        IncomeClass.LOW: 18,
        IncomeClass.LOWER_MIDDLE: 36,
        IncomeClass.MIDDLE: 60,
        IncomeClass.UPPER_MIDDLE: 96,
        IncomeClass.HIGH: 132,
    },
    ProductCategory.OTHER: {
        IncomeClass.LOW: 10,
        IncomeClass.LOWER_MIDDLE: 20,
        IncomeClass.MIDDLE: 36,
        IncomeClass.UPPER_MIDDLE: 60,
        IncomeClass.HIGH: 90,
    },
}

# ---------------------------------------------------------------------------
# Seasonal demand multipliers by product category and Indian season
# Seasons: 'summer' (Apr-May), 'monsoon' (Jun-Sep), 'winter' (Nov-Feb), 'spring' (Mar)
# ---------------------------------------------------------------------------
SEASONAL_MULTIPLIERS: dict[str, dict[str, float]] = {
    ProductCategory.BEVERAGES: {
        "summer": 1.40,
        "monsoon": 0.90,
        "winter": 0.70,
        "spring": 1.00,
    },
    ProductCategory.SNACKS: {
        "summer": 1.10,
        "monsoon": 1.20,
        "winter": 1.15,
        "spring": 1.00,
    },
    ProductCategory.DAIRY: {
        "summer": 1.20,
        "monsoon": 0.90,
        "winter": 1.10,
        "spring": 1.00,
    },
    ProductCategory.PERSONAL_CARE: {
        "summer": 1.25,
        "monsoon": 0.95,
        "winter": 0.85,
        "spring": 1.00,
    },
    ProductCategory.HOME_CARE: {
        "summer": 1.00,
        "monsoon": 1.15,
        "winter": 0.95,
        "spring": 1.00,
    },
    ProductCategory.STAPLES: {
        "summer": 1.00,
        "monsoon": 1.10,
        "winter": 1.05,
        "spring": 1.00,
    },
    ProductCategory.CONFECTIONERY: {
        "summer": 0.90,
        "monsoon": 1.00,
        "winter": 1.20,
        "spring": 1.10,
    },
    ProductCategory.FROZEN: {
        "summer": 1.80,
        "monsoon": 0.80,
        "winter": 0.50,
        "spring": 1.20,
    },
    ProductCategory.BAKERY: {
        "summer": 0.95,
        "monsoon": 1.00,
        "winter": 1.15,
        "spring": 1.05,
    },
    ProductCategory.OTHER: {
        "summer": 1.00,
        "monsoon": 1.00,
        "winter": 1.00,
        "spring": 1.00,
    },
}

# ---------------------------------------------------------------------------
# Festival season demand boost multipliers (Oct-Nov, Feb-Apr, Dec-Jan)
# ---------------------------------------------------------------------------
FESTIVAL_BOOST: dict[str, float] = {
    ProductCategory.BEVERAGES: 1.30,
    ProductCategory.SNACKS: 1.50,
    ProductCategory.DAIRY: 1.20,
    ProductCategory.PERSONAL_CARE: 1.20,
    ProductCategory.HOME_CARE: 1.10,
    ProductCategory.STAPLES: 1.40,
    ProductCategory.CONFECTIONERY: 2.50,
    ProductCategory.FROZEN: 1.15,
    ProductCategory.BAKERY: 1.35,
    ProductCategory.OTHER: 1.15,
}

# ---------------------------------------------------------------------------
# Urban-to-rural consumption ratio by category
# >1.0 means urban consumes more; <1.0 means rural consumes more
# ---------------------------------------------------------------------------
URBAN_RURAL_RATIO: dict[str, float] = {
    ProductCategory.BEVERAGES: 1.60,
    ProductCategory.SNACKS: 1.40,
    ProductCategory.DAIRY: 1.10,
    ProductCategory.PERSONAL_CARE: 2.00,
    ProductCategory.HOME_CARE: 1.70,
    ProductCategory.STAPLES: 0.90,
    ProductCategory.CONFECTIONERY: 1.50,
    ProductCategory.FROZEN: 2.50,
    ProductCategory.BAKERY: 1.80,
    ProductCategory.OTHER: 1.20,
}

# ---------------------------------------------------------------------------
# Weather impact multipliers on demand by product category and weather type
# ---------------------------------------------------------------------------
WEATHER_IMPACT: dict[str, dict[str, float]] = {
    ProductCategory.BEVERAGES: {
        WeatherType.SUNNY: 1.10,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 0.85,
        WeatherType.STORMY: 0.70,
        WeatherType.COLD: 0.75,
        WeatherType.HOT: 1.35,
    },
    ProductCategory.SNACKS: {
        WeatherType.SUNNY: 1.05,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 1.15,
        WeatherType.STORMY: 0.80,
        WeatherType.COLD: 1.10,
        WeatherType.HOT: 0.95,
    },
    ProductCategory.DAIRY: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 0.90,
        WeatherType.STORMY: 0.75,
        WeatherType.COLD: 1.10,
        WeatherType.HOT: 0.85,
    },
    ProductCategory.PERSONAL_CARE: {
        WeatherType.SUNNY: 1.05,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 1.10,
        WeatherType.STORMY: 0.90,
        WeatherType.COLD: 1.15,
        WeatherType.HOT: 1.20,
    },
    ProductCategory.HOME_CARE: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 1.05,
        WeatherType.STORMY: 0.90,
        WeatherType.COLD: 1.00,
        WeatherType.HOT: 1.00,
    },
    ProductCategory.STAPLES: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 1.05,
        WeatherType.STORMY: 1.10,
        WeatherType.COLD: 1.05,
        WeatherType.HOT: 0.95,
    },
    ProductCategory.CONFECTIONERY: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.05,
        WeatherType.RAINY: 1.10,
        WeatherType.STORMY: 0.80,
        WeatherType.COLD: 1.20,
        WeatherType.HOT: 0.85,
    },
    ProductCategory.FROZEN: {
        WeatherType.SUNNY: 1.30,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 0.70,
        WeatherType.STORMY: 0.50,
        WeatherType.COLD: 0.40,
        WeatherType.HOT: 1.80,
    },
    ProductCategory.BAKERY: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.05,
        WeatherType.RAINY: 1.10,
        WeatherType.STORMY: 0.80,
        WeatherType.COLD: 1.15,
        WeatherType.HOT: 0.90,
    },
    ProductCategory.OTHER: {
        WeatherType.SUNNY: 1.00,
        WeatherType.CLOUDY: 1.00,
        WeatherType.RAINY: 1.00,
        WeatherType.STORMY: 0.90,
        WeatherType.COLD: 1.00,
        WeatherType.HOT: 1.00,
    },
}

# ---------------------------------------------------------------------------
# Price elasticity of demand (negative = demand falls when price rises)
# ---------------------------------------------------------------------------
PRICE_ELASTICITY: dict[str, float] = {
    ProductCategory.BEVERAGES: -1.20,
    ProductCategory.SNACKS: -1.00,
    ProductCategory.DAIRY: -0.60,
    ProductCategory.PERSONAL_CARE: -0.80,
    ProductCategory.HOME_CARE: -0.70,
    ProductCategory.STAPLES: -0.30,
    ProductCategory.CONFECTIONERY: -1.10,
    ProductCategory.FROZEN: -1.40,
    ProductCategory.BAKERY: -0.90,
    ProductCategory.OTHER: -0.80,
}

# ---------------------------------------------------------------------------
# Minimum outlet coverage threshold — outlets per 1,000 population
# Used to flag coverage gaps at each geographic level
# ---------------------------------------------------------------------------
MIN_COVERAGE_THRESHOLD: dict[str, float] = {
    RegionLevel.COUNTRY: 1.0,
    RegionLevel.STATE: 1.5,
    RegionLevel.DISTRICT: 2.0,
    RegionLevel.TALUK: 3.0,
    RegionLevel.PINCODE: 4.0,
}

# ---------------------------------------------------------------------------
# Approximate annual category market size in India (₹ Crores, FY 2023-24)
# Source: Statista, EY, Nielsen estimates
# ---------------------------------------------------------------------------
CATEGORY_MARKET_SIZE_CR: dict[str, float] = {
    ProductCategory.BEVERAGES: 1_40_000,      # ₹1.4 Lakh Crore
    ProductCategory.SNACKS: 60_000,
    ProductCategory.DAIRY: 2_10_000,          # ₹2.1 Lakh Crore
    ProductCategory.PERSONAL_CARE: 90_000,
    ProductCategory.HOME_CARE: 45_000,
    ProductCategory.STAPLES: 5_00_000,        # ₹5 Lakh Crore (largest category)
    ProductCategory.CONFECTIONERY: 30_000,
    ProductCategory.FROZEN: 15_000,
    ProductCategory.BAKERY: 40_000,
    ProductCategory.OTHER: 25_000,
}
