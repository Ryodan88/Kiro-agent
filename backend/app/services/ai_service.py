"""Integracion con IA (Google Gemini) para estructurar procesos.

Esta es la unica parte de la aplicacion que usa internet y envia datos a un
servicio externo (Google). Solo se activa si hay una clave de API configurada
(variable de entorno GEMINI_API_KEY). La IA *propone* una estructura; el proceso
se guarda siempre en estado 'pendiente de validacion' para revision humana.
"""

from __future__ import annotations

import json

from app.core.config import settings
from app.core.errors import DomainError, ValidationError

# Valores de enumeracion validos que la IA debe respetar.
_ACTIVITY_TYPES = [
    "manual",
    "automatizada",
    "revision",
    "aprobacion",
    "comunicacion",
    "decision",
    "espera",
]
_PROBLEM_CATEGORIES = [
    "redundancia",
    "proceso_manual",
    "demora",
    "cuello_de_botella",
    "duplicidad",
    "falta_estandarizacion",
    "comunicacion",
    "informacion_dispersa",
    "falta_documentacion",
    "digitalizacion",
    "otros",
]

# Esquema JSON que la IA debe devolver (se pasa a Gemini como response_schema).
_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "category": {"type": "string"},
        "description": {"type": "string"},
        "objective": {"type": "string"},
        "main_responsible": {"type": "string"},
        "frequency": {"type": "string"},
        "trigger_event": {"type": "string"},
        "expected_result": {"type": "string"},
        "activities": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "type": {"type": "string", "enum": _ACTIVITY_TYPES},
                    "responsible_role": {"type": "string"},
                },
                "required": ["name", "type"],
            },
        },
        "decisions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "outcomes": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "result_description": {"type": "string"},
                            },
                            "required": ["label"],
                        },
                    },
                },
                "required": ["question"],
            },
        },
        "problems": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": _PROBLEM_CATEGORIES},
                    "description": {"type": "string"},
                },
                "required": ["description"],
            },
        },
    },
    "required": ["name", "activities"],
}

_SYSTEM_INSTRUCTION = (
    "Eres un analista de procesos de negocio. A partir de la descripcion en "
    "lenguaje natural de un proceso organizacional, devuelve UNICAMENTE un JSON "
    "que estructure el proceso segun el esquema indicado. Reglas: responde en "
    "espanol; ordena las actividades segun ocurren; usa el tipo 'decision' para "
    "pasos donde el flujo se bifurca y agrega la decision correspondiente con "
    "sus resultados (por ejemplo 'Si' y 'No'); NO inventes politicas, cifras ni "
    "procedimientos que el usuario no haya mencionado; si un dato no se menciona, "
    "omite ese campo en lugar de inventarlo."
)


def structure_process(description: str) -> dict:
    """Pide a Gemini estructurar un proceso a partir de texto libre.

    Devuelve un diccionario con la estructura propuesta. Lanza DomainError si la
    IA no esta configurada o si ocurre un error en la llamada.
    """
    if not settings.ai_enabled:
        raise DomainError(
            "La funcion de IA no esta configurada. Define GEMINI_API_KEY en el "
            "archivo .env del backend para habilitarla.",
            code="ai_disabled",
            status_code=503,
        )
    if not description or not description.strip():
        raise ValidationError("Describe el proceso para que la IA pueda estructurarlo.")

    # Importacion local: el SDK solo se necesita cuando la IA esta activa.
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=description.strip(),
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=_RESPONSE_SCHEMA,
                temperature=0.2,
            ),
        )
    except Exception as exc:  # noqa: BLE001 - se traduce a error de dominio
        message = str(exc)
        # Caso frecuente: el modelo configurado ya no existe o no esta disponible.
        if "404" in message or "not found" in message.lower():
            raise DomainError(
                f"El modelo de IA '{settings.gemini_model}' no esta disponible. "
                "Actualiza la variable GEMINI_MODEL en el archivo .env del backend "
                "a un modelo valido (por ejemplo, gemini-3.5-flash) y reinicialo.",
                code="ai_model_not_found",
                status_code=502,
            ) from exc
        raise DomainError(
            f"No se pudo contactar al servicio de IA: {message}",
            code="ai_error",
            status_code=502,
        ) from exc

    text = (response.text or "").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DomainError(
            "La IA devolvio una respuesta que no se pudo interpretar.",
            code="ai_parse_error",
            status_code=502,
        ) from exc

    return _sanitize(data)


def _sanitize(data: dict) -> dict:
    """Valida y limpia la estructura devuelta por la IA."""
    if not isinstance(data, dict) or not data.get("name"):
        raise DomainError(
            "La IA no logro identificar un proceso en el texto.",
            code="ai_empty",
            status_code=422,
        )

    def clean_activities(items) -> list[dict]:
        result = []
        for it in items or []:
            if not isinstance(it, dict) or not it.get("name"):
                continue
            a_type = it.get("type")
            if a_type not in _ACTIVITY_TYPES:
                a_type = "manual"
            result.append(
                {
                    "name": str(it["name"])[:200],
                    "description": it.get("description"),
                    "type": a_type,
                    "responsible_role": it.get("responsible_role"),
                }
            )
        return result

    def clean_decisions(items) -> list[dict]:
        result = []
        for it in items or []:
            if not isinstance(it, dict) or not it.get("question"):
                continue
            outcomes = [
                {
                    "label": str(o["label"])[:100],
                    "result_description": o.get("result_description"),
                }
                for o in (it.get("outcomes") or [])
                if isinstance(o, dict) and o.get("label")
            ]
            result.append({"question": str(it["question"])[:300], "outcomes": outcomes})
        return result

    def clean_problems(items) -> list[dict]:
        result = []
        for it in items or []:
            if not isinstance(it, dict) or not it.get("description"):
                continue
            cat = it.get("category")
            if cat not in _PROBLEM_CATEGORIES:
                cat = "otros"
            result.append({"category": cat, "description": str(it["description"])})
        return result

    return {
        "name": str(data["name"])[:200],
        "category": data.get("category"),
        "description": data.get("description"),
        "objective": data.get("objective"),
        "main_responsible": data.get("main_responsible"),
        "frequency": data.get("frequency"),
        "trigger_event": data.get("trigger_event"),
        "expected_result": data.get("expected_result"),
        "activities": clean_activities(data.get("activities")),
        "decisions": clean_decisions(data.get("decisions")),
        "problems": clean_problems(data.get("problems")),
    }
