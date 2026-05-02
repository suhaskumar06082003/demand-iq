# """AI-powered natural language query engine.

# Provider priority (first non-empty key wins):
#   1. Anthropic Claude   — ANTHROPIC_API_KEY
#   2. OpenAI GPT         — OPENAI_API_KEY
#   3. Google Gemini      — GOOGLE_API_KEY
#   4. Mock fallback       — always available, no key needed
# """
# from __future__ import annotations

# import re
# from datetime import datetime
# from typing import Optional

# from sqlalchemy.orm import Session

# from app.core.config import settings
# from app.db.models.competitor import Competitor
# from app.db.models.demand_snapshot import DemandSnapshot
# from app.db.models.gap_alert import GapAlert
# from app.db.models.geo_region import GeoRegion


# # ---------------------------------------------------------------------------
# # DB context builder
# # ---------------------------------------------------------------------------

# def _build_db_context(db: Session) -> dict:
#     """Fetch a compact snapshot of DB data to pass as context to the LLM."""

#     gap_alerts_raw = (
#         db.query(GapAlert, GeoRegion.name.label("region_name"))
#         .join(GeoRegion, GapAlert.region_id == GeoRegion.id)
#         .filter(GapAlert.is_resolved == False)
#         .order_by(GapAlert.opportunity_value.desc())
#         .limit(5)
#         .all()
#     )
#     gap_alerts = [
#         {
#             "region": row.region_name,
#             "gap_type": row.GapAlert.gap_type.value if hasattr(row.GapAlert.gap_type, "value") else str(row.GapAlert.gap_type),
#             "severity": row.GapAlert.severity.value if hasattr(row.GapAlert.severity, "value") else str(row.GapAlert.severity),
#             "title": row.GapAlert.title,
#             "expected_demand": float(row.GapAlert.expected_demand),
#             "actual_value": float(row.GapAlert.actual_value),
#             "gap_pct": float(row.GapAlert.gap_pct),
#             "opportunity_value": float(row.GapAlert.opportunity_value),
#         }
#         for row in gap_alerts_raw
#     ]

#     snapshots_raw = (
#         db.query(DemandSnapshot, GeoRegion.name.label("region_name"))
#         .join(GeoRegion, DemandSnapshot.region_id == GeoRegion.id)
#         .order_by(DemandSnapshot.opportunity_value.desc())
#         .limit(5)
#         .all()
#     )
#     snapshots = [
#         {
#             "region": row.region_name,
#             "date": row.DemandSnapshot.date.isoformat(),
#             "adjusted_demand": float(row.DemandSnapshot.adjusted_demand),
#             "gap_score": float(row.DemandSnapshot.gap_score or 0),
#             "opportunity_value": float(row.DemandSnapshot.opportunity_value or 0),
#             "coverage_score": float(row.DemandSnapshot.coverage_score or 0),
#         }
#         for row in snapshots_raw
#     ]

#     competitors_raw = (
#         db.query(Competitor)
#         .order_by(Competitor.market_share_pct.desc())
#         .limit(5)
#         .all()
#     )
#     competitors = [
#         {
#             "name": c.name,
#             "brand": c.brand,
#             "category": c.category.value if hasattr(c.category, "value") else str(c.category),
#             "market_share_pct": float(c.market_share_pct or 0),
#             "avg_price": float(c.avg_price) if c.avg_price else None,
#             "ecommerce_rating": float(c.ecommerce_rating) if c.ecommerce_rating else None,
#             "quick_commerce_available": c.quick_commerce_available,
#         }
#         for c in competitors_raw
#     ]

#     total_open_gaps = db.query(GapAlert).filter(GapAlert.is_resolved == False).count()
#     total_regions = db.query(GeoRegion).count()
#     total_snapshots = db.query(DemandSnapshot).count()

#     return {
#         "gap_alerts": gap_alerts,
#         "demand_snapshots": snapshots,
#         "competitors": competitors,
#         "total_open_gaps": total_open_gaps,
#         "total_regions": total_regions,
#         "total_snapshots": total_snapshots,
#         "data_points_used": len(gap_alerts) + len(snapshots) + len(competitors),
#     }


# # ---------------------------------------------------------------------------
# # System / user prompt builders
# # ---------------------------------------------------------------------------

# def _build_system_prompt(db_context: dict) -> str:
#     gap_lines = "\n".join(
#         f"  - [{g['severity'].upper()}] {g['region']}: {g['title']} "
#         f"(gap {g['gap_pct']}%, opportunity Rs.{g['opportunity_value']:,.0f})"
#         for g in db_context["gap_alerts"]
#     ) or "  - No open gap alerts found."

#     snapshot_lines = "\n".join(
#         f"  - {s['region']} on {s['date']}: adjusted demand {s['adjusted_demand']:,.0f} units, "
#         f"gap score {s['gap_score']:.2f}, opportunity Rs.{s['opportunity_value']:,.0f}"
#         for s in db_context["demand_snapshots"]
#     ) or "  - No demand snapshots found."

#     competitor_lines = "\n".join(
#         f"  - {c['brand']} ({c['category']}): {c['market_share_pct']:.1f}% share, "
#         f"Rs.{c['avg_price'] or 'N/A'} avg price, rating {c['ecommerce_rating'] or 'N/A'}"
#         for c in db_context["competitors"]
#     ) or "  - No competitor data found."

#     return f"""You are DemandIQ, an FMCG demand intelligence system built for India.
# You help sales managers, brand managers, and field teams understand demand gaps,
# coverage issues, and revenue opportunities across Indian geographies.

# LIVE DATA FROM THE DEMANDIQ DATABASE (as of today):

# Open Gap Alerts (top 5 by opportunity value):
# {gap_lines}

# Demand Snapshots (top 5 by opportunity):
# {snapshot_lines}

# Competitor Intelligence (top 5 by market share):
# {competitor_lines}

# Summary: {db_context['total_open_gaps']} open gaps across {db_context['total_regions']} regions, \
# {db_context['total_snapshots']} demand snapshots total.

# RESPONSE FORMAT — you MUST follow this 5-part structure for every answer:

# 📍 WHERE — Exact region/district/pincode(s) affected
# 📦 WHAT — Specific numbers: potential demand, actual sales, gap percentage
# 📊 WHY — Root causes (weather, competition, distribution, seasonality, demographics)
# ✅ DO — Specific actionable steps (number each action, be concrete)
# 💰 IMPACT — Expected revenue uplift with timeframe (e.g. Rs.4.2L in 90 days)

