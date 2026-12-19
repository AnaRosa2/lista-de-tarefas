from http import HTTPStatus

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Usuario


def test_criar_usuario(client):
    response = client.post(
        '/usuarios/',
        json={
            'nome': 'Maria',
            'email': 'maria@example.com',
            'senha': 'Teste123456',
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['nome'] == 'Maria'
    assert 'senha' not in response.json()
    assert 'senha_hash' not in response.json()


def test_email_duplicado(client, usuario):
    response = client.post('/usuarios/', json=usuario)

    assert response.status_code == HTTPStatus.CONFLICT


def test_email_invalido(client):
    response = client.post(
        '/usuarios/',
        json={
            'nome': 'Maria',
            'email': 'email-invalido',
            'senha': 'Teste123456',
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_listar_usuarios(client, usuario):
    response = client.get('/usuarios/')

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()['usuarios']) == 1


def test_atualizar_usuario(client, usuario, headers):
    dados = usuario.copy()
    dados['nome'] = 'Novo Nome'

    response = client.put(
        '/usuarios/1',
        json=dados,
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['nome'] == 'Novo Nome'


def test_excluir_usuario(client, headers):
    response = client.delete(
        '/usuarios/1',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK


def test_usuario_atual(client, usuario, headers):
    response = client.get(
        '/usuarios/me',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['email'] == usuario['email']


def test_usuario_atual_sem_token(client):
    response = client.get('/usuarios/me')

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_atualizar_outro_usuario(
    client, headers, usuario, outro_usuario
):
    response = client.put(
        f'/usuarios/{outro_usuario.id}',
        json=usuario,
        headers=headers,
    )

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_excluir_outro_usuario(
    client, headers, outro_usuario
):
    response = client.delete(
        f'/usuarios/{outro_usuario.id}',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_atualizar_email_duplicado(
    client, usuario, headers, outro_usuario
):
    dados = usuario.copy()
    dados['email'] = outro_usuario.email

    response = client.put(
        '/usuarios/1',
        json=dados,
        headers=headers,
    )

    assert response.status_code == HTTPStatus.CONFLICT


def test_persistencia_apos_atualizacao(
    client, usuario, headers, engine
):
    dados = usuario.copy()
    dados['nome'] = 'Nome Persistido'

    response = client.put(
        '/usuarios/1',
        json=dados,
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK

    async def consultar_banco():
        async with AsyncSession(engine) as session:
            resultado = await session.scalar(
                select(Usuario).where(
                    Usuario.email == usuario['email']
                )
            )

            return resultado.nome

    nome = client.portal.call(consultar_banco)

    assert nome == 'Nome Persistido'


def test_token_apos_excluir_usuario(client, headers):
    response = client.delete(
        '/usuarios/1',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.OK

    response = client.get(
        '/usuarios/me',
        headers=headers,
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
