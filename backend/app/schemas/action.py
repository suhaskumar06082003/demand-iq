"""DemandIQ action task schemas."""
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import TaskPriority, TaskStatus


class ActionCreateRequest(BaseModel):
    """Payload for creating a new action task."""

    title: str
    description: Optional[str] = None
    region_id: Optional[str] = None
    product_id: Optional[str] = None
    insight_id: Optional[str] = None
    assignee_id: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[date] = None


class ActionUpdateRequest(BaseModel):
    """Payload for updating an existing action task."""

    status: Optional[TaskStatus] = None
    result_notes: Optional[str] = None
    assignee_id: Optional[str] = None


class ActionResponse(BaseModel):
    """Full action task detail response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: Optional[str] = None
    region_id: Optional[str] = None
    product_id: Optional[str] = None
    insight_id: Optional[str] = None
    assignee_id: Optional[str] = None
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[date] = None
    completed_at: Optional[datetime] = None
    result_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
