"""Esquemas Pydantic para Actividades."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ActivityType
from app.schemas.common import ORMModel


class ActivityBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    order_index: int = 0
    responsible_role: str | None = Field(default=None, max_length=200)
    area: str | None = Field(default=None, max_length=150)
    type: ActivityType = ActivityType.MANUAL
    required_input: str | None = None
    generated_output: str | None = None
    system_used: str | None = Field(default=None, max_length=200)
    estimated_time: str | None = Field(default=None, max_length=100)
    observations: str | None = None
    decision_id: int | None = None


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    order_index: int | None = None
    responsible_role: str | None = Field(default=None, max_length=200)
    area: str | None = Field(default=None, max_length=150)
    type: ActivityType | None = None
    required_input: str | None = None
    generated_output: str | None = None
    system_used: str | None = Field(default=None, max_length=200)
    estimated_time: str | None = Field(default=None, max_length=100)
    observations: str | None = None
    decision_id: int | None = None


class ActivityRead(ORMModel):
    id: int
    process_id: int
    name: str
    description: str | None
    order_index: int
    responsible_role: str | None
    area: str | None
    type: str
    required_input: str | None
    generated_output: str | None
    system_used: str | None
    estimated_time: str | None
    observations: str | None
    decision_id: int | None
    created_at: datetime
    updated_at: datetime


class ReorderRequest(BaseModel):
    """Nuevo orden de actividades: lista de ids en el orden deseado."""

    activity_ids: list[int]
