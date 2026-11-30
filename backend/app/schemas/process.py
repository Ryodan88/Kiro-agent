"""Esquemas Pydantic para Process.

Al crear un proceso solo el nombre es obligatorio: el resto de la ficha puede
completarse despues (guardado como borrador). El codigo y el estado se asignan
en el backend.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ProcessStatus
from app.schemas.common import ORMModel


class ProcessBase(BaseModel):
    """Campos editables de la ficha de un proceso."""

    name: str = Field(min_length=1, max_length=200)
    area_id: int | None = None
    category: str | None = Field(default=None, max_length=150)
    description: str | None = None
    objective: str | None = None
    main_responsible: str | None = Field(default=None, max_length=200)
    frequency: str | None = Field(default=None, max_length=100)

    # Contexto del proceso
    trigger_event: str | None = None
    prerequisites: str | None = None
    required_inputs: str | None = None
    systems: str | None = None
    expected_result: str | None = None
    target_user_area: str | None = Field(default=None, max_length=200)

    observations: str | None = None


class ProcessCreate(ProcessBase):
    """Datos para crear un proceso. Solo ``name`` es obligatorio."""


class ProcessUpdate(BaseModel):
    """Actualizacion parcial de la ficha; todos los campos son opcionales."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    area_id: int | None = None
    category: str | None = Field(default=None, max_length=150)
    description: str | None = None
    objective: str | None = None
    main_responsible: str | None = Field(default=None, max_length=200)
    frequency: str | None = Field(default=None, max_length=100)
    trigger_event: str | None = None
    prerequisites: str | None = None
    required_inputs: str | None = None
    systems: str | None = None
    expected_result: str | None = None
    target_user_area: str | None = Field(default=None, max_length=200)
    observations: str | None = None


class ProcessStatusUpdate(BaseModel):
    """Solicitud de cambio de estado de un proceso."""

    status: ProcessStatus
    observations: str | None = None


class ProcessVersionRead(ORMModel):
    """Representacion de salida de una version de proceso."""

    id: int
    version_number: int
    change_summary: str | None
    previous_status: str | None
    new_status: str | None
    observations: str | None
    created_at: datetime


class ProcessRead(ORMModel):
    """Representacion de salida de un proceso (resumen de ficha)."""

    id: int
    code: str
    name: str
    area_id: int | None
    category: str | None
    description: str | None
    objective: str | None
    main_responsible: str | None
    frequency: str | None
    status: str
    current_version: int
    trigger_event: str | None
    prerequisites: str | None
    required_inputs: str | None
    systems: str | None
    expected_result: str | None
    target_user_area: str | None
    observations: str | None
    created_at: datetime
    updated_at: datetime


class ProcessList(BaseModel):
    """Resultado paginado del listado de procesos."""

    items: list[ProcessRead]
    total: int
    offset: int
    limit: int
