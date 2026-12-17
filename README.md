# Lista de Tarefas

API REST de gerenciamento de tarefas desenvolvida como atividade da disciplina de Programação para Internet II, seguindo os materiais apresentados pelo professor Jonathas Jivago.

## Tecnologias

- Python 3.14
- FastAPI
- UV
- Pytest
- Ruff
- Taskipy

## Funcionalidades previstas

- Cadastro de usuários.
- Autenticação e autorização.
- Criação, listagem, atualização e exclusão de tarefas.
- Persistência de dados com PostgreSQL.
- Testes automatizados.

## Como executar

Instale as dependências:

`uv sync`

Inicie a aplicação:

`uv run task run`

A documentação interativa estará disponível em:

http://127.0.0.1:8000/docs

## Testes

Para executar os testes automatizados:

`uv run task test`

