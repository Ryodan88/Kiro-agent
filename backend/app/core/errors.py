"""Excepciones de dominio y manejadores de errores HTTP.

Las excepciones de dominio desacoplan la logica de negocio del transporte HTTP:
los servicios lanzan estas excepciones y los manejadores registrados en la app
las traducen a respuestas JSON consistentes.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class DomainError(Exception):
    """Error base de dominio.

    Attributes:
        message: Mensaje legible para el cliente.
        code: Codigo corto estable para identificar el tipo de error.
        status_code: Codigo HTTP sugerido para la respuesta.
    """

    status_code: int = 400
    code: str = "domain_error"

    def __init__(self, message: str, *, code: str | None = None, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code


class NotFoundError(DomainError):
    """La entidad solicitada no existe."""

    status_code = 404
    code = "not_found"


class ConflictError(DomainError):
    """La operacion entra en conflicto con el estado actual (ej. unicidad)."""

    status_code = 409
    code = "conflict"


class ValidationError(DomainError):
    """Una regla de negocio de validacion no se cumple."""

    status_code = 422
    code = "validation_error"


def register_error_handlers(app: FastAPI) -> None:
    """Registra los manejadores de excepciones de dominio en la app."""

    @app.exception_handler(DomainError)
    async def _handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "code": exc.code},
        )
