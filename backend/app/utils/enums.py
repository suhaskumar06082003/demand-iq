"""DemandIQ shared enumerations."""
from enum import Enum


class RegionLevel(str, Enum):
    COUNTRY = "country"
    STATE = "state"
    DISTRICT = "district"
    TALUK = "taluk"
    PINCODE = "pincode"


class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    ANALYST = "analyst"
    FIELD_AGENT = "field_agent"
    VIEWER = "viewer"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InsightType(str, Enum):
    DEMAND_GAP = "demand_gap"
    COVERAGE_ISSUE = "coverage_issue"
    COMPETITOR_THREAT = "competitor_threat"
    OPPORTUNITY = "opportunity"
    SUPPLY_ISSUE = "supply_issue"
    SEASONALITY = "seasonality"
    PRICE_ANOMALY = "price_anomaly"


class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class GapType(str, Enum):
    DEMAND_GAP = "demand_gap"
    COVERAGE_GAP = "coverage_gap"
    SUPPLY_GAP = "supply_gap"
    MARKET_SHARE_GAP = "market_share_gap"


class ChannelType(str, Enum):
    GENERAL_TRADE = "general_trade"
    MODERN_TRADE = "modern_trade"
    ECOMMERCE = "ecommerce"
    QUICK_COMMERCE = "quick_commerce"
    DIRECT = "direct"


class WeatherType(str, Enum):
    SUNNY = "sunny"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    STORMY = "stormy"
    COLD = "cold"
    HOT = "hot"


class IncomeClass(str, Enum):
    LOW = "low"
    LOWER_MIDDLE = "lower_middle"
    MIDDLE = "middle"
    UPPER_MIDDLE = "upper_middle"
    HIGH = "high"


class IngestionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


class ProductCategory(str, Enum):
    BEVERAGES = "beverages"
    SNACKS = "snacks"
    DAIRY = "dairy"
    PERSONAL_CARE = "personal_care"
    HOME_CARE = "home_care"
    STAPLES = "staples"
    CONFECTIONERY = "confectionery"
    FROZEN = "frozen"
    BAKERY = "bakery"
    OTHER = "other"


class CompetitorDataSource(str, Enum):
    ECOMMERCE = "ecommerce"
    QUICK_COMMERCE = "quick_commerce"
    FIELD_SURVEY = "field_survey"
    DISTRIBUTOR = "distributor"
    MANUAL = "manual"


class PromotionType(str, Enum):
    DISCOUNT = "discount"
    BUNDLE = "bundle"
    VISIBILITY = "visibility"
    SCHEME = "scheme"


ROLE_HIERARCHY = {
    UserRole.SUPER_ADMIN: 5,
    UserRole.ADMIN: 4,
    UserRole.ANALYST: 3,
    UserRole.FIELD_AGENT: 2,
    UserRole.VIEWER: 1,
}


def has_role_or_above(user_role: UserRole, required_role: UserRole) -> bool:
    """Return True if user_role meets or exceeds required_role in hierarchy."""
    return ROLE_HIERARCHY.get(user_role, 0) >= ROLE_HIERARCHY.get(required_role, 0)
