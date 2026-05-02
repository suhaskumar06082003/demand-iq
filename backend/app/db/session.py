"""DemandIQ SQLAlchemy engine and session factory."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,       # reconnect on stale connections
    pool_recycle=3600,        # recycle connections every hour
    pool_size=10,             # number of persistent connections
    max_overflow=20,          # extra connections beyond pool_size allowed in bursts
    echo=settings.debug,      # log SQL statements in debug mode
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables() -> None:
    """Create all database tables from the ORM metadata.

    Import order matters — models must be registered with Base before calling
    ``create_all``.  The ``app.db.models`` package import triggers all model
    class definitions.
    """
    from app.db.base import Base
    import app.db.models  # noqa: F401 — side-effect: registers all model mappers

    Base.metadata.create_all(bind=engine)
