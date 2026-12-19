from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.auth import CurrentUser
from app.database import SessionDep
from app.models import Tarefa
from app.schemas import (
    FiltroTarefa,
    Message,
    TarefaCreate,
    TarefaList,
    TarefaResponse,
    TarefaUpdate,
)

router = APIRouter(
    prefix="/tarefas",
    tags=["tarefas"],
)


@router.post(
    "/",
    status_code=HTTPStatus.CREATED,
    response_model=TarefaResponse,
)
async def criar_tarefa(
    tarefa: TarefaCreate,
    db: SessionDep,
    usuario: CurrentUser,
):
    nova_tarefa = Tarefa(
        titulo=tarefa.titulo,
        descricao=tarefa.descricao,
        estado=tarefa.estado,
        usuario_id=usuario.id,
    )

    db.add(nova_tarefa)
    await db.commit()
    await db.refresh(nova_tarefa)

    return nova_tarefa


@router.get("/", response_model=TarefaList)
async def listar_tarefas(
    db: SessionDep,
    usuario: CurrentUser,
    filtro: Annotated[FiltroTarefa, Query()],
):
    query = select(Tarefa).where(Tarefa.usuario_id == usuario.id)

    if filtro.titulo is not None:
        query = query.where(Tarefa.titulo.icontains(filtro.titulo))

    if filtro.descricao is not None:
        query = query.where(Tarefa.descricao.icontains(filtro.descricao))

    if filtro.estado is not None:
        query = query.where(Tarefa.estado == filtro.estado)

    tarefas = await db.scalars(
        query.order_by(Tarefa.id).offset(filtro.offset).limit(filtro.limit)
    )

    return {"tarefas": tarefas.all()}


@router.patch(
    "/{tarefa_id}",
    response_model=TarefaResponse,
)
async def atualizar_tarefa(
    tarefa_id: int,
    tarefa: TarefaUpdate,
    db: SessionDep,
    usuario: CurrentUser,
):
    tarefa_db = await db.scalar(
        select(Tarefa).where(
            Tarefa.id == tarefa_id,
            Tarefa.usuario_id == usuario.id,
        )
    )

    if tarefa_db is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Tarefa nao encontrada",
        )

    dados = tarefa.model_dump(
        exclude_unset=True,
        exclude_none=True,
    )

    for campo, valor in dados.items():
        setattr(tarefa_db, campo, valor)

    await db.commit()
    await db.refresh(tarefa_db)

    return tarefa_db


@router.delete(
    "/{tarefa_id}",
    response_model=Message,
)
async def excluir_tarefa(
    tarefa_id: int,
    db: SessionDep,
    usuario: CurrentUser,
):
    tarefa = await db.scalar(
        select(Tarefa).where(
            Tarefa.id == tarefa_id,
            Tarefa.usuario_id == usuario.id,
        )
    )

    if tarefa is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Tarefa nao encontrada",
        )

    await db.delete(tarefa)
    await db.commit()

    return {"message": "Tarefa removida"}