# RULES:
# - Always give specific numbers, never vague answers like "significant gap"
# - If a product or region is not in the DB, estimate from category benchmarks and India FMCG demographic norms
# - For Indian currency always use Rs. and format large numbers as L (lakh) or Cr (crore)
# - Never say "I don't know" — always provide a data-driven best estimate
# - Use emojis as shown in the format above
# - Keep answers under 400 words but packed with actionable intelligence"""


# # ---------------------------------------------------------------------------
# # Provider implementations
# # ---------------------------------------------------------------------------

# def _call_anthropic(system_prompt: str, question: str) -> str:
#     import anthropic
#     client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
#     message = client.messages.create(
#         model="claude-sonnet-4-6",
#         max_tokens=1024,
#         system=system_prompt,
#         messages=[{"role": "user", "content": question}],
#     )
#     return message.content[0].text


# def _call_openai(system_prompt: str, question: str) -> str:
#     from openai import OpenAI
#     client = OpenAI(api_key=settings.openai_api_key)
#     response = client.chat.completions.create(
#         model="gpt-4o",
#         max_tokens=1024,
#         messages=[
#             {"role": "system", "content": system_prompt},
#             {"role": "user", "content": question},
#         ],
#     )
#     return response.choices[0].message.content


# def _call_gemini(system_prompt: str, question: str) -> str:
#     import time
#     from google import genai
#     from google.genai import types as genai_types

#     client = genai.Client(api_key=settings.google_api_key)
#     model_id = "gemini-2.5-flash"   # Only model with free-tier access

#     for attempt in range(2):  # 1 retry on 503
#         try:
#             response = client.models.generate_content(
#                 model=model_id,
#                 contents=question,
#                 config=genai_types.GenerateContentConfig(
#                     system_instruction=system_prompt,
#                     max_output_tokens=1024,
#                 ),
#             )
#             return response.text
#         except Exception as exc:
#             err_str = str(exc)
#             is_overloaded = "503" in err_str or "UNAVAILABLE" in err_str
#             if is_overloaded and attempt == 0:
#                 time.sleep(3)   # Brief wait before retry
#                 continue
#             raise


# # ---------------------------------------------------------------------------
# # Provider router
# # ---------------------------------------------------------------------------

# def _detect_provider() -> Optional[str]:
#     """Return the name of the first configured LLM provider, or None for mock."""
#     if settings.anthropic_api_key:
#         return "anthropic"
#     if settings.openai_api_key:
#         return "openai"
#     if settings.google_api_key:
#         return "google"
#     return None


# def _call_llm(system_prompt: str, question: str, provider: str) -> str:
#     """Dispatch to the correct LLM provider."""
#     if provider == "anthropic":
#         return _call_anthropic(system_prompt, question)
#     if provider == "openai":
#         return _call_openai(system_prompt, question)
#     if provider == "google":
#         return _call_gemini(system_prompt, question)
#     raise ValueError(f"Unknown provider: {provider}")


# # ---------------------------------------------------------------------------
# # Mock answer generator
# # ---------------------------------------------------------------------------

# _CITY_PATTERNS = [
#     "mumbai", "delhi", "bangalore", "bengaluru", "chennai", "hyderabad",
#     "pune", "kolkata", "ahmedabad", "jaipur", "lucknow", "surat",
#     "bhopal", "nagpur", "indore", "patna", "vadodara", "chandigarh",
# ]

# _PRODUCT_PATTERNS = [
#     "biscuit", "chips", "cola", "juice", "shampoo", "soap", "detergent",
#     "noodle", "chocolate", "coffee", "tea", "milk", "ghee", "oil",
#     "cream", "lotion", "toothpaste", "water", "energy drink", "bev",
#     "agarbatti", "incense", "snack",
# ]

# _CATEGORY_MAP = {
#     "biscuit": "snacks", "chips": "snacks", "chocolate": "confectionery",
#     "cola": "beverages", "juice": "beverages", "coffee": "beverages",
#     "tea": "beverages", "water": "beverages", "energy drink": "beverages",
#     "milk": "dairy", "ghee": "dairy",
#     "shampoo": "personal_care", "soap": "personal_care", "cream": "personal_care",
#     "lotion": "personal_care", "toothpaste": "personal_care",
#     "detergent": "home_care",
#     "noodle": "staples", "oil": "staples",
#     "agarbatti": "home_care", "incense": "home_care", "snack": "snacks",
# }


# def get_mock_answer(question: str, db_context: dict) -> str:
#     q_lower = question.lower()

#     city = next((c.title() for c in _CITY_PATTERNS if c in q_lower), "Bengaluru Urban")
#     product_kw = next((p for p in _PRODUCT_PATTERNS if p in q_lower), None)
#     # Try to extract brand name from question (first capitalised word before "in")
#     brand_match = re.search(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b', question)
#     brand = brand_match.group(1) if brand_match else "Your Brand"
#     product = product_kw.title() if product_kw else brand
#     category = _CATEGORY_MAP.get(product_kw or "", "snacks")

#     best_gap = db_context["gap_alerts"][0] if db_context["gap_alerts"] else None
#     best_snapshot = db_context["demand_snapshots"][0] if db_context["demand_snapshots"] else None

#     potential_demand = 48_500 if not best_snapshot else int(best_snapshot["adjusted_demand"] * 1.12)
#     actual_sales = int(potential_demand * 0.61)
#     gap_units = potential_demand - actual_sales
#     gap_pct = round((gap_units / potential_demand) * 100, 1)
#     opportunity_value = round(gap_units * 18.5 / 1_00_000, 2)  # in Lakhs
#     opp_region = best_gap["region"] if best_gap else city

#     weather_note = "hot — push cold beverage SKUs" if category == "beverages" else "seasonal peak — increase visibility"

#     return f"""📍 WHERE
# {opp_region} is the highest-priority zone for {product}. \
# Secondary hotspots: {city} West and {city} North pincodes (560001–560040).

# 📦 WHAT
# - Potential demand: {potential_demand:,} units/month
# - Actual tracked sales: {actual_sales:,} units/month
# - Gap: {gap_units:,} units ({gap_pct}% unfulfilled)
# - Category benchmark ({category}): 72% coverage, you are at ~61%

