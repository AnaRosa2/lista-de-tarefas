from datetime import datetime, timedelta, timezone
from http import HTTPStatus

import pytest
from freezegun import freeze_time
from jwt import decode, encode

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


def test_renovar_token_sem_horario_de_login(client, usuario):
    token = encode(
        {
            'sub': usuario['email'],
            'exp': datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    response = client.post(
        '/auth/refresh_token',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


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


@pytest.mark.parametrize(
    ('horario', 'status_esperado'),
    [
        ('12:29:59', HTTPStatus.OK),
        ('12:30:00', HTTPStatus.UNAUTHORIZED),
    ],
)
def test_token_expiracao_no_limite(
    client,
    usuario,
    monkeypatch,
    horario,
    status_esperado,
):
    monkeypatch.setattr(settings, 'ACCESS_TOKEN_EXPIRE_MINUTES', 30)

    with freeze_time('2026-01-01 12:00:00', real_asyncio=True):
        token = create_access_token(
            {'sub': usuario['email']}
        )

    with freeze_time(
        f'2026-01-01 {horario}',
        real_asyncio=True,
    ):
        response = client.get(
            '/tarefas/',
            headers={'Authorization': f'Bearer {token}'},
        )

    assert response.status_code == status_esperado


def test_renovacoes_sucessivas_preservam_limite_de_oito_horas(
    client,
    usuario,
    monkeypatch,
):
    monkeypatch.setattr(settings, 'ACCESS_TOKEN_EXPIRE_MINUTES', 30)

    with freeze_time(
        '2026-01-01 12:00:00',
        real_asyncio=True,
    ) as tempo:
        token = create_access_token(
            {'sub': usuario['email']}
        )
        login_original = decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )['login_at']

        for _ in range(16):
            tempo.tick(delta=timedelta(minutes=29))
            response = client.post(
                '/auth/refresh_token',
                headers={'Authorization': f'Bearer {token}'},
            )

            assert response.status_code == HTTPStatus.OK
            token = response.json()['access_token']
            payload = decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
            )
            assert payload['login_at'] == login_original

        tempo.move_to('2026-01-01 19:59:59')
        response = client.post(
            '/auth/refresh_token',
            headers={'Authorization': f'Bearer {token}'},
        )

        assert response.status_code == HTTPStatus.OK
        token = response.json()['access_token']
        payload = decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        assert payload['login_at'] == login_original

        tempo.tick(delta=timedelta(seconds=1))
        response = client.post(
            '/auth/refresh_token',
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
