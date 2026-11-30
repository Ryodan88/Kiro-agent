"""Pruebas de la API de procesos (Fase 2).

Cubren el ciclo completo via HTTP: crear, codigo automatico, guardar borrador
sin campos, editar, listar con filtros, validar transicion de estado, duplicar
y borrado logico.
"""


def _create(client, **fields):
    payload = {"name": "Proceso de prueba", **fields}
    resp = client.post("/api/processes", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_crear_proceso_genera_codigo_automatico(client):
    first = _create(client, name="Solicitud de vacaciones")
    second = _create(client, name="Onboarding")
    assert first["code"] == "PRH-0001"
    assert second["code"] == "PRH-0002"
    assert first["status"] == "borrador"


def test_guardar_borrador_sin_campos_opcionales(client):
    data = _create(client, name="Minimo")
    assert data["id"] is not None
    assert data["objective"] is None
    assert data["description"] is None


def test_editar_proceso(client):
    data = _create(client, name="Editable")
    resp = client.put(
        f"/api/processes/{data['id']}", json={"objective": "Nuevo objetivo"}
    )
    assert resp.status_code == 200
    assert resp.json()["objective"] == "Nuevo objetivo"


def test_listado_con_busqueda(client):
    _create(client, name="Reclutamiento")
    _create(client, name="Evaluacion de desempeno")
    resp = client.get("/api/processes", params={"q": "reclu"})
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "Reclutamiento"


def test_transicion_estado_bloqueada_si_faltan_campos(client):
    data = _create(client, name="Incompleto")
    resp = client.post(f"/api/processes/{data['id']}/status", json={"status": "documentado"})
    assert resp.status_code == 422
    assert "faltan campos" in resp.json()["detail"].lower()


def test_transicion_estado_exitosa_con_campos_minimos(client):
    data = _create(
        client,
        name="Completo",
        description="desc",
        objective="obj",
        main_responsible="Ana",
    )
    resp = client.post(f"/api/processes/{data['id']}/status", json={"status": "documentado"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "documentado"

    versions = client.get(f"/api/processes/{data['id']}/versions").json()
    assert len(versions) == 1
    assert versions[0]["new_status"] == "documentado"


def test_duplicar_proceso(client):
    data = _create(
        client, name="Original", description="desc", objective="obj", main_responsible="Ana"
    )
    resp = client.post(f"/api/processes/{data['id']}/duplicate")
    assert resp.status_code == 201
    copy = resp.json()
    assert copy["code"] != data["code"]
    assert copy["name"] == "Original (copia)"
    assert copy["status"] == "borrador"
    assert copy["objective"] == "obj"


def test_borrado_logico_oculta_proceso(client):
    data = _create(client, name="A eliminar")
    assert client.delete(f"/api/processes/{data['id']}").status_code == 204
    assert client.get(f"/api/processes/{data['id']}").status_code == 404
    assert client.get("/api/processes").json()["total"] == 0


def test_area_crud_y_unicidad(client):
    resp = client.post("/api/areas", json={"name": "Recursos Humanos"})
    assert resp.status_code == 201
    dup = client.post("/api/areas", json={"name": "Recursos Humanos"})
    assert dup.status_code == 409
