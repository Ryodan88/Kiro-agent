"""Logica de negocio para Problemas detectados."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.problem import Problem
from app.schemas.problem import ProblemCreate, ProblemUpdate
from app.services import process_service


def list_problems(db: Session, process_id: int) -> list[Problem]:
    process_service.get_process(db, process_id)
    return list(
        db.scalars(select(Problem).where(Problem.process_id == process_id).order_by(Problem.id))
    )


def get_problem(db: Session, problem_id: int) -> Problem:
    problem = db.get(Problem, problem_id)
    if problem is None:
        raise NotFoundError(f"No existe el problema con id {problem_id}")
    return problem


def create_problem(db: Session, process_id: int, data: ProblemCreate) -> Problem:
    process_service.get_process(db, process_id)
    payload = data.model_dump()
    payload["category"] = payload["category"].value
    problem = Problem(process_id=process_id, **payload)
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


def update_problem(db: Session, problem_id: int, data: ProblemUpdate) -> Problem:
    problem = get_problem(db, problem_id)
    changes = data.model_dump(exclude_unset=True)
    if "category" in changes and changes["category"] is not None:
        changes["category"] = changes["category"].value
    for field, value in changes.items():
        setattr(problem, field, value)
    db.commit()
    db.refresh(problem)
    return problem


def delete_problem(db: Session, problem_id: int) -> None:
    problem = get_problem(db, problem_id)
    db.delete(problem)
    db.commit()