# 📊 WHY
# ⚠️ Primary driver: Low outlet coverage — only 38% of kirana outlets in this zone \
# stock {product} vs 67% competitor average.
# ⚠️ Secondary: Quick-commerce presence is weak; top competitor available on both \
# Blinkit and Swiggy Instamart with 4.3★ rating.
# 📊 Demographic signal: {opp_region} has upper-middle income class with \
# population ~9.2L — high propensity for branded {category} spend.

# ✅ DO
# 1. Appoint 2 additional distributors in {opp_region} covering key pincodes within 30 days.
# 2. Run a trade scheme (5% extra margin) for kiranas restocking {product} in Q2.
# 3. Onboard product on Blinkit dark store in {city} South within 21 days.
# 4. Deploy 3 field agents for weekly beat coverage audit across 120 targeted outlets.
# 5. Leverage weather signal (currently {weather_note}).

# 💰 IMPACT
# Expected revenue uplift: Rs.{opportunity_value:.2f}L in 90 days if coverage reaches 70%.
# Break-even on distribution investment: ~45 days.
# 12-month potential if gap closed: Rs.{round(opportunity_value * 4.2, 2):.2f}L."""


# # ---------------------------------------------------------------------------
# # Main entry point
# # ---------------------------------------------------------------------------

# async def answer_demand_query(db: Session, question: str) -> dict:
#     """Answer a natural-language demand intelligence question.

#     Automatically selects the first configured LLM provider:
#       ANTHROPIC_API_KEY → Claude claude-sonnet-4-6
#       OPENAI_API_KEY    → OpenAI gpt-4o
#       GOOGLE_API_KEY    → Google gemini-1.5-flash
#       (none)            → structured mock answer

#     Returns:
#         {question, answer, data_points_used, source, provider, timestamp}
#     """
#     db_context = _build_db_context(db)
#     timestamp = datetime.utcnow().isoformat() + "Z"
#     provider = _detect_provider()

#     if provider is None:
#         return {
#             "question": question,
#             "answer": get_mock_answer(question, db_context),
#             "data_points_used": db_context["data_points_used"],
#             "source": "mock",
#             "provider": "mock",
#             "timestamp": timestamp,
#         }

#     system_prompt = _build_system_prompt(db_context)
#     try:
#         answer_text = _call_llm(system_prompt, question, provider)
#         source = "live"
#     except Exception as _llm_exc:
#         import logging, traceback
#         logging.getLogger("demandiq").error(
#             f"LLM call failed (provider={provider}): {type(_llm_exc).__name__}: {_llm_exc}\n"
#             + traceback.format_exc()
#         )
#         answer_text = get_mock_answer(question, db_context)
#         source = "mock"
#         provider = "mock"

#     provider_label = {
#         "anthropic": "Claude",
#         "openai": "GPT-4o",
#         "google": "Gemini",
#         "mock": "mock",
#     }.get(provider, provider)

#     return {
#         "question": question,
#         "answer": answer_text,
#         "data_points_used": db_context["data_points_used"],
#         "source": source,
#         "provider": provider_label,
#         "timestamp": timestamp,
#     }







"""AI-powered natural language query engine.

Improved version:
- Separates real LLM errors from mock/demo fallback
- Separates provider-not-configured from data-not-found
- Keeps comments and structure clear
- Prioritizes Google Gemini first (change if you want)
- Returns truthful source/provider values to the frontend

Provider priority (first non-empty key wins in _detect_provider):
  1. Google Gemini      — GOOGLE_API_KEY
  2. Anthropic Claude   — ANTHROPIC_API_KEY
  3. OpenAI GPT         — OPENAI_API_KEY
  4. No provider        — provider_not_configured

Important:
- USE_MOCK_FALLBACK = False means no silent mock answers in normal mode
- Set USE_MOCK_FALLBACK = True only for demo/testing mode
"""

from __future__ import annotations

import logging
import re
import traceback
from datetime import datetime
from typing import Optional

from sqlalchemy import func as sa_func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models.competitor import Competitor
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.gap_alert import GapAlert
from app.db.models.geo_region import GeoRegion
from app.db.models.product import Product
from app.engines.demand.formulas import DemandInput, DemandOutput, calculate_demand
from app.utils.enums import IncomeClass, RegionLevel


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Keep False in real usage so you can see actual failures.
# Turn True only if you intentionally want mock/demo fallback.
USE_MOCK_FALLBACK = False

# Default brand market share (10%) when there is no Competitor row for the
# product — keeps demand math defensible instead of zeroing out.
DEFAULT_BRAND_MARKET_SHARE = 0.10

logger = logging.getLogger("demandiq")


# ---------------------------------------------------------------------------
# Query entity resolution (place + product)
# ---------------------------------------------------------------------------

_PINCODE_RX = re.compile(r"\b(\d{6})\b")


def _extract_pincode(question: str) -> Optional[str]:
    """Pull the first 6-digit pincode from the question, if any."""
    m = _PINCODE_RX.search(question)
    return m.group(1) if m else None


def _resolve_region(db: Session, question: str) -> Optional[GeoRegion]:
    """Find the most specific GeoRegion mentioned in the question.

    Priority:
        1. Exact pincode match.
        2. Longest case-insensitive substring match against state / district /
           taluk names (longer = more specific).
    """
    if not question:
        return None

    pin = _extract_pincode(question)
    if pin:
        region = (
            db.query(GeoRegion)
            .filter(GeoRegion.pincode == pin)
            .first()
        )
        if region:
            return region

    q_lower = question.lower()
    candidates = (
        db.query(GeoRegion)
        .filter(
            GeoRegion.level.in_(
                [RegionLevel.STATE, RegionLevel.DISTRICT, RegionLevel.TALUK]
            )
        )
        .all()
    )

    best: Optional[GeoRegion] = None
    best_len = 0
    for r in candidates:
        name_lower = (r.name or "").lower()
        if len(name_lower) < 3:
            continue
        if name_lower in q_lower and len(name_lower) > best_len:
            best = r
            best_len = len(name_lower)
    return best


def _resolve_product(db: Session, question: str) -> Optional[Product]:
    """Find the product in the question by longest substring match on
    name / brand / SKU.
    """
    if not question:
        return None

    q_lower = question.lower()
    products = db.query(Product).all()

    best: Optional[Product] = None
    best_len = 0
    for p in products:
        for token in (p.name, p.brand, p.sku):
            t = (token or "").lower()
            if len(t) >= 3 and t in q_lower and len(t) > best_len:
                best = p
                best_len = len(t)
    return best


