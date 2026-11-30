"""Endpoints REST para la base de conocimiento."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.knowledge import (
    KnowledgeCreate,
    KnowledgeExportRequest,
    KnowledgeRead,
    KnowledgeUpdate,
)
from app.services import export_service, knowledge_service
from app.services.knowledge_service import KnowledgeFilters

router = APIRouter(prefix="/api/knowledge", tags=["conocimiento"])


@router.get("", response_model=list[KnowledgeRead])
def list_knowledge(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    process_id: int | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    filters = KnowledgeFilters(q=q, category=category, process_id=process_id, status=status_filter)
    return knowledge_service.list_knowledge(db, filters)


@router.post("", response_model=KnowledgeRead, status_code=status.HTTP_201_CREATED)
def create_knowledge(data: KnowledgeCreate, db: Session = Depends(get_db)):
    return knowledge_service.create_knowledge(db, data)


@router.get("/{entry_id}", response_model=KnowledgeRead)
def get_knowledge(entry_id: int, db: Session = Depends(get_db)):
    return knowledge_service.get_knowledge(db, entry_id)


@router.put("/{entry_id}", response_model=KnowledgeRead)
def update_knowledge(entry_id: int, data: KnowledgeUpdate, db: Session = Depends(get_db)):
    return knowledge_service.update_knowledge(db, entry_id, data)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_knowledge(entry_id: int, db: Session = Depends(get_db)):
    knowledge_service.delete_knowledge(db, entry_id)


@router.post("/{entry_id}/publish", response_model=KnowledgeRead)
def publish_knowledge(entry_id: int, db: Session = Depends(get_db)):
    return knowledge_service.publish(db, entry_id)


@router.post("/export")
def export_knowledge(
    data: KnowledgeExportRequest,
    fmt: str = Query(default="json", alias="format"),
    db: Session = Depends(get_db),
):
    entries = knowledge_service.list_knowledge(db)
    if data.ids:
        wanted = set(data.ids)
        entries = [e for e in entries if e.id in wanted]
    result = export_service.export_knowledge(entries, fmt)
    return Response(
        content=result.content,
        media_type=result.media_type,
        headers={"Content-Disposition": f'attachment; filename="{result.filename}"'},
    )
