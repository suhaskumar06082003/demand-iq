"""DemandIQ Recommendation Engine — generates prioritised action recommendations."""
from dataclasses import dataclass, field
from typing import List
from app.utils.enums import GapType, AlertSeverity, ProductCategory


@dataclass
class Recommendation:
    action_type: str      # 'distribution'|'pricing'|'promotion'|'inventory'|'visibility'|'digital'
    title: str
    description: str
    expected_impact_pct: float
    confidence: float     # 0–1
    effort: str           # 'low'|'medium'|'high'
    timeline: str
    priority: int = 1     # 1=highest


def generate_recommendations(
    gap_type: GapType,
    severity: AlertSeverity,
    category: ProductCategory,
    gap_pct: float,
    context: dict,
) -> List[Recommendation]:
    recs: List[Recommendation] = []

    if gap_type == GapType.COVERAGE_GAP or float(context.get("coverage_score", 1.0)) < 0.6:
        recs += _distribution_recs(gap_pct, context)
    if gap_type == GapType.MARKET_SHARE_GAP or float(context.get("competitor_share", 0)) > 25:
        recs += _competitive_recs(gap_pct, category, context)
    if gap_type == GapType.SUPPLY_GAP or float(context.get("days_of_supply", 30)) < 14:
        recs += _inventory_recs(context)
    if gap_type == GapType.DEMAND_GAP:
        recs += _demand_activation_recs(gap_pct, category, context)
    if context.get("qc_gap"):
        recs += _quick_commerce_recs(context)

    recs.sort(key=lambda r: r.priority)
    return recs[:5]


def _distribution_recs(gap_pct, ctx):
    n = max(10, int(gap_pct / 5))
    return [
        Recommendation(
            action_type="distribution",
            title=f"Expand outlet coverage — add {n} new outlets in high-demand pincodes",
            description=f"Sign up {n} kirana/pharmacy outlets. Prioritise residential clusters, near schools and transit hubs.",
            expected_impact_pct=min(gap_pct * 0.4, 25.0),
            confidence=0.85,
            effort="medium",
            timeline="30 days",
            priority=1,
        ),
    ]


def _competitive_recs(gap_pct, category, ctx):
    return [
        Recommendation(
            action_type="visibility",
            title="Improve shelf placement vs competitor at Modern Trade",
            description="Negotiate prime shelf space, end-cap displays, and POSM visibility at top Modern Trade accounts.",
            expected_impact_pct=min(gap_pct * 0.3, 12.0),
            confidence=0.72,
            effort="medium",
            timeline="2 weeks",
            priority=2,
        ),
        Recommendation(
            action_type="promotion",
            title="Launch targeted scheme for market-share recovery",
            description="Run 10% case discount for distributors in affected regions for 4 weeks. Measure sell-through weekly.",
            expected_impact_pct=min(gap_pct * 0.25, 10.0),
            confidence=0.68,
            effort="medium",
            timeline="2 weeks",
            priority=3,
        ),
    ]


def _inventory_recs(ctx):
    days = float(ctx.get("days_of_supply", 5))
    return [
        Recommendation(
            action_type="inventory",
            title=f"URGENT: Emergency replenishment — {days:.0f} days of stock remaining",
            description="Raise PO immediately. Identify nearest warehouse surplus. Set auto-reorder at 14-day threshold.",
            expected_impact_pct=0.0,
            confidence=0.95,
            effort="low",
            timeline="24 hours",
            priority=1,
        ),
    ]


def _demand_activation_recs(gap_pct, category, ctx):
    return [
        Recommendation(
            action_type="promotion",
            title="Hyperlocal demand activation in top 5 opportunity pincodes",
            description="Identify top 5 pincodes by estimated demand × low penetration. Run sampling + scheme. Track conversion weekly.",
            expected_impact_pct=min(gap_pct * 0.35, 15.0),
            confidence=0.70,
            effort="high",
            timeline="45 days",
            priority=3,
        ),
    ]


def _quick_commerce_recs(ctx):
    return [
        Recommendation(
            action_type="digital",
            title="List on Blinkit and Swiggy Instamart for quick commerce coverage",
            description="Quick commerce adoption growing 45% YoY in urban India. Competitor already listed — we're losing urban demand.",
            expected_impact_pct=8.5,
            confidence=0.80,
            effort="low",
            timeline="1 week",
            priority=2,
        ),
    ]