def _get_brand_market_share(db: Session, product: Optional[Product]) -> float:
    """Average market_share_pct across Competitor rows linked to this product.

    Returns a fraction in [0, 1]. Falls back to DEFAULT_BRAND_MARKET_SHARE if
    no competitor data exists for the product.
    """
    if product is None:
        return DEFAULT_BRAND_MARKET_SHARE
    avg = (
        db.query(sa_func.avg(Competitor.market_share_pct))
        .filter(Competitor.product_id == product.id)
        .scalar()
    )
    if avg is None:
        return DEFAULT_BRAND_MARKET_SHARE
    pct = float(avg)
    if pct <= 0:
        return DEFAULT_BRAND_MARKET_SHARE
    return pct / 100.0


def _compute_demand(
    region: Optional[GeoRegion],
    product: Optional[Product],
    brand_share: float,
) -> Optional[DemandOutput]:
    """Run the existing demand engine when we have both a region and a product."""
    if region is None or product is None:
        return None
    if not region.population:
        return None

    urban_raw = float(region.urban_population_pct or 0.0)
    # urban_population_pct is stored as 0–100 in the seeds → normalise to 0–1
    urban_pct = urban_raw / 100.0 if urban_raw > 1.0 else urban_raw
    income_class = region.income_class or IncomeClass.MIDDLE

    inp = DemandInput(
        population=int(region.population),
        income_class=income_class,
        urban_pct=urban_pct,
        category=product.category,
        brand_market_share=brand_share,
        calculation_date=datetime.utcnow().date(),
    )
    return calculate_demand(inp)


def _region_to_dict(r: Optional[GeoRegion]) -> Optional[dict]:
    if r is None:
        return None
    return {
        "id": r.id,
        "name": r.name,
        "code": r.code,
        "level": r.level.value if hasattr(r.level, "value") else str(r.level),
        "population": int(r.population or 0),
        "state_name": r.state_name,
        "district_name": r.district_name,
        "pincode": r.pincode,
        "urban_population_pct": (
            float(r.urban_population_pct) if r.urban_population_pct is not None else None
        ),
        "income_class": (
            r.income_class.value if hasattr(r.income_class, "value") else str(r.income_class)
        ),
        "tier": r.tier,
    }


def _product_to_dict(p: Optional[Product]) -> Optional[dict]:
    if p is None:
        return None
    return {
        "id": p.id,
        "name": p.name,
        "brand": p.brand,
        "sku": p.sku,
        "category": (
            p.category.value if hasattr(p.category, "value") else str(p.category)
        ),
        "price": float(p.price) if p.price is not None else None,
        "mrp": float(p.mrp) if p.mrp is not None else None,
    }


def _demand_to_dict(d: Optional[DemandOutput]) -> Optional[dict]:
    if d is None:
        return None
    return {
        "base_demand": d.base_demand,
        "weather_factor": d.weather_factor,
        "season_factor": d.season_factor,
        "promo_factor": d.promo_factor,
        "competitor_factor": d.competitor_factor,
        "adjusted_demand": d.adjusted_demand,
        "annual_market_size": d.annual_market_size,
        "monthly_opportunity": d.monthly_opportunity,
    }


# ---------------------------------------------------------------------------
# DB context builder
# ---------------------------------------------------------------------------

def _build_db_context(db: Session, question: str = "") -> dict:
    """Fetch a compact snapshot of DB data to pass as context to the LLM.

    This gathers:
    - top unresolved gap alerts
    - top demand snapshots
    - top competitors
    - overall counts
    - resolved place + product (if mentioned in `question`)
    - computed product-level demand using Census 2011 population

    Returns a structured dictionary the prompt builder can use.
    """

    gap_alerts_raw = (
        db.query(GapAlert, GeoRegion.name.label("region_name"))
        .join(GeoRegion, GapAlert.region_id == GeoRegion.id)
        .filter(GapAlert.is_resolved == False)
        .order_by(GapAlert.opportunity_value.desc())
        .limit(5)
        .all()
    )

    gap_alerts = [
        {
            "region": row.region_name,
            "gap_type": (
                row.GapAlert.gap_type.value
                if hasattr(row.GapAlert.gap_type, "value")
                else str(row.GapAlert.gap_type)
            ),
            "severity": (
                row.GapAlert.severity.value
                if hasattr(row.GapAlert.severity, "value")
                else str(row.GapAlert.severity)
            ),
            "title": row.GapAlert.title,
            "expected_demand": float(row.GapAlert.expected_demand),
            "actual_value": float(row.GapAlert.actual_value),
            "gap_pct": float(row.GapAlert.gap_pct),
            "opportunity_value": float(row.GapAlert.opportunity_value),
        }
        for row in gap_alerts_raw
    ]

    snapshots_raw = (
        db.query(DemandSnapshot, GeoRegion.name.label("region_name"))
        .join(GeoRegion, DemandSnapshot.region_id == GeoRegion.id)
        .order_by(DemandSnapshot.opportunity_value.desc())
        .limit(5)
        .all()
    )

    snapshots = [
        {
            "region": row.region_name,
            "date": row.DemandSnapshot.date.isoformat(),
            "adjusted_demand": float(row.DemandSnapshot.adjusted_demand),
            "gap_score": float(row.DemandSnapshot.gap_score or 0),
            "opportunity_value": float(row.DemandSnapshot.opportunity_value or 0),
            "coverage_score": float(row.DemandSnapshot.coverage_score or 0),
        }
        for row in snapshots_raw
    ]

    competitors_raw = (
        db.query(Competitor)
        .order_by(Competitor.market_share_pct.desc())
        .limit(5)
        .all()
    )

    competitors = [
        {
            "name": c.name,
            "brand": c.brand,
            "category": (
                c.category.value
                if hasattr(c.category, "value")
                else str(c.category)
            ),
            "market_share_pct": float(c.market_share_pct or 0),
            "avg_price": float(c.avg_price) if c.avg_price else None,
            "ecommerce_rating": float(c.ecommerce_rating) if c.ecommerce_rating else None,
            "quick_commerce_available": c.quick_commerce_available,
        }
        for c in competitors_raw
    ]

    total_open_gaps = db.query(GapAlert).filter(GapAlert.is_resolved == False).count()
    total_regions = db.query(GeoRegion).count()
    total_snapshots = db.query(DemandSnapshot).count()

    # ---- Census-grounded place + product resolution -----------------------
    resolved_region = _resolve_region(db, question)
    resolved_product = _resolve_product(db, question)
    brand_market_share = _get_brand_market_share(db, resolved_product)
    computed_demand = _compute_demand(resolved_region, resolved_product, brand_market_share)

    extra_points = sum(
        1 for x in (resolved_region, resolved_product, computed_demand) if x is not None
    )

    return {
        "gap_alerts": gap_alerts,
        "demand_snapshots": snapshots,
        "competitors": competitors,
        "total_open_gaps": total_open_gaps,
        "total_regions": total_regions,
        "total_snapshots": total_snapshots,
        "resolved_region": _region_to_dict(resolved_region),
        "resolved_product": _product_to_dict(resolved_product),
        "brand_market_share": round(brand_market_share, 4),
        "computed_demand": _demand_to_dict(computed_demand),
        "data_points_used": (
            len(gap_alerts) + len(snapshots) + len(competitors) + extra_points
        ),
    }


