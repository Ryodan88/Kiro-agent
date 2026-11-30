"""Fixtures de pruebas: base de datos SQLite temporal y sesion aislada.

Cada prueba corre contra un archivo SQLite temporal recreado desde el esquema
de los modelos, de modo que las pruebas son independientes y reproducibles.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

import app.models  # noqa: F401  (registra los modelos en Base.metadata)
from app.core.database import Base, get_db
from app.main import app


def _make_engine(db_file):
    engine = create_engine(
        f"sqlite:///{db_file}", connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "connect")
    def _fk_pragma(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    return engine


@pytest.fixture
def client(tmp_path):
    """Cliente HTTP de pruebas con una base SQLite temporal inyectada."""
    engine = _make_engine(tmp_path / "api.db")
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


@pytest.fixture
def db_session(tmp_path):
    engine = _make_engine(tmp_path / "test.db")
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
