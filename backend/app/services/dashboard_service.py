"""DemandIQ Dashboard Service."""
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.geo_region import GeoRegion
from app.db.models.outlet import Outlet
from app.db.models.gap_alert import GapAlert
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.ai_insight import AIInsight
from app.db.models.sales_transaction import SalesTransaction
from app.schemas.dashboard import (
    DashboardSummaryResponse, KPISummary, DemandVsActualPoint,
    OpportunityRegion, CoverageSummary,
)
from app.utils.enums import AlertSeverity, ChannelType
from app.utils.money import float_to_crore_label


def get_dashboard_summary(db: Session) -> DashboardSummaryResponse:
    # KPIs
    total_regions = db.query(GeoRegion).count()
    active_outlets = db.query(Outlet).filter(Outlet.is_active == True).count()
    open_gaps = db.query(GapAlert).filter(GapAlert.is_resolved == False).count()
    critical_gaps = db.query(GapAlert).filter(
        GapAlert.is_resolved == False,
        GapAlert.severity == AlertSeverity.CRITICAL,
    ).count()

    # Total opportunity value
    opp_result = db.query(func.sum(GapAlert.opportunity_value)).filter(
        GapAlert.is_resolved == False
    ).scalar() or 0.0
    opp_cr = float(opp_result) / 10_000_000.0  # convert ₹ to Crore

    # Coverage score avg
    avg_cov = db.query(func.avg(DemandSnapshot.coverage_score)).scalar() or 0.5

    # Top state by opportunity
    top_state_row = (
        db.query(GeoRegion.state_name, func.sum(GapAlert.opportunity_value).label("opp"))
        .join(GapAlert, GapAlert.region_id == GeoRegion.id)
        .filter(GapAlert.is_resolved == False)
        .group_by(GeoRegion.state_name)
        .order_by(func.sum(GapAlert.opportunity_value).desc())
        .first()
    )
    top_state = top_state_row.state_name if top_state_row else "Karnataka"

    kpis = KPISummary(
        total_regions_tracked=total_regions,
        active_outlets=active_outlets,
        open_gaps=open_gaps,
        critical_gaps=critical_gaps,
        total_opportunity_value_cr=round(opp_cr, 2),
        avg_coverage_score=round(float(avg_cov), 3),
        top_state=top_state or "N/A",
    )

    # Demand vs Actual — last 7 days
    end = date.today()
    start = end - timedelta(days=6)
    snapshots = (
        db.query(
            DemandSnapshot.date,
            func.sum(DemandSnapshot.adjusted_demand).label("demand"),
            func.sum(DemandSnapshot.actual_sales).label("sales"),
        )
        .filter(DemandSnapshot.date >= start, DemandSnapshot.date <= end)
        .group_by(DemandSnapshot.date)
        .order_by(DemandSnapshot.date)
        .all()
    )
    demand_vs_actual = [
        DemandVsActualPoint(
            label=str(row.date),
            estimated_demand=round(float(row.demand or 0), 2),
            actual_sales=round(float(row.sales or 0), 2),
            gap=round(float(row.demand or 0) - float(row.sales or 0), 2),
        )
        for row in snapshots
    ] or _mock_demand_vs_actual()

    # Top opportunities
    top_opp_rows = (
        db.query(
            GeoRegion.id,
            GeoRegion.name,
            GeoRegion.state_name,
            func.sum(GapAlert.opportunity_value).label("opp"),
            func.avg(DemandSnapshot.gap_score).label("gap_pct"),
            func.avg(DemandSnapshot.coverage_score).label("cov"),
            func.count(GapAlert.id).label("gap_count"),
        )
        .join(GapAlert, GapAlert.region_id == GeoRegion.id)
        .outerjoin(DemandSnapshot, DemandSnapshot.region_id == GeoRegion.id)
        .filter(GapAlert.is_resolved == False)
        .group_by(GeoRegion.id, GeoRegion.name, GeoRegion.state_name)
        .order_by(func.sum(GapAlert.opportunity_value).desc())
        .limit(5)
        .all()
    )
    top_opportunities = [
        OpportunityRegion(
            region_id=r.id,
            region_name=r.name,
            state_name=r.state_name,
            opportunity_value=round(float(r.opp or 0), 2),
            gap_pct=round(float(r.gap_pct or 0) * 100, 1),
            coverage_score=round(float(r.cov or 0), 3),
            action_count=r.gap_count,
        )
        for r in top_opp_rows
    ] or _mock_opportunities()

    # Recent insights
    insights = (
        db.query(AIInsight)
        .order_by(AIInsight.created_at.desc())
        .limit(5)
        .all()
    )
    recent_insights = [
        {
            "id": i.id,
            "title": i.title,
            "summary": i.summary,
            "insight_type": i.insight_type.value,
            "confidence_score": float(i.confidence_score),
            "created_at": str(i.created_at),
        }
        for i in insights
    ]

    # Coverage summary
    total_out = db.query(Outlet).count()
    active_out = db.query(Outlet).filter(Outlet.is_active == True).count()
    channel_counts = (
        db.query(Outlet.outlet_type, func.count(Outlet.id))
        .filter(Outlet.is_active == True)
        .group_by(Outlet.outlet_type)
        .all()
    )
    by_channel = {row[0].value if hasattr(row[0], "value") else str(row[0]): row[1] for row in channel_counts}

    coverage_summary = CoverageSummary(
        total_outlets=total_out,
        active_outlets=active_out,
        coverage_pct=round(active_out / max(total_out, 1) * 100, 1),
        by_channel=by_channel,
    )

    return DashboardSummaryResponse(
        kpis=kpis,
        demand_vs_actual=demand_vs_actual,
        top_opportunities=top_opportunities,
        recent_insights=recent_insights,
        coverage_summary=coverage_summary,
    )


def _mock_demand_vs_actual():
    """Return sample data when DB has no snapshots."""
    from datetime import date, timedelta
    today = date.today()
    mock = []
    base = [4200, 3800, 5100, 4700, 6200, 5800, 4900]
    actual = [3600, 3200, 4200, 3900, 5500, 4800, 4100]
    for i, (d, a) in enumerate(zip(base, actual)):
        mock.append(DemandVsActualPoint(
            label=str(today - timedelta(days=6 - i)),
            estimated_demand=float(d),
            actual_sales=float(a),
            gap=float(d - a),
        ))
    return mock


def _mock_opportunities():
    return [
        OpportunityRegion(
            region_id="gr-ka-blr",
            region_name="Bengaluru Urban",
            state_name="Karnataka",
            opportunity_value=33_000_000.0,
            gap_pct=36.7,
            coverage_score=0.42,
            action_count=3,
        ),
    ]
