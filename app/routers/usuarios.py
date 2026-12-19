from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.auth import CurrentUser
from app.database import SessionDep
from app.models import Usuario
from app.schemas import (
    FiltroPagina,
    Message,
    UsuarioList,
    UsuarioPublic,
    UsuarioSchema,
)
from app.security import get_password_hash

router = APIRouter(
    prefix='/usuarios',
    tags=['usuarios'],
)


@router.post(
    '/',
    status_code=HTTPStatus.CREATED,
    response_model=UsuarioPublic,
)
async def criar_usuario(
    usuario: UsuarioSchema,
    db: SessionDep,
):
    senha_hash = await run_in_threadpool(
        get_password_hash,
        usuario.senha,
    )

    novo_usuario = Usuario(
        nome=usuario.nome,
        email=usuario.email,
        senha_hash=senha_hash,
    )

    db.add(novo_usuario)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Email ja cadastrado',
        ) from None

    await db.refresh(novo_usuario)

    return novo_usuario


@router.get('/', response_model=UsuarioList)
async def listar_usuarios(
    db: SessionDep,
    filtro: Annotated[FiltroPagina, Query()],
):
    usuarios = await db.scalars(
        select(Usuario)
        .order_by(Usuario.id)
        .offset(filtro.offset)
        .limit(filtro.limit)
    )

    return {'usuarios': usuarios.all()}


@router.get('/me', response_model=UsuarioPublic)
async def ler_usuario_atual(usuario: CurrentUser):
    return usuario


@router.put(
    '/{usuario_id}',
    response_model=UsuarioPublic,
)
async def atualizar_usuario(
    usuario_id: int,
    usuario: UsuarioSchema,
    db: SessionDep,
    usuario_atual: CurrentUser,
):
    if usuario_atual.id != usuario_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Sem permissao',
        )

    usuario_atual.nome = usuario.nome
    usuario_atual.email = usuario.email

    usuario_atual.senha_hash = await run_in_threadpool(
        get_password_hash,
        usuario.senha,
    )

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Email ja cadastrado',
        ) from None

    await db.refresh(usuario_atual)

    return usuario_atual


@router.delete(
    '/{usuario_id}',
    response_model=Message,
)
async def excluir_usuario(
    usuario_id: int,
    db: SessionDep,
    usuario_atual: CurrentUser,
):
    if usuario_atual.id != usuario_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Sem permissao',
        )

    await db.delete(usuario_atual)
    await db.commit()

    return {'message': 'Usuario removido'}
