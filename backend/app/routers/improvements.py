"""Endpoints REST para Oportunidades de mejora."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.improvement import ImprovementCreate, ImprovementRead, ImprovementUpdate
from app.services import improvement_service
from app.services.improvement_service import ImprovementFilters

router = APIRouter(tags=["mejoras"])


@router.get("/api/processes/{process_id}/improvements", response_model=list[ImprovementRead])
def list_improvements(
    process_id: int,
    priority: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    filters = ImprovementFilters(priority=priority, status=status_filter)
    return improvement_service.list_improvements(db, process_id, filters)


@router.post(
    "/api/processes/{process_id}/improvements",
    response_model=ImprovementRead,
    status_code=status.HTTP_201_CREATED,
)
def create_improvement(process_id: int, data: ImprovementCreate, db: Session = Depends(get_db)):
    return improvement_service.create_improvement(db, process_id, data)


@router.put("/api/improvements/{improvement_id}", response_model=ImprovementRead)
def update_improvement(
    improvement_id: int, data: ImprovementUpdate, db: Session = Depends(get_db)
):
    return improvement_service.update_improvement(db, improvement_id, data)


@router.delete("/api/improvements/{improvement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_improvement(improvement_id: int, db: Session = Depends(get_db)):
    improvement_service.delete_improvement(db, improvement_id)