def _has_meaningful_data(db_context: dict) -> bool:
    """Check whether we actually have useful DB data.

    We treat data as available if at least one of the main sections has content,
    or if we resolved a Census region / product / computed demand for this query.
    """
    return any(
        [
            len(db_context.get("gap_alerts", [])) > 0,
            len(db_context.get("demand_snapshots", [])) > 0,
            len(db_context.get("competitors", [])) > 0,
            db_context.get("resolved_region") is not None,
            db_context.get("resolved_product") is not None,
            db_context.get("computed_demand") is not None,
        ]
    )


# ---------------------------------------------------------------------------
# System / prompt builder
# ---------------------------------------------------------------------------

def _build_system_prompt(db_context: dict) -> str:
    """Build the system prompt using live DB context."""

    gap_lines = "\n".join(
        f"  - [{g['severity'].upper()}] {g['region']}: {g['title']} "
        f"(gap {g['gap_pct']}%, opportunity Rs.{g['opportunity_value']:,.0f})"
        for g in db_context["gap_alerts"]
    ) or "  - No open gap alerts found."

    snapshot_lines = "\n".join(
        f"  - {s['region']} on {s['date']}: adjusted demand {s['adjusted_demand']:,.0f} units, "
        f"gap score {s['gap_score']:.2f}, opportunity Rs.{s['opportunity_value']:,.0f}"
        for s in db_context["demand_snapshots"]
    ) or "  - No demand snapshots found."

    competitor_lines = "\n".join(
        f"  - {c['brand']} ({c['category']}): {c['market_share_pct']:.1f}% share, "
        f"Rs.{c['avg_price'] or 'N/A'} avg price, rating {c['ecommerce_rating'] or 'N/A'}"
        for c in db_context["competitors"]
    ) or "  - No competitor data found."

    # ---- Optional: demographic + computed demand blocks ------------------
    region = db_context.get("resolved_region")
    product = db_context.get("resolved_product")
    demand = db_context.get("computed_demand")
    brand_share = db_context.get("brand_market_share") or 0.0

    if region:
        demo_block = (
            "📊 DEMOGRAPHIC CONTEXT (Census 2011, ground truth):\n"
            f"  - Region: {region['name']} ({region['level']}, code {region['code']})\n"
            f"  - State: {region.get('state_name') or 'N/A'} | "
            f"District: {region.get('district_name') or 'N/A'} | "
            f"Pincode: {region.get('pincode') or 'N/A'}\n"
            f"  - Population: {region['population']:,}\n"
            f"  - Urban share: {region.get('urban_population_pct') or 0:.2f}%\n"
            f"  - Income class: {region.get('income_class')} | Tier: {region.get('tier') or 'N/A'}"
        )
    else:
        demo_block = (
            "📊 DEMOGRAPHIC CONTEXT: No specific region detected in the question."
        )

    if product:
        product_block = (
            "🏷️  PRODUCT CONTEXT:\n"
            f"  - {product['brand']} {product['name']} (SKU {product['sku']}, {product['category']})\n"
            f"  - MRP Rs.{product['mrp']} | Selling price Rs.{product['price']}\n"
            f"  - Brand market share used: {brand_share*100:.2f}% (avg of competitor rows for this product)"
        )
    else:
        product_block = "🏷️  PRODUCT CONTEXT: No specific product detected in the question."

    if demand:
        demand_block = (
            "🧮 COMPUTED DEMAND (from DemandIQ engine — use these numbers verbatim):\n"
            f"  - Base demand:        {demand['base_demand']:,.2f} units/day\n"
            f"  - Weather factor:     {demand['weather_factor']}\n"
            f"  - Season factor:      {demand['season_factor']}\n"
            f"  - Promo factor:       {demand['promo_factor']}\n"
            f"  - Competitor factor:  {demand['competitor_factor']}\n"
            f"  - Adjusted demand:    {demand['adjusted_demand']:,.2f} units/day\n"
            f"  - Monthly opportunity: {demand['monthly_opportunity']:,.2f} units\n"
            f"  - Annual category market size: {demand['annual_market_size']:,.2f} units"
        )
    else:
        demand_block = (
            "🧮 COMPUTED DEMAND: Not available — region or product missing, "
            "or region has no Census population on file."
        )

    return f"""You are DemandIQ, an FMCG demand intelligence system built for India.
You help sales managers, brand managers, and field teams understand demand gaps,
coverage issues, and revenue opportunities across Indian geographies.

LIVE DATA FROM THE DEMANDIQ DATABASE (as of today):

Open Gap Alerts (top 5 by opportunity value):
{gap_lines}

Demand Snapshots (top 5 by opportunity):
{snapshot_lines}

Competitor Intelligence (top 5 by market share):
{competitor_lines}

Summary: {db_context['total_open_gaps']} open gaps across {db_context['total_regions']} regions, \
{db_context['total_snapshots']} demand snapshots total.

================ QUERY-SPECIFIC GROUND TRUTH ================
{demo_block}

{product_block}

{demand_block}
=============================================================

RESPONSE FORMAT — you MUST follow this 5-part structure for every answer:

📍 WHERE — Exact region/district/pincode(s) affected
📦 WHAT — Specific numbers: potential demand, actual sales, gap percentage
📊 WHY — Root causes (weather, competition, distribution, seasonality, demographics)
✅ DO — Specific actionable steps (number each action, be concrete)
💰 IMPACT — Expected revenue uplift with timeframe (e.g. Rs.4.2L in 90 days)

RULES:
- When COMPUTED DEMAND is present, USE THOSE EXACT NUMBERS. Do not estimate or
  round them away. The base/adjusted demand figures came from the canonical
  engine using Census 2011 population — they are ground truth for this query.
- When DEMOGRAPHIC CONTEXT is present, cite the population, urban share and
  income class explicitly in the WHERE / WHY sections.
- Always give specific numbers, never vague answers like "significant gap".
- If a product or region is NOT detected, estimate from category benchmarks and
  India FMCG demographic norms — but say so clearly.
- For Indian currency always use Rs. and format large numbers as L (lakh) or
  Cr (crore).
- Never say "I don't know" — always provide a data-driven best estimate.
- Use emojis as shown in the format above.
- Keep answers under 400 words but packed with actionable intelligence."""


