from http import HTTPStatus


def test_criar_tarefa(client, headers):
    response = client.post(
        "/tarefas/",
        headers=headers,
        json={
            "titulo": "Nova tarefa",
            "descricao": "Descricao da tarefa",
            "estado": "a_fazer",
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()["titulo"] == "Nova tarefa"


def test_listar_tarefas(client, headers, tarefa):
    response = client.get("/tarefas/", headers=headers)

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()["tarefas"]) == 1


def test_filtrar_tarefas(client, headers, tarefa):
    response = client.get(
        "/tarefas/",
        params={
            "titulo": "fastapi",
            "descricao": "prova",
            "estado": "a_fazer",
        },
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()["tarefas"]) == 1


def test_atualizar_tarefa(client, headers, tarefa):
    response = client.patch(
        f"/tarefas/{tarefa['id']}",
        headers=headers,
        json={"estado": "feita"},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["estado"] == "feita"


def test_excluir_tarefa(client, headers, tarefa):
    response = client.delete(
        f"/tarefas/{tarefa['id']}",
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK

    response = client.get("/tarefas/", headers=headers)

    assert response.json()["tarefas"] == []


def test_estado_invalido(client, headers):
    response = client.post(
        "/tarefas/",
        headers=headers,
        json={
            "titulo": "Teste",
            "descricao": "Validacao",
            "estado": "invalido",
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_atualizar_tarefa_inexistente(client, headers):
    response = client.patch(
        "/tarefas/99999",
        headers=headers,
        json={"estado": "feita"},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_excluir_tarefa_inexistente(client, headers):
    response = client.delete(
        "/tarefas/99999",
        headers=headers,
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_atualizar_tarefa_com_null(client, headers, tarefa):
    response = client.patch(
        f"/tarefas/{tarefa['id']}",
        headers=headers,
        json={"titulo": None},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["titulo"] == tarefa["titulo"]


def test_titulo_muito_longo(client, headers):
    response = client.post(
        "/tarefas/",
        headers=headers,
        json={
            "titulo": "a" * 101,
            "descricao": "Teste",
            "estado": "a_fazer",
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
