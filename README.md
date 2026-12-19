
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
├── experiments/
│   ├── async_app.py
│   └── benchmark.py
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

O Dockerfile tem dois estágios: `builder` instala as dependências com uv e
`runtime` recebe apenas o ambiente virtual e os arquivos necessários para
executar a aplicação. O uv não é incluído na imagem final. As migrações são
aplicadas automaticamente durante a inicialização da API.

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
| GET | /usuarios/me | Consultar o usuário autenticado |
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

Os tokens de acesso expiram após 30 minutos. Cada token registra o horário
original do login; renovações sucessivas preservam esse horário e são aceitas
somente antes de completar oito horas desde o login. A partir do limite, a
renovação retorna HTTP 401 e é necessário autenticar novamente.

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

As fixtures usam Factory Boy para gerar usuários e Freezegun para testar a
expiração controlada de tokens.

O mecanismo padrão cria uma engine por teste. Para repetir a mesma bateria
usando uma engine com escopo de sessão (mantendo a criação e remoção das tabelas
em cada teste), no PowerShell:

```powershell
$env:TEST_ENGINE_SCOPE = "session"
uv run task test
Remove-Item Env:TEST_ENGINE_SCOPE
```

No Linux ou macOS:

```bash
TEST_ENGINE_SCOPE=session uv run task test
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

- 40 testes automatizados aprovados com SQLite.
- 99% de cobertura total (`database.py`: 78%; demais módulos: 100%).
- Com a mesma bateria e SQLite em memória, o pytest levou 36,03 s com engine
  por teste e 36,07 s com engine de sessão.
- O commit publicado `b649f3b` passou nos três jobs do GitHub Actions (SQLite,
  PostgreSQL e Docker Compose). Alterações locais posteriores ainda precisam
  ser enviadas para uma nova execução da CI.

O relatório HTML de cobertura é gerado em `htmlcov/index.html`.

### Experimento de concorrência assíncrona

O experimento é isolado em `experiments/` e não adiciona rotas à API principal.
Execute 200 requisições concorrentes por cenário com:

```bash
uv run python -m experiments.benchmark --requests 200 --timeout 300
```

Resultados medidos localmente (segundos; 200 respostas HTTP 200 em cada caso,
nenhum erro; Python 3.14.2, Windows, ASGI em memória):

| Cenário | Tempo |
| --- | ---: |
| `def` com `time.sleep(1)` | 6,606 s |
| `async def` com `await asyncio.sleep(1)` | 1,267 s |
| `async def` com `time.sleep(1)` bloqueante | 202,024 s |
| `async def` com `await run_in_threadpool(time.sleep, 1)` | 5,531 s |

Uma função `def` de rota é executada pelo FastAPI em uma threadpool, liberando
o event loop para outras requisições; por isso seu resultado se aproxima do
caso com threadpool explícita. `asyncio.sleep` suspende a coroutine sem
bloquear o event loop, permitindo sobrepor a espera das 200 requisições.
Já `time.sleep` dentro de uma rota `async def` bloqueia o event loop durante
cada segundo, serializando o processamento e levando aproximadamente 200 s.
O experimento usa transporte ASGI em memória, então os tempos não incluem
latência de rede nem inicialização de servidor.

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