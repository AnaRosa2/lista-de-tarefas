
# Lista de Tarefas

![CI](https://github.com/AnaRosa2/lista-de-tarefas/actions/workflows/ci.yaml/badge.svg)

API REST para gerenciamento de tarefas, desenvolvida como atividade acadêmica da disciplina de Programação para Internet II, seguindo os materiais apresentados pelo professor Jonathas Jivago.

## Funcionalidades

- Cadastro, listagem, atualização e exclusão de usuários.
- Autenticação e autorização com JWT.
- Renovação de tokens de acesso.
- Proteção de senhas com Argon2.
- Criação, listagem, atualização e exclusão de tarefas.
- Controle de acesso às tarefas por usuário.
- Filtros por título, descrição e estado.
- Busca sem distinção entre maiúsculas e minúsculas.
- Paginação de resultados.
- Validação de dados e tratamento de erros HTTP.
- Persistência de dados com PostgreSQL.
- Documentação interativa com Swagger.
- Testes automatizados e integração contínua.

## Tecnologias

- Python 3.14
- FastAPI
- Pydantic
- SQLAlchemy assíncrono
- PostgreSQL 15
- Psycopg
- Alembic
- PyJWT
- Pwdlib
- uv
- Pytest
- Ruff
- Taskipy
- Docker e Docker Compose
- Testcontainers
- GitHub Actions

## Estrutura do projeto

```text
lista-de-tarefas/
├── .github/workflows/
│   └── ci.yaml
├── app/
│   ├── config/
│   │   └── settings.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── tarefas.py
│   │   └── usuarios.py
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
├── migrations/
├── tests/
├── .dockerignore
├── .env.example
├── .gitignore
├── alembic.ini
├── compose.yaml
├── Dockerfile
├── pyproject.toml
├── README.md
└── uv.lock
```

## Instalação

Clone o repositório:

```bash
git clone https://github.com/AnaRosa2/lista-de-tarefas.git
cd lista-de-tarefas
```

### Execução local

Requisitos:

- Python 3.14
- uv
- PostgreSQL

Instale as dependências:

```bash
uv sync --locked
```

Crie um banco PostgreSQL chamado `lista_de_tarefas`.

Crie o arquivo `.env` a partir do `.env.example` e configure as credenciais do banco e uma chave secreta própria.

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

No Linux ou macOS:

```bash
cp .env.example .env
```

Aplique as migrações:

```bash
uv run alembic upgrade head
```

Inicie a aplicação:

```bash
uv run task run
```

### Execução com Docker

Requisitos:

- Docker
- Docker Compose

Crie o arquivo `.env` a partir do `.env.example` e configure as variáveis de ambiente, incluindo POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB e SECRET_KEY.

Construa e inicie os contêineres:

```bash
docker compose up -d --build
```

As migrações são aplicadas automaticamente durante a inicialização da API.

O banco de dados utiliza um volume persistente e um healthcheck para verificar sua disponibilidade.

Para encerrar os serviços:

```bash
docker compose down
```

## Documentação da API

Após iniciar a aplicação, acesse:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI: http://localhost:8000/openapi.json

## Endpoints

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | / | Rota principal |
| POST | /usuarios/ | Cadastrar usuário |
| GET | /usuarios/ | Listar usuários |
| PUT | /usuarios/{usuario_id} | Atualizar usuário |
| DELETE | /usuarios/{usuario_id} | Excluir usuário |
| POST | /auth/token | Obter token de acesso |
| POST | /auth/refresh_token | Renovar token |
| POST | /tarefas/ | Criar tarefa |
| GET | /tarefas/ | Listar tarefas |
| PATCH | /tarefas/{tarefa_id} | Atualizar tarefa |
| DELETE | /tarefas/{tarefa_id} | Excluir tarefa |

## Autenticação

Para acessar as rotas protegidas:

1. Cadastre um usuário.
2. Realize a autenticação utilizando o e-mail e a senha.
3. Utilize o token JWT retornado pela API.

No Swagger, utilize o botão Authorize para autenticar as requisições.

## Estados das tarefas

- `rascunho`
- `a_fazer`
- `fazendo`
- `feita`
- `lixeira`

## Testes automatizados

Execute os testes com SQLite em memória:

```bash
uv run task test
```

Para executar os testes com PostgreSQL e Testcontainers, é necessário ter o Docker em funcionamento.

No Windows PowerShell:

```powershell
$env:TEST_DATABASE = "postgres"
uv run task test
Remove-Item Env:TEST_DATABASE
```

No Linux ou macOS:

```bash
TEST_DATABASE=postgres uv run task test
```

### Resultados

- 22 testes automatizados aprovados.
- 96% de cobertura de código na execução local.
- Validação automatizada com SQLite e PostgreSQL.
- Validação da construção e execução dos contêineres.

O relatório HTML de cobertura é gerado em `htmlcov/index.html`.

## Qualidade de código

Para verificar o código com Ruff:

```bash
uv run task lint
```

## Integração contínua

O GitHub Actions executa automaticamente:

- Testes com SQLite.
- Testes com PostgreSQL utilizando Testcontainers.
- Construção e inicialização da API com Docker Compose.
- Verificação da documentação OpenAPI.
- Verificação do cadastro de usuários.

## Segurança

As credenciais do banco e a chave secreta JWT são configuradas por variáveis de ambiente.

O arquivo `.env` não é versionado. O arquivo `.env.example` contém apenas exemplos de configuração.

## Contexto acadêmico

Projeto desenvolvido para a disciplina de Programação para Internet II, ministrada pelo professor Jonathas Jivago, aplicando conceitos de desenvolvimento de APIs REST, autenticação, programação assíncrona, bancos de dados, testes automatizados e conteinerização.