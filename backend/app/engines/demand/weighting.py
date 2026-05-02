"""Context-aware demand adjustment weights."""
from typing import Optional


def get_income_weight(income_class: str, category: str) -> float:
    weights = {
        "beverages":     {"low": 0.6, "lower_middle": 0.8, "middle": 1.0, "upper_middle": 1.3, "high": 1.8},
        "snacks":        {"low": 0.5, "lower_middle": 0.75,"middle": 1.0, "upper_middle": 1.4, "high": 1.9},
        "dairy":         {"low": 0.7, "lower_middle": 0.85,"middle": 1.0, "upper_middle": 1.2, "high": 1.5},
        "personal_care": {"low": 0.4, "lower_middle": 0.65,"middle": 1.0, "upper_middle": 1.5, "high": 2.5},
        "home_care":     {"low": 0.6, "lower_middle": 0.8, "middle": 1.0, "upper_middle": 1.2, "high": 1.4},
        "staples":       {"low": 1.1, "lower_middle": 1.05,"middle": 1.0, "upper_middle": 0.9, "high": 0.8},
        "confectionery": {"low": 0.4, "lower_middle": 0.7, "middle": 1.0, "upper_middle": 1.6, "high": 2.2},
        "frozen":        {"low": 0.2, "lower_middle": 0.5, "middle": 1.0, "upper_middle": 1.7, "high": 2.8},
        "bakery":        {"low": 0.6, "lower_middle": 0.8, "middle": 1.0, "upper_middle": 1.3, "high": 1.6},
    }
    return float(weights.get(category, {}).get(income_class, 1.0))


def get_channel_preference_weight(outlet_type: str, income_class: str, urban_pct: float) -> float:
    income_factors = {
        "high": 1.4, "upper_middle": 1.2, "middle": 0.9, "lower_middle": 0.6, "low": 0.3
    }
    if outlet_type in ("modern_trade", "quick_commerce"):
        return urban_pct * 0.5 + 0.5 * income_factors.get(income_class, 1.0)
    elif outlet_type == "ecommerce":
        return urban_pct * 1.3
    else:
        return 1.0 - urban_pct * 0.3


def adjust_for_tier(base: float, tier: Optional[int]) -> float:
    """Metro (tier 1) gets higher base; tier 3 gets lower."""
    multipliers = {1: 1.25, 2: 1.0, 3: 0.8}
    return base * multipliers.get(tier or 2, 1.0)
