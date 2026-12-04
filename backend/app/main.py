"""Punto de entrada de la API de ProcessHub.

Crea la aplicacion FastAPI, configura CORS, registra los manejadores de
errores de dominio y expone un endpoint de salud. Los routers de dominio se
montaran en fases posteriores.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.errors import register_error_handlers
from app.routers import (
    activities,
    ai,
    areas,
    backup,
    decisions,
    diagram,
    improvements,
    knowledge,
    metrics,
    notes,
    problems,
    processes,
    tasks,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.app_name} API",
        version="0.1.0",
        description=(
            "API de ProcessHub: levantamiento, modelamiento y gestion de "
            "procesos organizacionales."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)

    app.include_router(areas.router)
    app.include_router(processes.router)
    app.include_router(metrics.router)
    app.include_router(activities.router)
    app.include_router(decisions.router)
    app.include_router(problems.router)
    app.include_router(improvements.router)
    app.include_router(diagram.router)
    app.include_router(knowledge.router)
    app.include_router(backup.router)
    app.include_router(ai.router)
    app.include_router(tasks.router)
    app.include_router(notes.router)

    @app.get("/health", tags=["sistema"])
    def health() -> dict:
        """Verifica que la API esta en funcionamiento."""
        return {"status": "ok", "app": settings.app_name, "environment": settings.environment}

    return app


app = create_app()
