"""Cookie-based authentication endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_csrf
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, create_csrf_token
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/csrf")
def csrf_token(response: Response, settings: Settings = Depends(get_settings)) -> dict[str, str]:
    token = create_csrf_token()
    response.set_cookie(
        key=settings.auth_csrf_cookie_name,
        value=token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=False,
        secure=settings.auth_cookie_secure,
        samesite=settings.auth_cookie_samesite,
        path=settings.auth_cookie_path,
    )
    return {"csrf_token": token}


@router.post("/login", response_model=UserRead, dependencies=[Depends(require_csrf)])
def login(
    payload: LoginRequest,
    response: Response,
    db: DbSession,
    settings: Settings = Depends(get_settings),
) -> User:
    user = AuthService(db).authenticate(str(payload.email), payload.password)
    token, max_age = create_access_token(user.id)
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=token,
        max_age=max_age,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite=settings.auth_cookie_samesite,
        path=settings.auth_cookie_path,
    )
    return user


@router.get("/me", response_model=UserRead)
def current_user(user: User = Depends(get_current_user)) -> User:
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
def logout(response: Response, settings: Settings = Depends(get_settings)) -> Response:
    response.delete_cookie(
        key=settings.auth_cookie_name,
        path=settings.auth_cookie_path,
        secure=settings.auth_cookie_secure,
        httponly=True,
        samesite=settings.auth_cookie_samesite,
    )
    response.delete_cookie(
        key=settings.auth_csrf_cookie_name,
        path=settings.auth_cookie_path,
        secure=settings.auth_cookie_secure,
        httponly=False,
        samesite=settings.auth_cookie_samesite,
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
