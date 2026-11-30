"""Esquemas Pydantic para Oportunidades de mejora."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ImprovementPriority, ImprovementStatus
from app.schemas.common import ORMModel


class ImprovementBase(BaseModel):
    problem_statement: str = Field(min_length=1, max_length=300)
    description: str | None = None
    cause: str | None = None
    effect: str | None = None
    activity_id: int | None = None
    proposal: str | None = None
    expected_benefit: str | None = None
    priority: ImprovementPriority = ImprovementPriority.MEDIA
    status: ImprovementStatus = ImprovementStatus.IDENTIFICADO
    observations: str | None = None


class ImprovementCreate(ImprovementBase):
    pass


class ImprovementUpdate(BaseModel):
    problem_statement: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    cause: str | None = None
    effect: str | None = None
    activity_id: int | None = None
    proposal: str | None = None
    expected_benefit: str | None = None
    priority: ImprovementPriority | None = None
    status: ImprovementStatus | None = None
    observations: str | None = None


class ImprovementRead(ORMModel):
    id: int
    process_id: int
    problem_statement: str
    description: str | None
    cause: str | None
    effect: str | None
    activity_id: int | None
    proposal: str | None
    expected_benefit: str | None
    priority: str
    status: str
    observations: str | None
    created_at: datetime
    updated_at: datetime
