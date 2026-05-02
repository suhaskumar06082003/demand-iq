"""DemandIQ Gap Detection Rules — threshold-based gap classification."""
from dataclasses import dataclass
from typing import Optional
from app.utils.enums import GapType, AlertSeverity


@dataclass
class GapResult:
    has_gap: bool
    gap_type: GapType
    severity: AlertSeverity
    gap_pct: float
    title: str
    description: str
    expected: float
    actual: float
    opportunity_value: float  # ₹/month


_DEMAND_THRESHOLDS = {
    AlertSeverity.CRITICAL: 50.0,
    AlertSeverity.HIGH:     30.0,
    AlertSeverity.MEDIUM:   15.0,
    AlertSeverity.LOW:       5.0,
}

_COVERAGE_MIN_PER_10K = {
    "pincode":  10,
    "taluk":     5,
    "district":  3,
    "state":     1,
    "country":   1,
}


def detect_demand_gap(
    region_name: str,
    product_name: str,
    estimated_demand: float,
    actual_sales: float,
    avg_price: float = 20.0,
) -> Optional[GapResult]:
    if estimated_demand <= 0:
        return None
    gap = estimated_demand - actual_sales
    gap_pct = (gap / estimated_demand) * 100.0
    if gap_pct < _DEMAND_THRESHOLDS[AlertSeverity.LOW]:
        return None

    severity = AlertSeverity.LOW
    for sev in (AlertSeverity.CRITICAL, AlertSeverity.HIGH, AlertSeverity.MEDIUM):
        if gap_pct >= _DEMAND_THRESHOLDS[sev]:
            severity = sev
            break

    opp = gap * avg_price * 30.0
    return GapResult(
        has_gap=True,
        gap_type=GapType.DEMAND_GAP,
        severity=severity,
        gap_pct=round(gap_pct, 2),
        title=f"{product_name}: {severity.value.title()} demand gap in {region_name}",
        description=(
            f"Estimated demand {estimated_demand:.0f} units/day vs actual {actual_sales:.0f} "
            f"units/day in {region_name}. Gap = {gap_pct:.1f}% → "
            f"₹{opp/100_000:.1f}L/month opportunity."
        ),
        expected=round(estimated_demand, 2),
        actual=round(actual_sales, 2),
        opportunity_value=round(opp, 2),
    )


def detect_coverage_gap(
    region_name: str,
    region_level: str,
    population: int,
    actual_outlets: int,
    avg_monthly_outlet_revenue: float = 50_000.0,
) -> Optional[GapResult]:
    min_per_10k = _COVERAGE_MIN_PER_10K.get(region_level, 3)
    pop_10k = population / 10_000.0
    expected_outlets = max(1, int(pop_10k * min_per_10k))
    if actual_outlets >= expected_outlets:
        return None

    gap_outlets = expected_outlets - actual_outlets
    coverage_ratio = actual_outlets / expected_outlets
    gap_pct = (1.0 - coverage_ratio) * 100.0

    if coverage_ratio < 0.40:
        severity = AlertSeverity.CRITICAL
    elif coverage_ratio < 0.60:
        severity = AlertSeverity.HIGH
    elif coverage_ratio < 0.75:
        severity = AlertSeverity.MEDIUM
    else:
        severity = AlertSeverity.LOW

    opp = gap_outlets * avg_monthly_outlet_revenue
    return GapResult(
        has_gap=True,
        gap_type=GapType.COVERAGE_GAP,
        severity=severity,
        gap_pct=round(gap_pct, 2),
        title=f"Coverage gap in {region_name}: {actual_outlets}/{expected_outlets} outlets",
        description=(
            f"{region_name} has {actual_outlets} active outlets vs recommended {expected_outlets} "
            f"for pop {population:,}. Coverage = {coverage_ratio*100:.0f}%. "
            f"Adding {gap_outlets} outlets unlocks ~₹{opp/100_000:.1f}L/month."
        ),
        expected=float(expected_outlets),
        actual=float(actual_outlets),
        opportunity_value=round(opp, 2),
    )


def detect_supply_gap(
    region_name: str,
    product_name: str,
    days_of_supply: float,
    stockout_risk: float,
    avg_daily_sales: float,
    avg_price: float = 20.0,
) -> Optional[GapResult]:
    TARGET_DAYS = 21.0
    if days_of_supply >= TARGET_DAYS and stockout_risk < 0.3:
        return None

    if stockout_risk >= 0.8 or days_of_supply < 3:
        severity = AlertSeverity.CRITICAL
    elif stockout_risk >= 0.6 or days_of_supply < 7:
        severity = AlertSeverity.HIGH
    elif stockout_risk >= 0.4 or days_of_supply < 10:
        severity = AlertSeverity.MEDIUM
    else:
        severity = AlertSeverity.LOW

    gap_days = max(TARGET_DAYS - days_of_supply, 0.0)
    gap_pct = (gap_days / TARGET_DAYS) * 100.0
    opp = gap_days * avg_daily_sales * avg_price

    return GapResult(
        has_gap=True,
        gap_type=GapType.SUPPLY_GAP,
        severity=severity,
        gap_pct=round(gap_pct, 2),
        title=f"{product_name}: Supply gap in {region_name} — {days_of_supply:.0f} days left",
        description=(
            f"Stock for {product_name} in {region_name} lasts {days_of_supply:.0f} days. "
            f"Stockout risk {stockout_risk*100:.0f}%. Replenish immediately."
        ),
        expected=round(TARGET_DAYS * avg_daily_sales, 2),
        actual=round(days_of_supply * avg_daily_sales, 2),
        opportunity_value=round(opp, 2),
    )


def detect_market_share_gap(
    region_name: str,
    our_brand: str,
    our_share: float,
    competitor_brand: str,
    competitor_share: float,
    category: str,
    monthly_market_units: float,
    avg_price: float = 20.0,
) -> Optional[GapResult]:
    share_gap = competitor_share - our_share
    if share_gap < 5.0:
        return None

    if share_gap >= 30:
        severity = AlertSeverity.CRITICAL
    elif share_gap >= 20:
        severity = AlertSeverity.HIGH
    elif share_gap >= 10:
        severity = AlertSeverity.MEDIUM
    else:
        severity = AlertSeverity.LOW

    opp = (share_gap / 100.0) * monthly_market_units * avg_price
    return GapResult(
        has_gap=True,
        gap_type=GapType.MARKET_SHARE_GAP,
        severity=severity,
        gap_pct=round(share_gap, 2),
        title=f"{our_brand} vs {competitor_brand}: {share_gap:.1f}% market share gap in {region_name}",
        description=(
            f"{our_brand} holds {our_share:.1f}% in {category} in {region_name}. "
            f"{competitor_brand} leads at {competitor_share:.1f}%. "
            f"Closing this gap adds ₹{opp/100_000:.1f}L/month."
        ),
        expected=round(competitor_share, 2),
        actual=round(our_share, 2),
        opportunity_value=round(opp, 2),
    )
