"""Configuracion de la base de datos y sesiones de SQLAlchemy.

Define el engine, la fabrica de sesiones, la clase Base declarativa y la
dependencia ``get_db`` usada por FastAPI. El codigo es neutral respecto al
motor para facilitar una futura migracion de SQLite a PostgreSQL.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Clase base declarativa para todos los modelos ORM."""


def _engine_kwargs() -> dict:
    """Argumentos del engine especificos del motor.

    SQLite requiere ``check_same_thread=False`` al usarse con un servidor
    multihilo como Uvicorn. Para otros motores no se aplica.
    """
    if settings.is_sqlite:
        return {"connect_args": {"check_same_thread": False}}
    return {}


engine = create_engine(settings.database_url, pool_pre_ping=True, **_engine_kwargs())

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Dependencia de FastAPI que entrega una sesion y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
