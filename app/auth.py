from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError, decode, encode
from sqlalchemy import select

from app.config.settings import Settings
from app.database import SessionDep
from app.models import Usuario

settings = Settings()
MAX_LOGIN_DURATION = timedelta(hours=8)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def create_access_token(data: dict, login_at: datetime | None = None):
    to_encode = data.copy()
    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update(
        {
            "exp": expire,
            "login_at": (login_at or now).timestamp(),
        }
    )

    return encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail="Credenciais invalidas",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_token_payload(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> dict:
    try:
        payload = decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except InvalidTokenError:
        raise credentials_exception() from None

    if not isinstance(payload.get("sub"), str):
        raise credentials_exception()

    return payload


type TokenPayload = Annotated[dict, Depends(get_token_payload)]


async def get_current_user(
    db: SessionDep,
    payload: TokenPayload,
):
    email = payload["sub"]
    usuario = await db.scalar(select(Usuario).where(Usuario.email == email))

    if usuario is None:
        raise credentials_exception()

    return usuario


type CurrentUser = Annotated[Usuario, Depends(get_current_user)]
