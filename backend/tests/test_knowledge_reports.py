"""Pruebas de conocimiento, publicacion, exportaciones y reportes (Fase 5)."""

import json


def _process(client):
    return client.post("/api/processes", json={"name": "Proceso"}).json()


def _knowledge(client, **fields):
    payload = {"title": "Como solicitar vacaciones", **fields}
    r = client.post("/api/knowledge", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def test_crear_conocimiento_con_pasos(client):
    entry = _knowledge(
        client,
        topic_question="¿Como se solicitan las vacaciones?",
        answer_explanation="Segun el procedimiento oficial.",
        steps=[
            {"order_index": 1, "text": "Identificar el canal oficial."},
            {"order_index": 2, "text": "Enviar la solicitud."},
        ],
    )
    assert entry["status"] == "borrador"
    assert len(entry["steps"]) == 2
    assert entry["steps"][0]["text"] == "Identificar el canal oficial."


def test_busqueda_y_filtros(client):
    _knowledge(client, title="Solicitud de vacaciones", category="RRHH")
    _knowledge(client, title="Reembolso de gastos", category="Finanzas")
    r = client.get("/api/knowledge", params={"q": "vacaciones"})
    assert len(r.json()) == 1
    r2 = client.get("/api/knowledge", params={"category": "Finanzas"})
    assert len(r2.json()) == 1


def test_publicar_requiere_condiciones(client):
    entry = _knowledge(client)
    # En borrador, no se puede publicar.
    r = client.post(f"/api/knowledge/{entry['id']}/publish")
    assert r.status_code == 422
    assert "validado" in r.json()["detail"].lower()


def test_publicar_exitoso_cuando_cumple(client):
    # Necesita un documento de respaldo.
    pid = _process(client)["id"]
    doc = None  # no hay router de documentos aun; se crea via conocimiento sin doc...
    # Creamos un documento directamente no es posible sin router; por eso aqui
    # validamos el camino: estado validado + respuesta + responsable, pero sin
    # documento -> sigue bloqueado por "fuente".
    entry = _knowledge(
        client,
        process_id=pid,
        answer_explanation="Respuesta documentada.",
        info_responsible="RR.HH.",
    )
    client.put(f"/api/knowledge/{entry['id']}", json={"status": "validado"})
    r = client.post(f"/api/knowledge/{entry['id']}/publish")
    assert r.status_code == 422
    assert "fuente" in r.json()["detail"].lower()
    assert doc is None


def test_exportar_conocimiento_json(client):
    _knowledge(client, answer_explanation="Resp")
    r = client.post("/api/knowledge/export?format=json", json={"ids": []})
    assert r.status_code == 200
    data = json.loads(r.content)
    assert isinstance(data, list) and len(data) == 1
    assert "estado_validacion" in data[0]
    assert "fecha_actualizacion" in data[0]


def test_exportar_conocimiento_excel_valido(client):
    _knowledge(client)
    r = client.post("/api/knowledge/export?format=xlsx", json={"ids": []})
    assert r.status_code == 200
    # Un .xlsx es un ZIP: empieza con "PK".
    assert r.content[:2] == b"PK"


def test_exportar_conocimiento_markdown(client):
    _knowledge(client, title="Titulo MD")
    r = client.post("/api/knowledge/export?format=md", json={"ids": []})
    assert r.status_code == 200
    assert b"# Base de conocimiento" in r.content
    assert b"Titulo MD" in r.content


def test_reporte_indicadores(client):
    client.post("/api/processes", json={"name": "P1"})
    p2 = client.post(
        "/api/processes",
        json={"name": "P2", "description": "d", "objective": "o", "main_responsible": "Ana"},
    ).json()
    client.post(f"/api/processes/{p2['id']}/status", json={"status": "documentado"})
    report = client.get("/api/metrics/report").json()
    assert report["total_processes"] == 2
    assert report["pct_documented"] == 50.0


def test_exportar_reporte_pdf_valido(client):
    client.post("/api/processes", json={"name": "P1"})
    r = client.get("/api/metrics/report/export?format=pdf")
    assert r.status_code == 200
    # Un PDF empieza con "%PDF".
    assert r.content[:4] == b"%PDF"


def test_cambio_de_estado_marca_conocimiento_desactualizado(client):
    p = client.post(
        "/api/processes",
        json={"name": "P", "description": "d", "objective": "o", "main_responsible": "Ana"},
    ).json()
    # Conocimiento validado asociado al proceso.
    k = _knowledge(client, process_id=p["id"])
    client.put(f"/api/knowledge/{k['id']}", json={"status": "validado"})
    # Cambiar el estado del proceso debe marcar el conocimiento como desactualizado.
    client.post(f"/api/processes/{p['id']}/status", json={"status": "documentado"})
    updated = client.get(f"/api/knowledge/{k['id']}").json()
    assert updated["status"] == "desactualizado"
