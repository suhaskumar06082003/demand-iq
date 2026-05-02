"""DemandIQ Competitor Intelligence Service."""
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.models.competitor import Competitor
from app.db.models.product import Product
from app.repositories.competitor_repository import CompetitorRepository
from app.schemas.competitor import (
    CompetitorResponse, CompetitorAnalysisResponse, WhyCompetitorWinning
)
from app.utils.enums import ProductCategory
from app.core.constants import CATEGORY_MARKET_SIZE_CR


def get_competitor_analysis(
    db: Session,
    category: ProductCategory,
    region_id: Optional[str] = None,
    our_market_share: float = 20.0,
) -> CompetitorAnalysisResponse:
    repo = CompetitorRepository(db)

    if region_id:
        competitors = repo.get_by_region_and_category(region_id, category)
    else:
        competitors = repo.get_by_category(category)

    market_analysis = repo.get_market_analysis(category, region_id)
    qc_leaders = repo.get_quick_commerce_leaders(category)

    why_winning: List[WhyCompetitorWinning] = []
    for comp in competitors[:3]:
        reasons = []
        if comp.quick_commerce_available:
            reasons.append(WhyCompetitorWinning(
                reason="Quick commerce presence",
                impact="high",
                evidence=f"{comp.brand} available on Blinkit/Swiggy Instamart with {comp.stock_availability_pct:.0f}% availability",
            ))
        if comp.ecommerce_rating and float(comp.ecommerce_rating) >= 4.2:
            reasons.append(WhyCompetitorWinning(
                reason="Superior online ratings",
                impact="medium",
                evidence=f"{comp.brand} rated {comp.ecommerce_rating:.1f}/5 with {comp.ecommerce_reviews_count:,} reviews",
            ))
        if float(comp.distribution_score or 0) >= 0.8:
            reasons.append(WhyCompetitorWinning(
                reason="Wider distribution network",
                impact="high",
                evidence=f"{comp.brand} distribution score {float(comp.distribution_score)*100:.0f}% vs industry benchmark",
            ))
        why_winning.extend(reasons[:2])

    qc_gap = not any(c.quick_commerce_available for c in competitors if float(c.market_share_pct or 0) > 20)
    ecomm_gap = any(
        float(c.ecommerce_rating or 0) > 4.2 and float(c.market_share_pct or 0) > 15
        for c in competitors
    )

    actions = []
    if qc_gap:
        actions.append("List on Blinkit and Swiggy Instamart immediately — competitor has 60-day head start")
    if ecomm_gap:
        actions.append("Launch review generation campaign on Amazon/Flipkart to close rating gap")
    if float(market_analysis["total_market_share_accounted"]) > 60:
        actions.append("Focused distribution push in under-served pincodes to steal share from fragmented tail")
    actions.append("Improve shelf-space at Modern Trade — negotiate end-cap display")

    market_size_cr = CATEGORY_MARKET_SIZE_CR.get(category.value, 1000.0)
    total_market_value = market_size_cr * 10_000_000.0 * (our_market_share / 100.0)

    leader_share = float(competitors[0].market_share_pct) if competitors else 0.0
    rank = "leader" if our_market_share >= leader_share else f"#{_compute_rank(our_market_share, competitors)}"
    position_str = f"{rank} in {category.value} with {our_market_share:.0f}% share"

    return CompetitorAnalysisResponse(
        region_id=region_id,
        category=category,
        our_market_share=our_market_share,
        competitors=[_comp_to_response(c) for c in competitors],
        market_position=position_str,
        why_competitors_winning=why_winning[:5],
        quick_commerce_gap=qc_gap,
        ecommerce_gap=ecomm_gap,
        recommended_actions=actions[:4],
        total_market_value_cr=round(market_size_cr * (our_market_share / 100.0), 2),
    )


def _compute_rank(our_share: float, competitors: list) -> int:
    above = sum(1 for c in competitors if float(c.market_share_pct or 0) > our_share)
    return above + 1


def _comp_to_response(c: Competitor) -> CompetitorResponse:
    return CompetitorResponse(
        id=c.id,
        name=c.name,
        brand=c.brand,
        category=c.category,
        region_id=c.region_id,
        market_share_pct=float(c.market_share_pct or 0),
        avg_price=float(c.avg_price) if c.avg_price else None,
        distribution_score=float(c.distribution_score or 0),
        ecommerce_rating=float(c.ecommerce_rating) if c.ecommerce_rating else None,
        ecommerce_reviews_count=c.ecommerce_reviews_count or 0,
        quick_commerce_available=bool(c.quick_commerce_available),
        stock_availability_pct=float(c.stock_availability_pct or 0),
        data_source=c.data_source,
        scraped_at=c.scraped_at,
    )
