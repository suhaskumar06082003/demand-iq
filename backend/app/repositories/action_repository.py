"""DemandIQ ActionTask repository."""
from datetime import date, datetime, timezone
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.db.models.action_task import ActionTask
from app.repositories.base import BaseRepository
from app.utils.enums import TaskStatus


class ActionRepository(BaseRepository[ActionTask]):
    def __init__(self, db: Session):
        super().__init__(ActionTask, db)

    def get_by_status(
        self, status: TaskStatus, skip: int = 0, limit: int = 100
    ) -> List[ActionTask]:
        """Return tasks filtered by status, ordered by priority then due date."""
        return (
            self.db.query(ActionTask)
            .filter(ActionTask.status == status)
            .order_by(ActionTask.due_date.asc().nullslast(), ActionTask.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_assignee(self, assignee_id: str) -> List[ActionTask]:
        """Return all non-cancelled tasks assigned to the given user."""
        return (
            self.db.query(ActionTask)
            .filter(
                ActionTask.assignee_id == assignee_id,
                ActionTask.status != TaskStatus.CANCELLED,
            )
            .order_by(ActionTask.due_date.asc().nullslast(), ActionTask.created_at.desc())
            .all()
        )

    def get_by_region(self, region_id: str) -> List[ActionTask]:
        """Return all non-cancelled tasks for the given region."""
        return (
            self.db.query(ActionTask)
            .filter(
                ActionTask.region_id == region_id,
                ActionTask.status != TaskStatus.CANCELLED,
            )
            .order_by(ActionTask.created_at.desc())
            .all()
        )

    def get_pending_overdue(self) -> List[ActionTask]:
        """Return pending tasks whose due_date is in the past."""
        today = date.today()
        return (
            self.db.query(ActionTask)
            .filter(
                ActionTask.status == TaskStatus.PENDING,
                ActionTask.due_date < today,
                ActionTask.due_date.isnot(None),
            )
            .order_by(ActionTask.due_date.asc())
            .all()
        )

    def complete_task(self, task_id: str, notes: str) -> Optional[ActionTask]:
        """Mark a task as completed, recording the completion time and notes."""
        task = self.get(task_id)
        if task is None:
            return None
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now(timezone.utc)
        task.result_notes = notes
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_stats(self) -> Dict:
        """Return a count summary grouped by status plus overdue count.

        Returns:
            {total, pending, in_progress, completed, overdue}
        """
        today = date.today()
        total = self.db.query(ActionTask).count()
        pending = (
            self.db.query(ActionTask)
            .filter(ActionTask.status == TaskStatus.PENDING)
            .count()
        )
        in_progress = (
            self.db.query(ActionTask)
            .filter(ActionTask.status == TaskStatus.IN_PROGRESS)
            .count()
        )
        completed = (
            self.db.query(ActionTask)
            .filter(ActionTask.status == TaskStatus.COMPLETED)
            .count()
        )
        overdue = (
            self.db.query(ActionTask)
            .filter(
                ActionTask.status == TaskStatus.PENDING,
                ActionTask.due_date < today,
                ActionTask.due_date.isnot(None),
            )
            .count()
        )
        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "overdue": overdue,
        }
