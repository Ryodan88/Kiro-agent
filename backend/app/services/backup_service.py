"""Respaldo y restauracion de la base de datos (SQLite).

Crea copias con marca de tiempo en el directorio de respaldos configurado y
permite restaurar desde una copia. Antes de restaurar, guarda una copia de
seguridad de la base actual para proteger frente a errores.
"""

from __future__ import annotations

import shutil
from datetime import UTC, datetime
from pathlib import Path

from app.core.config import settings
from app.core.errors import ConflictError, NotFoundError, ValidationError


def _db_path() -> Path:
    """Ruta del archivo SQLite a partir de la URL de la base de datos."""
    url = settings.database_url
    if not url.startswith("sqlite"):
        raise ConflictError(
            "El respaldo por copia de archivo solo esta disponible con SQLite."
        )
    # Formato esperado: sqlite:///./processhub.db  o  sqlite:////ruta/abs.db
    path_part = url.split("sqlite:///", 1)[-1]
    return Path(path_part).resolve()


def _backup_dir() -> Path:
    d = Path(settings.backup_dir).resolve()
    d.mkdir(parents=True, exist_ok=True)
    return d


def create_backup() -> dict:
    """Crea un respaldo de la base de datos actual."""
    db = _db_path()
    if not db.exists():
        raise NotFoundError("No existe la base de datos para respaldar.")
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    target = _backup_dir() / f"processhub-{stamp}.db"
    shutil.copy2(db, target)
    return {"filename": target.name, "size_bytes": target.stat().st_size}


def list_backups() -> list[dict]:
    """Lista los respaldos disponibles, del mas reciente al mas antiguo."""
    items = []
    for f in sorted(_backup_dir().glob("processhub-*.db"), reverse=True):
        stat = f.stat()
        items.append(
            {
                "filename": f.name,
                "size_bytes": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_mtime, UTC).isoformat(),
            }
        )
    return items


def restore_backup(filename: str) -> dict:
    """Restaura la base de datos desde un respaldo.

    Antes de sobrescribir, guarda la base actual como
    'pre-restore-<timestamp>.db' para poder revertir si algo sale mal.
    """
    # Evita rutas maliciosas: solo se permite un nombre de archivo simple.
    if "/" in filename or "\\" in filename or ".." in filename:
        raise ValidationError("Nombre de respaldo invalido.")
    source = _backup_dir() / filename
    if not source.exists():
        raise NotFoundError(f"No existe el respaldo '{filename}'.")

    db = _db_path()
    if db.exists():
        stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
        safety = _backup_dir() / f"pre-restore-{stamp}.db"
        shutil.copy2(db, safety)

    shutil.copy2(source, db)
    return {"restored_from": filename}
