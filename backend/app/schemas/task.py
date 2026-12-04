"""Esquemas Pydantic para Tareas del panel diario."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.models.enums import TaskPriority, TaskStatus
from app.schemas.common import ORMModel


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    notes: str | None = None
    due_date: date | None = None
    priority: TaskPriority = TaskPriority.MEDIA
    status: TaskStatus = TaskStatus.PENDIENTE
    process_id: int | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    notes: str | None = None
    due_date: date | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    process_id: int | None = None


class TaskRead(ORMModel):
    id: int
    title: str
    notes: str | None
    due_date: date | None
    priority: str
    status: str
    completed_at: datetime | None
    process_id: int | None
    created_at: datetime
    updated_at: datetime
