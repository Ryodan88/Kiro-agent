"""Endpoints REST para Procesos."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.process import (
    ProcessCreate,
    ProcessList,
    ProcessRead,
    ProcessStatusUpdate,
    ProcessUpdate,
    ProcessVersionRead,
)
from app.services import process_service
from app.services.process_service import ProcessFilters

router = APIRouter(prefix="/api/processes", tags=["procesos"])


@router.get("", response_model=ProcessList)
def list_processes(
    q: str | None = Query(default=None, description="Busqueda por nombre o codigo"),
    area_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    responsible: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    filters = ProcessFilters(
        q=q, area_id=area_id, status=status_filter, responsible=responsible
    )
    items, total = process_service.list_processes(db, filters, offset=offset, limit=limit)
    return ProcessList(items=items, total=total, offset=offset, limit=limit)


@router.post("", response_model=ProcessRead, status_code=status.HTTP_201_CREATED)
def create_process(data: ProcessCreate, db: Session = Depends(get_db)):
    return process_service.create_process(db, data)


@router.get("/{process_id}", response_model=ProcessRead)
def get_process(process_id: int, db: Session = Depends(get_db)):
    return process_service.get_process(db, process_id)


@router.put("/{process_id}", response_model=ProcessRead)
def update_process(process_id: int, data: ProcessUpdate, db: Session = Depends(get_db)):
    return process_service.update_process(db, process_id, data)


@router.delete("/{process_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_process(process_id: int, db: Session = Depends(get_db)):
    process_service.delete_process(db, process_id)


@router.post("/{process_id}/status", response_model=ProcessRead)
def change_status(process_id: int, data: ProcessStatusUpdate, db: Session = Depends(get_db)):
    return process_service.change_status(
        db, process_id, data.status, observations=data.observations
    )


@router.post("/{process_id}/duplicate", response_model=ProcessRead, status_code=201)
def duplicate_process(process_id: int, db: Session = Depends(get_db)):
    return process_service.duplicate_process(db, process_id)


@router.get("/{process_id}/versions", response_model=list[ProcessVersionRead])
def list_versions(process_id: int, db: Session = Depends(get_db)):
    process = process_service.get_process(db, process_id)
    return sorted(process.versions, key=lambda v: v.version_number, reverse=True)
