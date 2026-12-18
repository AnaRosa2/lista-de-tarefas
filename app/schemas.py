from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import EstadoTarefa


class UsuarioSchema(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=150)
    senha: str = Field(min_length=6, max_length=128)


class UsuarioPublic(BaseModel):
    id: int
    nome: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class UsuarioList(BaseModel):
    usuarios: list[UsuarioPublic]


class Message(BaseModel):
    message: str


class Token(BaseModel):
    access_token: str
    token_type: str


class FiltroPagina(BaseModel):
    model_config = ConfigDict(extra='forbid')

    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=100)


class TarefaCreate(BaseModel):
    titulo: str = Field(min_length=1, max_length=100)
    descricao: str = Field(max_length=500)
    estado: EstadoTarefa


class TarefaResponse(TarefaCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    criada_em: datetime
    atualizada_em: datetime


class TarefaList(BaseModel):
    tarefas: list[TarefaResponse]


class TarefaUpdate(BaseModel):
    titulo: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    descricao: str | None = Field(
        default=None, max_length=500
    )
    estado: EstadoTarefa | None = None


class FiltroTarefa(FiltroPagina):
    titulo: str | None = Field(
        default=None, min_length=3, max_length=20
    )
    descricao: str | None = Field(
        default=None, min_length=3, max_length=20
    )
    estado: EstadoTarefa | None = None
