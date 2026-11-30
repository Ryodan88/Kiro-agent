"""Esquemas Pydantic para la base de conocimiento."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import KnowledgeStatus
from app.schemas.common import ORMModel


class KnowledgeStepIn(BaseModel):
    order_index: int = 0
    text: str = Field(min_length=1)


class KnowledgeStepRead(ORMModel):
    id: int
    order_index: int
    text: str


class KnowledgeBase(BaseModel):
    title: str = Field(min_length=1, max_length=250)
    category: str | None = Field(default=None, max_length=150)
    process_id: int | None = None
    topic_question: str | None = None
    answer_explanation: str | None = None
    info_responsible: str | None = Field(default=None, max_length=200)
    document_id: int | None = None
    review_date: datetime | None = None
    pending_confirmation: bool = False
    observations: str | None = None


class KnowledgeCreate(KnowledgeBase):
    steps: list[KnowledgeStepIn] = []


class KnowledgeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=250)
    category: str | None = Field(default=None, max_length=150)
    process_id: int | None = None
    topic_question: str | None = None
    answer_explanation: str | None = None
    info_responsible: str | None = Field(default=None, max_length=200)
    document_id: int | None = None
    review_date: datetime | None = None
    status: KnowledgeStatus | None = None
    pending_confirmation: bool | None = None
    observations: str | None = None
    steps: list[KnowledgeStepIn] | None = None


class KnowledgeRead(ORMModel):
    id: int
    process_id: int | None
    title: str
    category: str | None
    topic_question: str | None
    answer_explanation: str | None
    info_responsible: str | None
    document_id: int | None
    review_date: datetime | None
    status: str
    pending_confirmation: bool
    observations: str | None
    steps: list[KnowledgeStepRead]
    created_at: datetime
    updated_at: datetime


class KnowledgeExportRequest(BaseModel):
    """Ids de los contenidos a exportar (vacio = todos)."""

    ids: list[int] = []
