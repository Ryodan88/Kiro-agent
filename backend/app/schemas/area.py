"""Esquemas Pydantic para Area."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class AreaBase(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None


class AreaCreate(AreaBase):
    pass


class AreaUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None


class AreaRead(ORMModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
