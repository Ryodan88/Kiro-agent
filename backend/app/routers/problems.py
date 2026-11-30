"""Endpoints REST para Problemas detectados."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.problem import ProblemCreate, ProblemRead, ProblemUpdate
from app.services import problem_service

router = APIRouter(tags=["problemas"])


@router.get("/api/processes/{process_id}/problems", response_model=list[ProblemRead])
def list_problems(process_id: int, db: Session = Depends(get_db)):
    return problem_service.list_problems(db, process_id)


@router.post(
    "/api/processes/{process_id}/problems",
    response_model=ProblemRead,
    status_code=status.HTTP_201_CREATED,
)
def create_problem(process_id: int, data: ProblemCreate, db: Session = Depends(get_db)):
    return problem_service.create_problem(db, process_id, data)


@router.put("/api/problems/{problem_id}", response_model=ProblemRead)
def update_problem(problem_id: int, data: ProblemUpdate, db: Session = Depends(get_db)):
    return problem_service.update_problem(db, problem_id, data)


@router.delete("/api/problems/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(problem_id: int, db: Session = Depends(get_db)):
    problem_service.delete_problem(db, problem_id)
