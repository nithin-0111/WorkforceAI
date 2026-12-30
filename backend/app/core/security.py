"""Password hashing and signed access-token operations."""

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        return password_hash.verify(password, encoded_hash)
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int) -> tuple[str, int]:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(user_id),
        "iss": "workforceai",
        "iat": now,
        "exp": expires,
        "jti": str(uuid4()),
    }
    encoded = jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm="HS256")
    return encoded, int((expires - now).total_seconds())


def decode_access_token(token: str) -> int:
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=["HS256"],
        issuer="workforceai",
        options={"require": ["sub", "iss", "iat", "exp", "jti"]},
    )
    try:
        return int(payload["sub"])
    except (TypeError, ValueError) as exc:
        raise jwt.InvalidTokenError("Invalid subject") from exc


def create_csrf_token() -> str:
    nonce = secrets.token_urlsafe(32)
    secret = get_settings().jwt_secret.get_secret_value().encode("utf-8")
    signature = hmac.new(secret, nonce.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{nonce}.{signature}"


def verify_csrf_token(token: str) -> bool:
    try:
        nonce, signature = token.rsplit(".", 1)
    except ValueError:
        return False
    secret = get_settings().jwt_secret.get_secret_value().encode("utf-8")
    expected = hmac.new(secret, nonce.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, expected)
