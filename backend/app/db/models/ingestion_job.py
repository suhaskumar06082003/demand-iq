"""DemandIQ IngestionJob model — data pipeline job tracking."""
import uuid

from sqlalchemy import Column, Enum as SAEnum, Integer, String, Text, TIMESTAMP, func

from app.db.base import Base
from app.utils.enums import IngestionStatus


class IngestionJob(Base):
    """Tracks the lifecycle of a data ingestion pipeline run.

    Records progress, failure details, and timing for observability.
    """

    __tablename__ = "ingestion_jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_type = Column(String(100), nullable=False)
    status = Column(SAEnum(IngestionStatus, values_callable=lambda x: [e.value for e in x]), default=IngestionStatus.PENDING)
    source = Column(String(255), nullable=True)
    records_processed = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(TIMESTAMP, nullable=True)
    completed_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    def __repr__(self) -> str:
        return f"<IngestionJob {self.job_type} status={self.status.value}>"
