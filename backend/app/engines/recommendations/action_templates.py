"""Pre-built action task templates for common gap scenarios."""
from app.utils.enums import TaskPriority

TEMPLATES = {
    "coverage_critical": {
        "title": "URGENT: Expand outlet coverage in {region}",
        "description": (
            "Coverage gap detected. Actions:\n"
            "1. Identify {n_outlets} new outlet locations using population heatmap\n"
            "2. Contact local distributor for onboarding\n"
            "3. Provide retailer welcome kit + initial stock\n"
            "4. Set up monthly performance review\n"
            "Target: Raise coverage from {current_pct}% → {target_pct}% in 30 days."
        ),
        "priority": TaskPriority.CRITICAL,
    },
    "supply_critical": {
        "title": "URGENT: Replenish {product} in {region} — {days_left} days left",
        "description": (
            "Stockout risk HIGH. Raise emergency PO for {reorder_qty} units.\n"
            "Escalate if not resolved in 24 hours."
        ),
        "priority": TaskPriority.CRITICAL,
    },
    "demand_high": {
        "title": "Activate demand: {product} in {region} — {gap_pct}% gap",
        "description": (
            "Demand gap of {gap_pct}% detected. Root cause: {root_cause}\n"
            "1. Visit top 20 outlets, check shelf presence\n"
            "2. Identify distribution blind spots\n"
            "3. Run 2-week promotional scheme\n"
            "4. Report findings within 1 week."
        ),
        "priority": TaskPriority.HIGH,
    },
    "competitor_threat": {
        "title": "Counter {competitor} strategy in {region}",
        "description": (
            "{competitor} gaining share in {region}. Gap: {share_gap}%.\n"
            "Why winning: {reasons}\n"
            "Response: Match QC presence → improve shelf placement → run comparison sampling."
        ),
        "priority": TaskPriority.HIGH,
    },
    "quick_commerce": {
        "title": "List {product} on quick commerce in {region}",
        "description": (
            "QC availability gap — competitor listed, we are not.\n"
            "Action: Coordinate with Blinkit/Swiggy account manager. Go live within 7 days.\n"
            "Expected impact: +8–12% urban sales uplift."
        ),
        "priority": TaskPriority.MEDIUM,
    },
}


def render_template(key: str, **kwargs) -> dict:
    t = TEMPLATES.get(key)
    if not t:
        return {}
    return {
        "title": t["title"].format_map({k: kwargs.get(k, f"{{{k}}}") for k in kwargs}),
        "description": t["description"].format_map({k: kwargs.get(k, f"{{{k}}}") for k in kwargs}),
        "priority": t["priority"],
    }
