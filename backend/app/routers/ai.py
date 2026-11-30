"""Endpoints del asistente de IA.

El asistente estructura un proceso a partir de texto libre y lo guarda en
estado 'pendiente de validacion' para revision humana.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.process import ProcessRead
from app.services import ai_service, process_service

router = APIRouter(prefix="/api/ai", tags=["asistente-ia"])


class AiStatus(BaseModel):
    enabled: bool
    model: str | None = None


class StructureRequest(BaseModel):
    description: str = Field(min_length=1)


class CreateFromTextRequest(BaseModel):
    description: str = Field(min_length=1)


@router.get("/status", response_model=AiStatus)
def ai_status():
    """Indica si la IA esta configurada (sin exponer la clave)."""
    return AiStatus(
        enabled=settings.ai_enabled,
        model=settings.gemini_model if settings.ai_enabled else None,
    )


@router.post("/structure")
def structure_process(data: StructureRequest):
    """Devuelve una propuesta estructurada del proceso (sin guardar)."""
    return ai_service.structure_process(data.description)


@router.post("/create-process", response_model=ProcessRead, status_code=201)
def create_process_from_text(data: CreateFromTextRequest, db: Session = Depends(get_db)):
    """Estructura el texto con IA y guarda el proceso (pendiente de validacion)."""
    structure = ai_service.structure_process(data.description)
    return process_service.create_from_ai_structure(db, structure)
