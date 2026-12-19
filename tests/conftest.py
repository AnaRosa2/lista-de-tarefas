from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base


@pytest.fixture
def client():
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        poolclass=StaticPool,
    )

    async def override_get_db():
        async with AsyncSession(
            engine, expire_on_commit=False
        ) as session:
            yield session

    async def preparar_banco():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            test_client.portal.call(preparar_banco)
            try:
                yield test_client
            finally:
                test_client.portal.call(engine.dispose)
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
