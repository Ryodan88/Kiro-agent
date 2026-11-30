"""Endpoints REST para el flujograma de un proceso."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.diagram import ProcessDiagram
from app.schemas.diagram import (
    DiagramEdgeOut,
    DiagramNodeOut,
    DiagramRead,
    DiagramSave,
)
from app.services import diagram_service

router = APIRouter(prefix="/api/processes/{process_id}/diagram", tags=["flujograma"])


def _to_read(process_id: int, diagram: ProcessDiagram | None) -> DiagramRead:
    if diagram is None:
        return DiagramRead(process_id=process_id, layout_meta=None, nodes=[], edges=[])
    return DiagramRead(
        process_id=process_id,
        layout_meta=diagram.layout_meta,
        nodes=[
            DiagramNodeOut(
                id=n.id,
                node_key=n.node_key,
                type=n.type,
                label=n.label,
                pos_x=n.pos_x,
                pos_y=n.pos_y,
                activity_id=n.activity_id,
                decision_id=n.decision_id,
            )
            for n in diagram.nodes
        ],
        edges=[
            DiagramEdgeOut(
                id=e.id, source_key=e.source_key, target_key=e.target_key, label=e.label
            )
            for e in diagram.edges
        ],
    )


@router.get("", response_model=DiagramRead)
def get_diagram(process_id: int, db: Session = Depends(get_db)):
    diagram = diagram_service.get_or_none(db, process_id)
    return _to_read(process_id, diagram)


@router.put("", response_model=DiagramRead)
def save_diagram(process_id: int, data: DiagramSave, db: Session = Depends(get_db)):
    diagram = diagram_service.save_diagram(db, process_id, data)
    return _to_read(process_id, diagram)


@router.post("/generate", response_model=DiagramRead)
def generate_diagram(process_id: int, db: Session = Depends(get_db)):
    diagram = diagram_service.generate_from_activities(db, process_id)
    return _to_read(process_id, diagram)
