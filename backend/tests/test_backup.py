"""Pruebas de respaldo y restauracion de la base de datos (Fase 6)."""

import sqlite3

import pytest

from app.core import config as config_module
from app.core.errors import ValidationError
from app.services import backup_service


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Configura una base SQLite temporal y un directorio de respaldos."""
    db_file = tmp_path / "data.db"
    backup_dir = tmp_path / "backups"
    # Crea una base con una marca de contenido.
    con = sqlite3.connect(db_file)
    con.execute("CREATE TABLE t (v TEXT)")
    con.execute("INSERT INTO t VALUES ('original')")
    con.commit()
    con.close()

    monkeypatch.setattr(config_module.settings, "database_url", f"sqlite:///{db_file}")
    monkeypatch.setattr(config_module.settings, "backup_dir", str(backup_dir))
    return db_file


def _read_value(db_file) -> str:
    con = sqlite3.connect(db_file)
    try:
        return con.execute("SELECT v FROM t").fetchone()[0]
    finally:
        con.close()


def test_crear_y_listar_respaldo(temp_db):
    result = backup_service.create_backup()
    assert result["filename"].endswith(".db")
    assert result["size_bytes"] > 0
    backups = backup_service.list_backups()
    assert len(backups) == 1
    assert backups[0]["filename"] == result["filename"]


def test_restaurar_respaldo(temp_db):
    # Respaldo del estado "original".
    backup = backup_service.create_backup()

    # Modifica la base.
    con = sqlite3.connect(temp_db)
    con.execute("UPDATE t SET v = 'modificado'")
    con.commit()
    con.close()
    assert _read_value(temp_db) == "modificado"

    # Restaura: debe volver a "original".
    backup_service.restore_backup(backup["filename"])
    assert _read_value(temp_db) == "original"


def test_restaurar_nombre_invalido(temp_db):
    with pytest.raises(ValidationError):
        backup_service.restore_backup("../escape.db")
