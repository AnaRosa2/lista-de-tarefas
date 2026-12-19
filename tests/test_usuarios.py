from http import HTTPStatus


def test_criar_usuario(client):
    response = client.post(
        "/usuarios/",
        json={
            "nome": "Maria",
            "email": "maria@example.com",
            "senha": "Teste123456",
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()["nome"] == "Maria"
    assert "senha" not in response.json()
    assert "senha_hash" not in response.json()


def test_email_duplicado(client, usuario):
    response = client.post("/usuarios/", json=usuario)

    assert response.status_code == HTTPStatus.CONFLICT


def test_email_invalido(client):
    response = client.post(
        "/usuarios/",
        json={
            "nome": "Maria",
            "email": "email-invalido",
            "senha": "Teste123456",
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_listar_usuarios(client, usuario):
    response = client.get("/usuarios/")

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()["usuarios"]) == 1


def test_atualizar_usuario(client, usuario, headers):
    dados = usuario.copy()
    dados["nome"] = "Novo Nome"

    response = client.put(
        "/usuarios/1",
        json=dados,
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["nome"] == "Novo Nome"


def test_excluir_usuario(client, headers):
    response = client.delete(
        "/usuarios/1",
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
