"""Human-readable gap explanations and root-cause narratives."""
from typing import Optional
from app.utils.enums import GapType, AlertSeverity


def explain_gap(
    gap_type: GapType,
    severity: AlertSeverity,
    gap_pct: float,
    region_name: str,
    product_name: Optional[str],
    extra: dict,
) -> dict:
    """Return {why, what_to_do, expected_impact, urgency}."""
    dispatch = {
        GapType.DEMAND_GAP: _demand,
        GapType.COVERAGE_GAP: _coverage,
        GapType.SUPPLY_GAP: _supply,
        GapType.MARKET_SHARE_GAP: _market_share,
    }
    fn = dispatch.get(gap_type, _generic)
    return fn(severity, gap_pct, region_name, product_name, extra)


def _demand(sev, gap_pct, region, product, ctx):
    factors = []
    if float(ctx.get("coverage_score", 1.0)) < 0.6:
        factors.append(f"low outlet coverage ({float(ctx['coverage_score'])*100:.0f}%)")
    if float(ctx.get("competitor_share", 0)) > 30:
        factors.append(f"competitor pressure ({float(ctx['competitor_share']):.0f}% share)")
    if float(ctx.get("weather_factor", 1.0)) < 0.85:
        factors.append("adverse weather dampening sales")
    if not factors:
        factors.append("distribution and visibility gaps")
    actions = ["Expand GT outlet coverage by 25%", "List on quick commerce for last-mile"]
    if float(ctx.get("coverage_score", 1.0)) < 0.5:
        actions.insert(0, "Emergency distributor meeting to identify blind spots")
    return {
        "why": f"Demand gap in {region} for {product or 'category'}: {'; '.join(factors)}.",
        "what_to_do": " → ".join(actions),
        "expected_impact": f"Addressing gap could recover {gap_pct*0.6:.0f}% of lost volume in 60 days",
        "urgency": f"{'CRITICAL — act today' if sev == AlertSeverity.CRITICAL else 'Act within 1 week'}",
    }


def _coverage(sev, gap_pct, region, product, ctx):
    gap_outlets = ctx.get("gap_outlets", 10)
    return {
        "why": f"{region} outlet density below minimum. {ctx.get('actual_outlets', 'N/A')}/{ctx.get('expected_outlets', 'N/A')} outlets active.",
        "what_to_do": f"Onboard {gap_outlets} new kirana/pharmacy outlets. Focus on residential and transit clusters.",
        "expected_impact": f"Each outlet adds ~₹50K/month → {gap_outlets} outlets = ₹{int(gap_outlets)*50:.0f}K/month incremental",
        "urgency": "Coverage expansion takes 30–90 days. Start distributor outreach immediately.",
    }


def _supply(sev, gap_pct, region, product, ctx):
    days = ctx.get("days_of_supply", 0)
    return {
        "why": f"Stock for {product or 'SKU'} in {region} lasts only {days:.0f} days. Demand surge or replenishment delay.",
        "what_to_do": "Raise emergency PO to distributor. Reallocate stock from nearest warehouse. Alert sales team.",
        "expected_impact": f"Stockout costs {ctx.get('daily_revenue', '₹N/A')} per day in direct lost sales plus brand switching risk",
        "urgency": "IMMEDIATE — stockouts cause permanent customer loss",
    }


def _market_share(sev, gap_pct, region, product, ctx):
    competitor = ctx.get("competitor_brand", "competitor")
    reasons = []
    if ctx.get("qc_gap"):
        reasons.append(f"{competitor} has quick commerce presence; we don't")
    if ctx.get("rating_gap"):
        reasons.append(f"{competitor} rated higher online ({ctx.get('comp_rating', 4.2):.1f} vs ours {ctx.get('our_rating', 3.8):.1f})")
    if ctx.get("price_gap"):
        reasons.append(f"{competitor} priced more competitively")
    if not reasons:
        reasons.append(f"{competitor} has stronger distribution and shelf visibility")
    return {
        "why": "; ".join(reasons),
        "what_to_do": "Improve QC SLA → better shelf placement → targeted loyalty scheme for retailers",
        "expected_impact": f"Recovering {gap_pct*0.5:.1f}% share = ₹{ctx.get('opp_lakhs', 0):.0f}L/month",
        "urgency": "Share loss compounds monthly. Act within 2 weeks.",
    }


def _generic(sev, gap_pct, region, product, ctx):
    return {
        "why": f"Performance gap of {gap_pct:.1f}% in {region}.",
        "what_to_do": "Review sales data, distribution, and competitive activity.",
        "expected_impact": f"Addressing gap could improve performance by up to {gap_pct:.0f}%",
        "urgency": f"Priority: {sev.value}",
    }
