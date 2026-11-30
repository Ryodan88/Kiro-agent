"""Endpoints REST para Decisiones."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.decision import DecisionCreate, DecisionRead, DecisionUpdate
from app.services import decision_service

router = APIRouter(tags=["decisiones"])


@router.get("/api/processes/{process_id}/decisions", response_model=list[DecisionRead])
def list_decisions(process_id: int, db: Session = Depends(get_db)):
    return decision_service.list_decisions(db, process_id)


@router.post(
    "/api/processes/{process_id}/decisions",
    response_model=DecisionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_decision(process_id: int, data: DecisionCreate, db: Session = Depends(get_db)):
    return decision_service.create_decision(db, process_id, data)


@router.put("/api/decisions/{decision_id}", response_model=DecisionRead)
def update_decision(decision_id: int, data: DecisionUpdate, db: Session = Depends(get_db)):
    return decision_service.update_decision(db, decision_id, data)


@router.delete("/api/decisions/{decision_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_decision(decision_id: int, db: Session = Depends(get_db)):
    decision_service.delete_decision(db, decision_id)
