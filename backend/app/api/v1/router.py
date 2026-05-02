"""DemandIQ API v1 router."""
from fastapi import APIRouter
from app.api.v1.routes import (
    auth, dashboard, demand, gaps, insights, actions, health, regions, competitors,
    query, weather, maps,
)

router = APIRouter()

router.include_router(health.router)
router.include_router(auth.router, prefix="/auth")
router.include_router(dashboard.router, prefix="/dashboard")
router.include_router(demand.router, prefix="/demand")
router.include_router(gaps.router, prefix="/gaps")
router.include_router(insights.router, prefix="/insights")
router.include_router(actions.router, prefix="/actions")
router.include_router(regions.router, prefix="/regions")
router.include_router(competitors.router, prefix="/competitors")
router.include_router(query.router, prefix="/query")
router.include_router(weather.router, prefix="/weather")
router.include_router(maps.router, prefix="/maps")
