"""Logica de negocio para Decisiones y sus resultados."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.decision import Decision, DecisionOutcome
from app.schemas.decision import DecisionCreate, DecisionUpdate
from app.services import process_service


def list_decisions(db: Session, process_id: int) -> list[Decision]:
    process_service.get_process(db, process_id)
    return list(
        db.scalars(select(Decision).where(Decision.process_id == process_id).order_by(Decision.id))
    )


def get_decision(db: Session, decision_id: int) -> Decision:
    decision = db.get(Decision, decision_id)
    if decision is None:
        raise NotFoundError(f"No existe la decision con id {decision_id}")
    return decision


def create_decision(db: Session, process_id: int, data: DecisionCreate) -> Decision:
    process_service.get_process(db, process_id)
    decision = Decision(
        process_id=process_id, question=data.question, description=data.description
    )
    db.add(decision)
    db.flush()
    for outcome in data.outcomes:
        db.add(DecisionOutcome(decision_id=decision.id, **outcome.model_dump()))
    db.commit()
    db.refresh(decision)
    return decision


def update_decision(db: Session, decision_id: int, data: DecisionUpdate) -> Decision:
    decision = get_decision(db, decision_id)
    changes = data.model_dump(exclude_unset=True)
    outcomes = changes.pop("outcomes", None)
    for field, value in changes.items():
        setattr(decision, field, value)
    # Si se envian resultados, se reemplazan por completo.
    if outcomes is not None:
        for existing in list(decision.outcomes):
            db.delete(existing)
        db.flush()
        for outcome in outcomes:
            db.add(DecisionOutcome(decision_id=decision.id, **outcome))
    db.commit()
    db.refresh(decision)
    return decision


def delete_decision(db: Session, decision_id: int) -> None:
    decision = get_decision(db, decision_id)
    db.delete(decision)
    db.commit()
