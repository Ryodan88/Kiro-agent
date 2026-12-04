"""Logica de negocio para Notas rápidas del panel diario."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.note import Note
from app.schemas.note import NoteCreate, NoteUpdate


def list_notes(db: Session) -> list[Note]:
    # Más recientes primero.
    stmt = select(Note).order_by(Note.updated_at.desc(), Note.id.desc())
    return list(db.scalars(stmt))


def get_note(db: Session, note_id: int) -> Note:
    item = db.get(Note, note_id)
    if item is None:
        raise NotFoundError(f"No existe la nota con id {note_id}")
    return item


def create_note(db: Session, data: NoteCreate) -> Note:
    item = Note(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_note(db: Session, note_id: int, data: NoteUpdate) -> Note:
    item = get_note(db, note_id)
    changes = data.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


def delete_note(db: Session, note_id: int) -> None:
    item = get_note(db, note_id)
    db.delete(item)
    db.commit()
