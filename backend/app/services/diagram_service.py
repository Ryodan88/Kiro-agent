"""Logica de negocio para el flujograma de un proceso.

Permite guardar el diagrama (nodos, conexiones y posiciones) y generar uno
inicial automaticamente a partir de las actividades y decisiones ya registradas,
conservando la relacion entre cada nodo y su actividad/decision de origen.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.models.decision import Decision
from app.models.diagram import DiagramEdge, DiagramNode, ProcessDiagram
from app.models.enums import ActivityType, DiagramNodeType
from app.schemas.diagram import DiagramSave
from app.services import process_service

# Coordenadas base para el autolayout vertical.
_X = 250.0
_Y_START = 40.0
_Y_STEP = 120.0


def get_or_none(db: Session, process_id: int) -> ProcessDiagram | None:
    process_service.get_process(db, process_id)
    return db.scalar(
        select(ProcessDiagram).where(ProcessDiagram.process_id == process_id)
    )


def _clear(db: Session, diagram: ProcessDiagram) -> None:
    for node in list(diagram.nodes):
        db.delete(node)
    for edge in list(diagram.edges):
        db.delete(edge)
    db.flush()


def save_diagram(db: Session, process_id: int, data: DiagramSave) -> ProcessDiagram:
    """Guarda el diagrama completo reemplazando nodos y conexiones."""
    process_service.get_process(db, process_id)
    diagram = get_or_none(db, process_id)
    if diagram is None:
        diagram = ProcessDiagram(process_id=process_id)
        db.add(diagram)
        db.flush()
    else:
        _clear(db, diagram)

    diagram.layout_meta = data.layout_meta
    for node in data.nodes:
        db.add(
            DiagramNode(
                diagram_id=diagram.id,
                node_key=node.node_key,
                type=node.type.value,
                label=node.label,
                pos_x=node.pos_x,
                pos_y=node.pos_y,
                activity_id=node.activity_id,
                decision_id=node.decision_id,
            )
        )
    for edge in data.edges:
        db.add(
            DiagramEdge(
                diagram_id=diagram.id,
                source_key=edge.source_key,
                target_key=edge.target_key,
                label=edge.label,
            )
        )
    db.commit()
    db.refresh(diagram)
    return diagram


def generate_from_activities(db: Session, process_id: int) -> ProcessDiagram:
    """Construye un flujograma inicial desde las actividades y decisiones.

    Crea un nodo de inicio, un nodo por cada actividad (enlazado a su registro),
    nodos de decision con ramas etiquetadas segun sus resultados, y un nodo de
    fin. Reemplaza cualquier diagrama previo del proceso.
    """
    process_service.get_process(db, process_id)
    diagram = get_or_none(db, process_id)
    if diagram is None:
        diagram = ProcessDiagram(process_id=process_id)
        db.add(diagram)
        db.flush()
    else:
        _clear(db, diagram)

    activities = list(
        db.scalars(
            select(Activity)
            .where(Activity.process_id == process_id)
            .order_by(Activity.order_index, Activity.id)
        )
    )

    nodes: list[DiagramNode] = []
    edges: list[DiagramEdge] = []
    y = _Y_START

    # Nodo de inicio.
    start = DiagramNode(
        diagram_id=diagram.id, node_key="start", type=DiagramNodeType.INICIO.value,
        label="Inicio", pos_x=_X, pos_y=y,
    )
    nodes.append(start)
    y += _Y_STEP
    previous_key = "start"

    for act in activities:
        key = f"act-{act.id}"
        is_decision = act.type == ActivityType.DECISION.value
        node_type = (
            DiagramNodeType.DECISION.value if is_decision else DiagramNodeType.ACTIVIDAD.value
        )
        node = DiagramNode(
            diagram_id=diagram.id,
            node_key=key,
            type=node_type,
            label=act.name,
            pos_x=_X,
            pos_y=y,
            activity_id=act.id,
            decision_id=act.decision_id,
        )
        nodes.append(node)
        edges.append(
            DiagramEdge(diagram_id=diagram.id, source_key=previous_key, target_key=key)
        )

        # Si la actividad es una decision con resultados, agrega ramas etiquetadas.
        if is_decision and act.decision_id:
            decision = db.get(Decision, act.decision_id)
            if decision and decision.outcomes:
                branch_y = y
                for i, outcome in enumerate(decision.outcomes):
                    branch_key = f"dec-{decision.id}-out-{outcome.id}"
                    branch_y += _Y_STEP
                    nodes.append(
                        DiagramNode(
                            diagram_id=diagram.id,
                            node_key=branch_key,
                            type=DiagramNodeType.ACTIVIDAD.value,
                            label=outcome.result_description or outcome.label,
                            pos_x=_X + 200 * (i + 1),
                            pos_y=branch_y,
                        )
                    )
                    edges.append(
                        DiagramEdge(
                            diagram_id=diagram.id,
                            source_key=key,
                            target_key=branch_key,
                            label=outcome.label,
                        )
                    )

        previous_key = key
        y += _Y_STEP

    # Nodo de fin.
    end = DiagramNode(
        diagram_id=diagram.id, node_key="end", type=DiagramNodeType.FIN.value,
        label="Fin", pos_x=_X, pos_y=y,
    )
    nodes.append(end)
    edges.append(DiagramEdge(diagram_id=diagram.id, source_key=previous_key, target_key="end"))

    for n in nodes:
        db.add(n)
    for e in edges:
        db.add(e)
    db.commit()
    db.refresh(diagram)
    return diagram
