"""Esquemas Pydantic para el flujograma (diagrama, nodos y conexiones)."""

from pydantic import BaseModel, Field

from app.models.enums import DiagramNodeType


class DiagramNodeIn(BaseModel):
    node_key: str = Field(min_length=1, max_length=100)
    type: DiagramNodeType
    label: str | None = Field(default=None, max_length=300)
    pos_x: float = 0.0
    pos_y: float = 0.0
    activity_id: int | None = None
    decision_id: int | None = None


class DiagramEdgeIn(BaseModel):
    source_key: str = Field(min_length=1, max_length=100)
    target_key: str = Field(min_length=1, max_length=100)
    label: str | None = Field(default=None, max_length=100)


class DiagramSave(BaseModel):
    """Estructura completa del diagrama que envia el editor para guardar."""

    layout_meta: str | None = None
    nodes: list[DiagramNodeIn]
    edges: list[DiagramEdgeIn]


class DiagramNodeOut(DiagramNodeIn):
    id: int


class DiagramEdgeOut(DiagramEdgeIn):
    id: int


class DiagramRead(BaseModel):
    process_id: int
    layout_meta: str | None
    nodes: list[DiagramNodeOut]
    edges: list[DiagramEdgeOut]
