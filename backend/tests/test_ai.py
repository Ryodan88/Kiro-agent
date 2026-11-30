"""Pruebas del asistente de IA.

No se llama al servicio real de Gemini: se verifica el estado deshabilitado y,
con una estructura simulada, que el proceso se crea correctamente en estado
'pendiente de validacion' con sus actividades, decisiones y problemas.
"""

from app.services import process_service


def test_ai_status_deshabilitado_por_defecto(client):
    r = client.get("/api/ai/status")
    assert r.status_code == 200
    assert r.json()["enabled"] is False


def test_structure_sin_clave_responde_503(client):
    r = client.post("/api/ai/structure", json={"description": "Un proceso cualquiera"})
    assert r.status_code == 503
    assert "ia" in r.json()["detail"].lower()


def test_crear_proceso_desde_estructura_simulada(db_session):
    # Simula lo que devolveria la IA y verifica la persistencia.
    structure = {
        "name": "Solicitud de vacaciones",
        "description": "Proceso de vacaciones.",
        "objective": "Aprobar vacaciones.",
        "activities": [
            {"name": "Completar solicitud", "type": "manual"},
            {"name": "Revisar y decidir", "type": "decision"},
            {"name": "Registrar aprobacion", "type": "aprobacion"},
        ],
        "decisions": [
            {
                "question": "¿Cumple los requisitos?",
                "outcomes": [
                    {"label": "Sí", "result_description": "Aprobar"},
                    {"label": "No", "result_description": "Rechazar"},
                ],
            }
        ],
        "problems": [{"category": "demora", "description": "Aprobaciones lentas"}],
    }
    process = process_service.create_from_ai_structure(db_session, structure)

    assert process.code.startswith("PRH-")
    assert process.status == "pendiente_validacion"
    assert "Generado por IA" in process.observations
    assert len(process.activities) == 3
    assert len(process.decisions) == 1
    assert len(process.decisions[0].outcomes) == 2
    assert len(process.problems) == 1
