"""Modelos del flujograma: diagrama, nodos y conexiones.

El grafo se almacena normalizado (nodos y aristas en tablas propias) en lugar
de un unico campo JSON, conservando la relacion entre cada nodo y su actividad
o decision de origen.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import DiagramNodeType

if TYPE_CHECKING:
    from app.models.process import Process


class ProcessDiagram(Base, TimestampMixin):
    """Flujograma asociado uno-a-uno con un proceso."""

    __tablename__ = "process_diagrams"

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), unique=True, index=True, nullable=False
    )
    # Metadatos de presentacion (viewport/zoom) serializados como texto JSON.
    layout_meta: Mapped[str | None] = mapped_column(Text, nullable=True)

    process: Mapped[Process] = relationship(back_populates="diagram")
    nodes: Mapped[list[DiagramNode]] = relationship(
        back_populates="diagram", cascade="all, delete-orphan"
    )
    edges: Mapped[list[DiagramEdge]] = relationship(
        back_populates="diagram", cascade="all, delete-orphan"
    )


class DiagramNode(Base, TimestampMixin):
    """Nodo del flujograma, opcionalmente ligado a una actividad o decision."""

    __tablename__ = "diagram_nodes"
    __table_args__ = (
        CheckConstraint(
            enum_check("type", DiagramNodeType.values()), name="ck_diagram_nodes_type"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    diagram_id: Mapped[int] = mapped_column(
        ForeignKey("process_diagrams.id"), index=True, nullable=False
    )
    # Identificador estable usado por React Flow en el frontend.
    node_key: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(30), nullable=False)
    label: Mapped[str | None] = mapped_column(String(300), nullable=True)
    pos_x: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    pos_y: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    activity_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id"), nullable=True
    )
    decision_id: Mapped[int | None] = mapped_column(
        ForeignKey("decisions.id"), nullable=True
    )

    diagram: Mapped[ProcessDiagram] = relationship(back_populates="nodes")


class DiagramEdge(Base, TimestampMixin):
    """Conexion entre dos nodos del flujograma."""

    __tablename__ = "diagram_edges"

    id: Mapped[int] = mapped_column(primary_key=True)
    diagram_id: Mapped[int] = mapped_column(
        ForeignKey("process_diagrams.id"), index=True, nullable=False
    )
    source_key: Mapped[str] = mapped_column(String(100), nullable=False)
    target_key: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str | None] = mapped_column(String(100), nullable=True)

    diagram: Mapped[ProcessDiagram] = relationship(back_populates="edges")