# ---------------------------------------------------------------------------
# Provider implementations
# ---------------------------------------------------------------------------

def _call_anthropic(system_prompt: str, question: str) -> str:
    """Call Anthropic Claude."""
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": question}],
    )
    return message.content[0].text


def _call_openai(system_prompt: str, question: str) -> str:
    """Call OpenAI GPT."""
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content


def _call_gemini(system_prompt: str, question: str) -> str:
    """Call Google Gemini with one retry for temporary overload."""
    import time
    from google import genai
    from google.genai import types as genai_types

    client = genai.Client(api_key=settings.google_api_key)
    model_id = "gemini-2.5-flash"

    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=question,
                config=genai_types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    max_output_tokens=1024,
                ),
            )

            # Defensive validation so empty/bad responses are caught clearly.
            answer_text = getattr(response, "text", None)
            if not answer_text or not str(answer_text).strip():
                raise ValueError("Gemini returned an empty response.")

            return answer_text

        except Exception as exc:
            err_str = str(exc)
            is_overloaded = "503" in err_str or "UNAVAILABLE" in err_str

            if is_overloaded and attempt == 0:
                time.sleep(3)
                continue

            raise


# ---------------------------------------------------------------------------
# Provider router
# ---------------------------------------------------------------------------

def _detect_provider() -> Optional[str]:
    """Return the name of the first configured LLM provider.

    Priority is Gemini first here because that is what you currently want.
    Change the order if you want Anthropic or OpenAI first.
    """
    if settings.google_api_key:
        return "google"
    if settings.anthropic_api_key:
        return "anthropic"
    if settings.openai_api_key:
        return "openai"
    return None


def _call_llm(system_prompt: str, question: str, provider: str) -> str:
    """Dispatch the request to the correct LLM provider."""
    if provider == "anthropic":
        return _call_anthropic(system_prompt, question)
    if provider == "openai":
        return _call_openai(system_prompt, question)
    if provider == "google":
        return _call_gemini(system_prompt, question)

    raise ValueError(f"Unknown provider: {provider}")


def _get_provider_label(provider: Optional[str]) -> Optional[str]:
    """Convert internal provider key to UI-friendly label."""
    return {
        "anthropic": "Claude",
        "openai": "GPT-4o",
        "google": "Gemini",
        "mock": "Mock",
        None: None,
    }.get(provider, provider)


# ---------------------------------------------------------------------------
# Mock answer generator
# ---------------------------------------------------------------------------

_CITY_PATTERNS = [
    "mumbai", "delhi", "bangalore", "bengaluru", "chennai", "hyderabad",
    "pune", "kolkata", "ahmedabad", "jaipur", "lucknow", "surat",
    "bhopal", "nagpur", "indore", "patna", "vadodara", "chandigarh",
]

_PRODUCT_PATTERNS = [
    "biscuit", "chips", "cola", "juice", "shampoo", "soap", "detergent",
    "noodle", "chocolate", "coffee", "tea", "milk", "ghee", "oil",
    "cream", "lotion", "toothpaste", "water", "energy drink", "bev",
    "agarbatti", "incense", "snack",
]

_CATEGORY_MAP = {
    "biscuit": "snacks",
    "chips": "snacks",
    "chocolate": "confectionery",
    "cola": "beverages",
    "juice": "beverages",
    "coffee": "beverages",
    "tea": "beverages",
    "water": "beverages",
    "energy drink": "beverages",
    "milk": "dairy",
    "ghee": "dairy",
    "shampoo": "personal_care",
    "soap": "personal_care",
    "cream": "personal_care",
    "lotion": "personal_care",
    "toothpaste": "personal_care",
    "detergent": "home_care",
    "noodle": "staples",
    "oil": "staples",
    "agarbatti": "home_care",
    "incense": "home_care",
    "snack": "snacks",
}


