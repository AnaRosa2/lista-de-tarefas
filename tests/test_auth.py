from datetime import timedelta
from http import HTTPStatus

from freezegun import freeze_time

from app.auth import create_access_token, settings


def test_login(client, usuario):
    response = client.post(
        '/auth/token',
        data={
            'username': usuario['email'],
            'password': usuario['senha'],
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert 'access_token' in response.json()
    assert response.json()['token_type'] == 'bearer'


def test_login_senha_incorreta(client, usuario):
    response = client.post(
        '/auth/token',
        data={
            'username': usuario['email'],
            'password': 'senha-incorreta',
        },
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_login_usuario_inexistente(client):
    response = client.post(
        '/auth/token',
        data={
            'username': 'inexistente@example.com',
            'password': 'Teste123456',
        },
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_renovar_token(client, headers):
    response = client.post(
        '/auth/refresh_token',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert 'access_token' in response.json()


def test_sem_autenticacao(client):
    response = client.get('/tarefas/')

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_token_invalido(client):
    response = client.get(
        '/tarefas/',
        headers={'Authorization': 'Bearer token-invalido'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_token_sem_sub(client):
    token = create_access_token({})

    response = client.get(
        '/tarefas/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_token_usuario_inexistente(client):
    token = create_access_token(
        {'sub': 'inexistente@example.com'}
    )

    response = client.get(
        '/tarefas/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_token_expirado(client, usuario):
    with freeze_time(
        '2026-01-01 12:00:00',
        real_asyncio=True,
    ) as tempo:
        token = create_access_token(
            {'sub': usuario['email']}
        )

        tempo.tick(
            delta=timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES + 1
            )
        )

        response = client.get(
            '/tarefas/',
            headers={'Authorization': f'Bearer {token}'},
        )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_renovar_token_expirado(client, usuario):
    with freeze_time(
        '2026-01-01 12:00:00',
        real_asyncio=True,
    ) as tempo:
        token = create_access_token(
            {'sub': usuario['email']}
        )

        tempo.tick(
            delta=timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES + 1
            )
        )

        response = client.post(
            '/auth/refresh_token',
            headers={'Authorization': f'Bearer {token}'},
        )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
