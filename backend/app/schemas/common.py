"""Esquemas Pydantic compartidos."""

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Base para esquemas de salida que leen desde objetos ORM."""

    model_config = ConfigDict(from_attributes=True)
