from datetime import datetime, timezone
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.auth import (
    MAX_LOGIN_DURATION,
    CurrentUser,
    TokenPayload,
    create_access_token,
)
from app.database import SessionDep
from app.models import Usuario
from app.schemas import Token
from app.security import verify_password

router = APIRouter(prefix='/auth', tags=['auth'])

type OAuth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post('/token', response_model=Token)
async def login(form_data: OAuth2Form, db: SessionDep):
    usuario = await db.scalar(
        select(Usuario).where(Usuario.email == form_data.username)
    )

    if not usuario or not await run_in_threadpool(
        verify_password,
        form_data.password,
        usuario.senha_hash,
    ):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Email ou senha incorretos',
        )

    access_token = create_access_token({'sub': usuario.email})

    return {
        'access_token': access_token,
        'token_type': 'bearer',
    }


@router.post('/refresh_token', response_model=Token)
async def renovar_token(usuario: CurrentUser, payload: TokenPayload):
    login_timestamp = payload.get('login_at')
    if not isinstance(login_timestamp, (int, float)) or isinstance(
        login_timestamp, bool
    ):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Credenciais invalidas',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    now = datetime.now(timezone.utc)
    if (
        login_timestamp > now.timestamp()
        or now.timestamp()
        >= login_timestamp + MAX_LOGIN_DURATION.total_seconds()
    ):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Sessao expirada',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    login_at = datetime.fromtimestamp(login_timestamp, timezone.utc)
    novo_token = create_access_token(
        {'sub': usuario.email},
        login_at=login_at,
    )

    return {
        'access_token': novo_token,
        'token_type': 'bearer',
    }
