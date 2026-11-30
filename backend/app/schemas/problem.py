"""Esquemas Pydantic para Problemas detectados."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ProblemCategory
from app.schemas.common import ORMModel


class ProblemBase(BaseModel):
    category: ProblemCategory = ProblemCategory.OTROS
    description: str = Field(min_length=1)
    activity_id: int | None = None


class ProblemCreate(ProblemBase):
    pass


class ProblemUpdate(BaseModel):
    category: ProblemCategory | None = None
    description: str | None = Field(default=None, min_length=1)
    activity_id: int | None = None


class ProblemRead(ORMModel):
    id: int
    process_id: int
    category: str
    description: str
    activity_id: int | None
    created_at: datetime
    updated_at: datetime
