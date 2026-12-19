from http import HTTPStatus


def test_login(client, usuario):
    response = client.post(
        "/auth/token",
        data={
            "username": usuario["email"],
            "password": usuario["senha"],
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_senha_incorreta(client, usuario):
    response = client.post(
        "/auth/token",
        data={
            "username": usuario["email"],
            "password": "senha-incorreta",
        },
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_renovar_token(client, headers):
    response = client.post(
        "/auth/refresh_token",
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert "access_token" in response.json()


def test_sem_autenticacao(client):
    response = client.get("/tarefas/")

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_token_invalido(client):
    response = client.get(
        "/tarefas/",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
