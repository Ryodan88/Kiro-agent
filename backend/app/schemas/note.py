"""Esquemas Pydantic para Notas rápidas del panel diario."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class NoteBase(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str = Field(min_length=1)
    process_id: int | None = None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    process_id: int | None = None


class NoteRead(ORMModel):
    id: int
    title: str | None
    content: str
    process_id: int | None
    created_at: datetime
    updated_at: datetime
