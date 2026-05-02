"""DemandIQ Action Task routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep, AnalystDep
from app.schemas.action import ActionCreateRequest, ActionUpdateRequest, ActionResponse
from app.services.action_service import create_action, get_actions, update_action, get_action_stats
from app.utils.enums import TaskStatus

router = APIRouter(tags=["actions"])


@router.post("/", response_model=ActionResponse, status_code=201)
def create_action_task(
    payload: ActionCreateRequest,
    db: Session = Depends(get_db),
    current_user: AnalystDep = None,
):
    """Create a new action task."""
    return create_action(db, payload, created_by=current_user.id if current_user else None)


@router.get("/", response_model=list[ActionResponse])
def list_actions(
    status: Optional[TaskStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """List action tasks with optional status filter."""
    return get_actions(db, status=status, skip=skip, limit=limit)


@router.patch("/{task_id}", response_model=ActionResponse)
def update_action_task(
    task_id: str,
    payload: ActionUpdateRequest,
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Update action task status or notes."""
    result = update_action(db, task_id, payload)
    if not result:
        raise HTTPException(status_code=404, detail="Action task not found")
    return result


@router.get("/stats")
def action_stats(
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
):
    """Return action task statistics."""
    return get_action_stats(db)
