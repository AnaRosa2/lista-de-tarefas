import os
from http import HTTPStatus

import factory
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool, StaticPool
from testcontainers.postgres import PostgresContainer

from app.database import get_db
from app.main import app
from app.models import Base, Usuario
from app.security import get_password_hash

ENGINE_SCOPE = (
    'session' if os.getenv('TEST_ENGINE_SCOPE') == 'session' else 'function'
)


class UsuarioFactory(factory.Factory):
    class Meta:
        model = Usuario

    nome = factory.Faker('name')
    email = factory.Sequence(
        lambda n: f'usuario{n}@example.com'
    )
    senha_hash = factory.LazyFunction(
        lambda: get_password_hash('Teste123456')
    )


@pytest.fixture(scope='session')
def database_url():
    if os.getenv('TEST_DATABASE') == 'postgres':
        with PostgresContainer(
            'postgres:15',
            driver='psycopg',
        ) as postgres:
            yield postgres.get_connection_url()
    else:
        yield 'sqlite+aiosqlite:///:memory:'


@pytest.fixture(scope=ENGINE_SCOPE)
def engine(database_url):
    if database_url.startswith('sqlite'):
        pool = StaticPool
    else:
        pool = NullPool

    return create_async_engine(
        database_url,
        poolclass=pool,
    )


@pytest.fixture
def client(engine):
    async def override_get_db():
        async with AsyncSession(
            engine, expire_on_commit=False
        ) as session:
            yield session

    async def preparar_banco():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def limpar_banco():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

        await engine.dispose()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            test_client.portal.call(preparar_banco)
            try:
                yield test_client
            finally:
                test_client.portal.call(limpar_banco)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def usuario(client):
    dados = {
        'nome': 'Usuario Teste',
        'email': 'teste@example.com',
        'senha': 'Teste123456',
    }

    response = client.post('/usuarios/', json=dados)

    assert response.status_code == HTTPStatus.CREATED

    return dados


@pytest.fixture
def outro_usuario(client, engine):
    novo_usuario = UsuarioFactory()

    async def salvar():
        async with AsyncSession(
            engine, expire_on_commit=False
        ) as session:
            session.add(novo_usuario)
            await session.commit()
            await session.refresh(novo_usuario)

    client.portal.call(salvar)

    return novo_usuario


@pytest.fixture
def headers(usuario, client):
    response = client.post(
        '/auth/token',
        data={
            'username': usuario['email'],
            'password': usuario['senha'],
        },
    )

    assert response.status_code == HTTPStatus.OK

    token = response.json()['access_token']

    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def tarefa(client, headers):
    response = client.post(
        '/tarefas/',
        headers=headers,
        json={
            'titulo': 'Estudar FastAPI',
            'descricao': 'Estudar para a prova',
            'estado': 'a_fazer',
        },
    )

    assert response.status_code == HTTPStatus.CREATED

    return response.json()
