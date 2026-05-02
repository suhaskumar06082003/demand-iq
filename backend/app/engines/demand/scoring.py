"""DemandIQ Opportunity Scoring — ranks regions/products by untapped potential."""
import math
from dataclasses import dataclass


@dataclass
class OpportunityScore:
    raw_score: float       # 0–100
    opportunity_value: float  # ₹/month
    gap_pct: float
    coverage_gap_pct: float
    demand_gap_units: float
    priority: str          # 'critical'|'high'|'medium'|'low'


def calculate_opportunity_score(
    estimated_demand: float,
    actual_sales: float,
    coverage_score: float,   # 0–1
    avg_price: float,
    population: int,
) -> OpportunityScore:
    demand_gap = max(0.0, estimated_demand - actual_sales)
    gap_pct = (demand_gap / max(estimated_demand, 1.0)) * 100.0
    coverage_gap = max(0.0, 1.0 - coverage_score)
    opportunity_value = demand_gap * avg_price * 30.0

    pop_score = min(math.log10(max(population, 100)) / 6.0, 1.0)  # 1M pop → 1.0
    value_score = min(opportunity_value / 10_000_000.0, 1.0)       # 1 Cr → 1.0

    raw = (
        (gap_pct / 100.0) * 40.0
        + coverage_gap * 30.0
        + pop_score * 20.0
        + value_score * 10.0
    )

    if raw >= 70:
        priority = "critical"
    elif raw >= 50:
        priority = "high"
    elif raw >= 30:
        priority = "medium"
    else:
        priority = "low"

    return OpportunityScore(
        raw_score=round(raw, 2),
        opportunity_value=round(opportunity_value, 2),
        gap_pct=round(gap_pct, 2),
        coverage_gap_pct=round(coverage_gap * 100.0, 2),
        demand_gap_units=round(demand_gap, 2),
        priority=priority,
    )
