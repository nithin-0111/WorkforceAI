"""Authentication service."""

import secrets

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import password_hash, verify_password
from app.models.user import User
from app.repositories.users import UserRepository

_dummy_hash = password_hash.hash(secrets.token_urlsafe(32))


class AuthService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def authenticate(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email)
        password_valid = verify_password(password, user.password_hash if user else _dummy_hash)
        if user is None or not user.is_active or not password_valid:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
        return user