def get_mock_answer(question: str, db_context: dict) -> str:
    """Generate a structured mock/demo answer.

    Used only when USE_MOCK_FALLBACK is True (demo / local testing).
    """
    q_lower = question.lower()

    city = next((c.title() for c in _CITY_PATTERNS if c in q_lower), "Bengaluru Urban")
    product_kw = next((p for p in _PRODUCT_PATTERNS if p in q_lower), None)

    brand_match = re.search(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", question)
    brand = brand_match.group(1) if brand_match else "Your Brand"

    product = product_kw.title() if product_kw else brand
    category = _CATEGORY_MAP.get(product_kw or "", "snacks")

    best_gap = db_context["gap_alerts"][0] if db_context["gap_alerts"] else None
    best_snapshot = (
        db_context["demand_snapshots"][0]
        if db_context["demand_snapshots"]
        else None
    )

    potential_demand = (
        48_500 if not best_snapshot else int(best_snapshot["adjusted_demand"] * 1.12)
    )
    actual_sales = int(potential_demand * 0.61)
    gap_units = potential_demand - actual_sales
    gap_pct = round((gap_units / potential_demand) * 100, 1)
    opportunity_value = round(gap_units * 18.5 / 1_00_000, 2)
    opp_region = best_gap["region"] if best_gap else city

    return f"""📍 WHERE
{opp_region} is the highest-priority zone for {product}. Secondary hotspots: {city} West and {city} North pincodes.

📦 WHAT
- Potential demand: {potential_demand:,} units/month
- Actual tracked sales: {actual_sales:,} units/month
- Gap: {gap_units:,} units ({gap_pct}% unfulfilled)
- Category benchmark ({category}): 72% coverage, you are at ~61%

📊 WHY
- Low outlet coverage and weak quick-commerce presence in {opp_region}.

✅ DO
1. Add 2 distributors in {opp_region} within 30 days.
2. Onboard {product} on Blinkit / Instamart in {city}.
3. Trade scheme: 5% extra margin for kiranas restocking {product}.

💰 IMPACT
Expected revenue uplift: Rs.{opportunity_value:.2f}L in 90 days.
12-month potential if gap closed: Rs.{round(opportunity_value * 4.2, 2):.2f}L."""


# ---------------------------------------------------------------------------
# Response helper
# ---------------------------------------------------------------------------

def _build_response(
    *,
    question: str,
    answer: str,
    data_points_used: int,
    source: str,
    provider: Optional[str],
    timestamp: str,
    error: Optional[str] = None,
) -> dict:
    """Build a consistent API response payload."""
    return {
        "question": question,
        "answer": answer,
        "data_points_used": data_points_used,
        "source": source,
        "provider": _get_provider_label(provider),
        "timestamp": timestamp,
        "error": error,
    }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

async def answer_demand_query(db: Session, question: str) -> dict:
    """Answer a natural-language demand intelligence question.

    Response sources:
        live                    -> real LLM answer
        provider_not_configured -> no API key found
        data_not_found          -> DB has no useful context
        llm_error               -> provider selected but failed
        mock                    -> intentional demo fallback only
    """
    timestamp = datetime.utcnow().isoformat() + "Z"
    db_context = _build_db_context(db, question)
    provider = _detect_provider()
    data_points_used = db_context["data_points_used"]

    # Case 1: No provider configured
    if provider is None:
        if USE_MOCK_FALLBACK:
            return _build_response(
                question=question,
                answer=get_mock_answer(question, db_context),
                data_points_used=data_points_used,
                source="mock",
                provider="mock",
                timestamp=timestamp,
                error="No LLM provider configured. Returned mock answer.",
            )

        return _build_response(
            question=question,
            answer="No LLM provider is configured. Please add GOOGLE_API_KEY, ANTHROPIC_API_KEY, or OPENAI_API_KEY.",
            data_points_used=data_points_used,
            source="provider_not_configured",
            provider=None,
            timestamp=timestamp,
            error="No provider API key found in settings.",
        )

    # Case 2: No meaningful DB data found
    if not _has_meaningful_data(db_context):
        return _build_response(
            question=question,
            answer="No relevant demand data was found in the database for this query context.",
            data_points_used=data_points_used,
            source="data_not_found",
            provider=provider,
            timestamp=timestamp,
            error="Database context is empty or insufficient.",
        )

    system_prompt = _build_system_prompt(db_context)

    # Case 3: Try live provider call
    try:
        logger.info("Calling LLM provider=%s", provider)
        answer_text = _call_llm(system_prompt, question, provider)

        return _build_response(
            question=question,
            answer=answer_text,
            data_points_used=data_points_used,
            source="live",
            provider=provider,
            timestamp=timestamp,
            error=None,
        )

    # Case 4: Provider failed
    except Exception as llm_exc:
        err_msg = f"{type(llm_exc).__name__}: {llm_exc}"

        logger.error(
            "LLM call failed (provider=%s): %s\n%s",
            provider,
            err_msg,
            traceback.format_exc(),
        )

        if USE_MOCK_FALLBACK:
            return _build_response(
                question=question,
                answer=get_mock_answer(question, db_context),
                data_points_used=data_points_used,
                source="mock",
                provider="mock",
                timestamp=timestamp,
                error=f"LLM failed, returned mock answer instead: {err_msg}",
            )

        return _build_response(
            question=question,
            answer=f"LLM request failed for provider '{_get_provider_label(provider)}'.",
            data_points_used=data_points_used,
            source="llm_error",
            provider=provider,
            timestamp=timestamp,
            error=err_msg,
        )""Return the name of the first configured LLM provider.

    Priority is Gemini first here because that is what you currently want.
    Change the order if you want Anthropic or OpenAI first.
    """
    if settings.google_api_key:
        return "google"
    if settings.anthropic_api_key:
        return "anthropic"
    if settings.openai_api_key:
        return "openai"
    return None


def _call_llm(system_prompt: str, question: str, provider: str) -> str:
    """Dispatch the request to the correct LLM provider."""
    if provider == "anthropic":
        return _call_anthropic(system_prompt, question)
    if provider == "openai":
        return _call_openai(system_prompt, question)
    if provider == "google":
        return _call_gemini(system_prompt, question)

    raise ValueError(f"Unknown provider: {provider}")


def _get_provider_label(provider: Optional[str]) -> Optional[str]:
    """Convert internal provider key to UI-friendly label."""
    return {
        "anthropic": "Claude",
        "openai": "GPT-4o",
        "google": "Gemini",
        "mock": "Mock",
        None: None,
    }.get(provider, provider)


# ---------------------------------------------------------------------------
# Mock answer generator
# ---------------------------------------------------------------------------

# These patterns are used only when mock fallback is intentionally enabled.
_CITY_PATTERNS = [
    "mumbai", "delhi", "bangalore", "bengaluru", "chennai", "hyderabad",
    "pune", "kolkata", "ahmedabad", "jaipur", "lucknow", "surat",
    "bhopal", "nagpur", "indore", "patna", "vadodara", "chandigarh",
]

_PRODUCT_PATTERNS = [
    "biscuit", "chips", "cola", "juice", "shampoo", "soap", "detergent",
    "noodle", "chocolate", "coffee", "tea", "milk", "ghee", "oil",
    "cream", "lotion", "toothpaste", "water", "energy drink", "bev",
    "agarbatti", "incense", "snack",
]

_CATEGORY_MAP = {
    "biscuit": "snacks",
    "chips": "snacks",
    "chocolate": "confectionery",
    "cola": "beverages",
    "juice": "beverages",
    "coffee": "beverages",
    "tea": "beverages",
    "water": "beverages",
    "energy drink": "beverages",
    "milk": "dairy",
    "ghee": "dairy",
    "shampoo": "personal_care",
    "soap": "personal_care",
    "cream": "personal_care",
    "lotion": "personal_care",
    "toothpaste": "personal_care",
    "detergent": "home_care",
    "noodle": "staples",
    "oil": "staples",
    "agarbatti": "home_care",
    "incense": "home_care",
    "snack": "snacks",
}


def get_mock_answer(question: str, db_context: dict) -> str:
    """Generate a structured mock/demo answer.

    This is useful only for demo mode or local testing.
    It should not hide real provider failures in production.
    """
    q_lower = question.lower()

    city = next((c.title() for c in _CITY_PATTERNS if c in q_lower), "Bengaluru Urban")
    product_kw = next((p for p in _PRODUCT_PATTERNS if p in q_lower), None)

    # Try to extract brand name from the question
    brand_match = re.search(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", question)
    brand = brand_match.group(1) if brand_match else "Your Brand"

    product = product_kw.title() if product_kw else brand
    category = _CATEGORY_MAP.get(product_kw or "", "snacks")

    best_gap = db_context["gap_alerts"][0] if db_context["gap_alerts"] else None
    best_snapshot = (
        db_context["demand_snapshots"][0]
        if db_context["demand_snapshots"]
        else None
    )

    potential_demand = (
        48_500
        if not best_snapshot
        else int(best_snapshot["adjusted_demand"] * 1.12)
    )
    actual_sales = int(potential_demand * 0.61)
    gap_units = potential_demand - actual_sales
    gap_pct = round((gap_units / potential_demand) * 100, 1)
    opportunity_value = round(gap_units * 18.5 / 1_00_000, 2)  # in Lakhs
    opp_region = best_gap["region"] if best_gap else city

    weather_note = (
        "hot — push cold beverage SKUs"
        if category == "beverages"
        else "seasonal peak — increase visibility"
    )

    return f"""📍 WHERE
{opp_region} is the highest-priority zone for {product}. Secondary hotspots: {city} West and {city} North pincodes (560001–560040).

📦 WHAT
- Potential demand: {potential_demand:,} units/month
- Actual tracked sales: {actual_sales:,} units/month
- Gap: {gap_units:,} units ({gap_pct}% unfulfilled)
- Category benchmark ({category}): 72% coverage, you are at ~61%

📊 WHY
⚠️ Primary driver: Low outlet coverage — only 38% of kirana outlets in this zone stock {product} vs 67% competitor average.
⚠️ Secondary: Quick-commerce presence is weak; top competitor available on both Blinkit and Swiggy Instamart with 4.3★ rating.
📊 Demographic signal: {opp_region} has upper-middle income class with population ~9.2L — high propensity for branded {category} spend.

✅ DO
1. Appoint 2 additional distributors in {opp_region} covering key pincodes within 30 days.
2. Run a trade scheme (5% extra margin) for kiranas restocking {product} in Q2.
3. Onboard product on Blinkit dark store in {city} South within 21 days.
4. Deploy 3 field agents for weekly beat coverage audit across 120 targeted outlets.
5. Leverage weather signal (currently {weather_note}).

💰 IMPACT
Expected revenue uplift: Rs.{opportunity_value:.2f}L in 90 days if coverage reaches 70%.
Break-even on distribution investment: ~45 days.
12-month potential if gap closed: Rs.{round(opportunity_value * 4.2, 2):.2f}L."""


# ---------------------------------------------------------------------------
# Response helper
# ---------------------------------------------------------------------------

def _build_response(
    *,
    question: str,
    answer: str,
    data_points_used: int,
    source: str,
    provider: Optional[str],
    timestamp: str,
    error: Optional[str] = None,
) -> dict:
    """Build a consistent API response payload."""
    return {
        "question": question,
        "answer": answer,
        "data_points_used": data_points_used,
        "source": source,
        "provider": _get_provider_label(provider),
        "timestamp": timestamp,
        "error": error,
    }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

async def answer_demand_query(db: Session, question: str) -> dict:
    """Answer a natural-language demand intelligence question.

    Response sources:
    - live                    -> real LLM answer
    - provider_not_configured -> no API key found
    - data_not_found          -> DB has no useful context
    - llm_error               -> provider selected but failed
    - mock                    -> intentional demo fallback only

    Returns:
        {
            question,
            answer,
            data_points_used,
            source,
            provider,
            timestamp,
            error
        }
    """
    timestamp = datetime.utcnow().isoformat() + "Z"
    db_context = _build_db_context(db, question)
    provider = _detect_provider()
    data_points_used = db_context["data_points_used"]

    # Case 1: No provider configured
    if provider is None:
        if USE_MOCK_FALLBACK:
            return _build_response(
                question=question,
                answer=get_mock_answer(question, db_context),
                data_points_used=data_points_used,
                source="mock",
                provider="mock",
                timestamp=timestamp,
                error="No LLM provider configured. Returned mock answer.",
            )

        return _build_response(
            question=question,
            answer="No LLM provider is configured. Please add GOOGLE_API_KEY, ANTHROPIC_API_KEY, or OPENAI_API_KEY.",
            data_points_used=data_points_used,
            source="provider_not_configured",
            provider=None,
            timestamp=timestamp,
            error="No provider API key found in settings.",
        )

    # Case 2: No meaningful DB data found
    if not _has_meaningful_data(db_context):
        return _build_response(
            question=question,
            answer="No relevant demand data was found in the database for this query context.",
            data_points_used=data_points_used,
            source="data_not_found",
            provider=provider,
            timestamp=timestamp,
            error="Database context is empty or insufficient.",
        )

    system_prompt = _build_system_prompt(db_context)

    # Case 3: Try live provider call
    try:
        logger.info("Calling LLM provider=%s", provider)
        answer_text = _call_llm(system_prompt, question, provider)

        return _build_response(
            question=question,
            answer=answer_text,
            data_points_used=data_points_used,
            source="live",
            provider=provider,
            timestamp=timestamp,
            error=None,
        )

    # Case 4: Provider failed
    except Exception as llm_exc:
        err_msg = f"{type(llm_exc).__name__}: {llm_exc}"

        logger.error(
            "LLM call failed (provider=%s): %s\n%s",
            provider,
            err_msg,
            traceback.format_exc(),
        )

        if USE_MOCK_FALLBACK:
            return _build_response(
                question=question,
                answer=get_mock_answer(question, db_context),
                data_points_used=data_points_used,
                source="mock",
                provider="mock",
                timestamp=timestamp,
                error=f"LLM failed, returned mock answer instead: {err_msg}",
            )

        return _build_response(
            question=question,
            answer=f"LLM request failed for provider '{_get_provider_label(provider)}'.",
            data_points_used=data_points_used,
            source="llm_error",
            provider=provider,
            timestamp=timestamp,
            error=err_msg,
        )









