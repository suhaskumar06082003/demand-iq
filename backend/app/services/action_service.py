"""DemandIQ Action Task Service."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.models.action_task import ActionTask
from app.db.models.ai_insight import AIInsight
from app.repositories.action_repository import ActionRepository
from app.schemas.action import ActionCreateRequest, ActionUpdateRequest, ActionResponse
from app.utils.enums import TaskStatus, TaskPriority
import uuid


def create_action(db: Session, payload: ActionCreateRequest, created_by: str = None) -> ActionResponse:
    task = ActionTask(
        id=str(uuid.uuid4()),
        title=payload.title,
        description=payload.description,
        region_id=payload.region_id,
        product_id=payload.product_id,
        insight_id=payload.insight_id,
        assignee_id=payload.assignee_id,
        status=TaskStatus.PENDING,
        priority=payload.priority,
        due_date=payload.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return _to_response(task)


def get_actions(
    db: Session,
    status: Optional[TaskStatus] = None,
    assignee_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> List[ActionResponse]:
    repo = ActionRepository(db)
    if status:
        tasks = repo.get_by_status(status, skip=skip, limit=limit)
    elif assignee_id:
        tasks = repo.get_by_assignee(assignee_id)
    else:
        tasks = repo.get_all(skip=skip, limit=limit)
    return [_to_response(t) for t in tasks]


def update_action(db: Session, task_id: str, payload: ActionUpdateRequest) -> Optional[ActionResponse]:
    repo = ActionRepository(db)
    task = repo.get(task_id)
    if not task:
        return None
    if payload.status:
        task.status = payload.status
        if payload.status == TaskStatus.COMPLETED:
            task.completed_at = datetime.utcnow()
    if payload.result_notes:
        task.result_notes = payload.result_notes
    if payload.assignee_id:
        task.assignee_id = payload.assignee_id
    db.commit()
    db.refresh(task)
    return _to_response(task)


def get_action_stats(db: Session) -> dict:
    repo = ActionRepository(db)
    return repo.get_stats()


def _to_response(t: ActionTask) -> ActionResponse:
    return ActionResponse(
        id=t.id,
        title=t.title,
        description=t.description,
        region_id=t.region_id,
        product_id=t.product_id,
        insight_id=t.insight_id,
        assignee_id=t.assignee_id,
        status=t.status,
        priority=t.priority,
        due_date=t.due_date,
        completed_at=t.completed_at,
        result_notes=t.result_notes,
        created_at=t.created_at,
        updated_at=t.updated_at,
    )
