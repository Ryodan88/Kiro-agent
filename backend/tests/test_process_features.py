"""Pruebas de las funcionalidades de proceso (Fase 4).

Cubren actividades (CRUD, reorden), decisiones con resultados, problemas,
oportunidades de mejora con filtros, y el flujograma (guardar y generar desde
las actividades/decisiones).
"""


def _new_process(client, name="Proceso"):
    return client.post("/api/processes", json={"name": name}).json()


def _add_activity(client, pid, **fields):
    payload = {"name": "Actividad", **fields}
    r = client.post(f"/api/processes/{pid}/activities", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def test_actividades_crud_y_orden(client):
    pid = _new_process(client)["id"]
    a1 = _add_activity(client, pid, name="Recibir solicitud")
    a2 = _add_activity(client, pid, name="Revisar datos")
    assert a1["order_index"] == 1
    assert a2["order_index"] == 2

    # Editar
    r = client.put(f"/api/activities/{a1['id']}", json={"responsible_role": "Analista"})
    assert r.json()["responsible_role"] == "Analista"

    # Reordenar (invertir)
    r = client.post(
        f"/api/processes/{pid}/activities/reorder",
        json={"activity_ids": [a2["id"], a1["id"]]},
    )
    orden = {a["id"]: a["order_index"] for a in r.json()}
    assert orden[a2["id"]] == 1 and orden[a1["id"]] == 2

    # Eliminar
    assert client.delete(f"/api/activities/{a1['id']}").status_code == 204
    assert len(client.get(f"/api/processes/{pid}/activities").json()) == 1


def test_decision_con_resultados(client):
    pid = _new_process(client)["id"]
    r = client.post(
        f"/api/processes/{pid}/decisions",
        json={
            "question": "¿Datos completos?",
            "outcomes": [
                {"label": "Sí", "result_description": "Continuar"},
                {"label": "No", "result_description": "Solicitar datos"},
            ],
        },
    )
    assert r.status_code == 201
    body = r.json()
    assert len(body["outcomes"]) == 2
    assert {o["label"] for o in body["outcomes"]} == {"Sí", "No"}


def test_problemas_crud(client):
    pid = _new_process(client)["id"]
    r = client.post(
        f"/api/processes/{pid}/problems",
        json={"category": "demora", "description": "Aprobaciones lentas"},
    )
    assert r.status_code == 201
    assert r.json()["category"] == "demora"
    assert len(client.get(f"/api/processes/{pid}/problems").json()) == 1


def test_mejoras_crud_y_filtros(client):
    pid = _new_process(client)["id"]
    client.post(
        f"/api/processes/{pid}/improvements",
        json={"problem_statement": "Proceso manual", "priority": "alta", "status": "identificado"},
    )
    client.post(
        f"/api/processes/{pid}/improvements",
        json={"problem_statement": "Duplicidad", "priority": "baja", "status": "aprobado"},
    )
    todas = client.get(f"/api/processes/{pid}/improvements").json()
    assert len(todas) == 2
    altas = client.get(f"/api/processes/{pid}/improvements", params={"priority": "alta"}).json()
    assert len(altas) == 1 and altas[0]["problem_statement"] == "Proceso manual"


def test_guardar_flujograma(client):
    pid = _new_process(client)["id"]
    payload = {
        "layout_meta": None,
        "nodes": [
            {"node_key": "start", "type": "inicio", "label": "Inicio", "pos_x": 0, "pos_y": 0},
            {"node_key": "n1", "type": "actividad", "label": "Algo", "pos_x": 0, "pos_y": 100},
            {"node_key": "end", "type": "fin", "label": "Fin", "pos_x": 0, "pos_y": 200},
        ],
        "edges": [
            {"source_key": "start", "target_key": "n1", "label": None},
            {"source_key": "n1", "target_key": "end", "label": None},
        ],
    }
    r = client.put(f"/api/processes/{pid}/diagram", json=payload)
    assert r.status_code == 200
    saved = r.json()
    assert len(saved["nodes"]) == 3 and len(saved["edges"]) == 2

    # Persistencia: al leer de nuevo sigue estando.
    again = client.get(f"/api/processes/{pid}/diagram").json()
    assert len(again["nodes"]) == 3


def test_generar_flujograma_desde_actividades(client):
    pid = _new_process(client)["id"]
    _add_activity(client, pid, name="Recibir")
    _add_activity(client, pid, name="Revisar")
    r = client.post(f"/api/processes/{pid}/diagram/generate")
    assert r.status_code == 200
    diag = r.json()
    types = [n["type"] for n in diag["nodes"]]
    assert "inicio" in types and "fin" in types
    # 2 actividades + inicio + fin = 4 nodos; las conexiones encadenan todo.
    assert len(diag["nodes"]) == 4
    assert len(diag["edges"]) == 3
    # Los nodos de actividad quedan ligados a su registro.
    act_nodes = [n for n in diag["nodes"] if n["type"] == "actividad"]
    assert all(n["activity_id"] is not None for n in act_nodes)
