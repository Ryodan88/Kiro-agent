"""Esquemas Pydantic para Decisiones y sus resultados."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class DecisionOutcomeBase(BaseModel):
    label: str = Field(min_length=1, max_length=100)
    result_description: str | None = None
    next_activity_id: int | None = None


class DecisionOutcomeRead(ORMModel):
    id: int
    decision_id: int
    label: str
    result_description: str | None
    next_activity_id: int | None


class DecisionBase(BaseModel):
    question: str = Field(min_length=1, max_length=300)
    description: str | None = None


class DecisionCreate(DecisionBase):
    outcomes: list[DecisionOutcomeBase] = []


class DecisionUpdate(BaseModel):
    question: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    outcomes: list[DecisionOutcomeBase] | None = None


class DecisionRead(ORMModel):
    id: int
    process_id: int
    question: str
    description: str | None
    outcomes: list[DecisionOutcomeRead]
    created_at: datetime
    updated_at: datetime
