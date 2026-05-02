"""DemandIQ database models — import all models here so SQLAlchemy mapper sees them."""
from app.db.models.tenant import Tenant
from app.db.models.user import User
from app.db.models.geo_region import GeoRegion
from app.db.models.outlet import Outlet
from app.db.models.product import Product
from app.db.models.sales_transaction import SalesTransaction
from app.db.models.inventory_snapshot import InventorySnapshot
from app.db.models.demand_snapshot import DemandSnapshot
from app.db.models.gap_alert import GapAlert
from app.db.models.competitor import Competitor
from app.db.models.ai_insight import AIInsight
from app.db.models.action_task import ActionTask
from app.db.models.promotion import Promotion
from app.db.models.weather_data import WeatherData
from app.db.models.audit_log import AuditLog
from app.db.models.ingestion_job import IngestionJob

__all__ = [
    "Tenant",
    "User",
    "GeoRegion",
    "Outlet",
    "Product",
    "SalesTransaction",
    "InventorySnapshot",
    "DemandSnapshot",
    "GapAlert",
    "Competitor",
    "AIInsight",
    "ActionTask",
    "Promotion",
    "WeatherData",
    "AuditLog",
    "IngestionJob",
]
