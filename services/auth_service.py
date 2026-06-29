# ─────────────────────────────────────────────────────────────────────────────
# auth_service.py
#
# Responsibilities:
#   • Register and authenticate local users
#   • Hash passwords with PBKDF2
#   • Issue and verify signed JWT access/refresh tokens
#   • Keep auth implementation independent from API routes
# ─────────────────────────────────────────────────────────────────────────────

from datetime import UTC, datetime, timedelta
import base64
import hashlib
import hmac
import json
import os
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from config.settings import settings
from database.models import User
from database.user_repository import UserRepository


class AuthService:
    """
    Local JWT authentication service.
    """

    def hash_password(self, password: str) -> str:
        salt = os.urandom(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            120_000,
        )
        return (
            f"pbkdf2_sha256$120000$"
            f"{base64.b64encode(salt).decode()}$"
            f"{base64.b64encode(password_hash).decode()}"
        )

    def verify_password(self, password: str, hashed_password: str) -> bool:
        try:
            algorithm, iterations, salt_value, hash_value = hashed_password.split("$")
            if algorithm != "pbkdf2_sha256":
                return False

            salt = base64.b64decode(salt_value)
            expected_hash = base64.b64decode(hash_value)
            password_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                int(iterations),
            )
            return hmac.compare_digest(password_hash, expected_hash)
        except ValueError:
            return False

    def register_user(
        self,
        db_session: Session,
        email: str,
        password: str,
        full_name: str,
        role: str,
    ) -> User:
        repository = UserRepository(db_session)
        normalized_email = email.strip().lower()

        if repository.get_by_email(normalized_email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists.",
            )

        return repository.create(
            email=normalized_email,
            hashed_password=self.hash_password(password),
            full_name=full_name.strip(),
            role=role,
        )

    def authenticate_user(
        self,
        db_session: Session,
        email: str,
        password: str,
    ) -> User:
        repository = UserRepository(db_session)
        user = repository.get_by_email(email.strip().lower())

        if not user or not self.verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        return user

    def issue_token_pair(self, user: User) -> dict:
        return {
            "access_token": self.create_token(
                user=user,
                token_type="access",
                expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            ),
            "refresh_token": self.create_token(
                user=user,
                token_type="refresh",
                expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            ),
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    def create_token(
        self,
        user: User,
        token_type: str,
        expires_delta: timedelta,
    ) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
            "type": token_type,
            "iat": int(now.timestamp()),
            "exp": int((now + expires_delta).timestamp()),
        }
        return self._encode_jwt(payload)

    def verify_token(
        self,
        token: str,
        expected_type: str = "access",
    ) -> dict[str, Any]:
        payload = self._decode_jwt(token)
        token_type = payload.get("type")

        if token_type != expected_type:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type.",
            )

        expires_at = int(payload.get("exp", 0))
        if expires_at < int(datetime.now(UTC).timestamp()):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired.",
            )

        return payload

    def _encode_jwt(self, payload: dict[str, Any]) -> str:
        header = {
            "alg": settings.JWT_ALGORITHM,
            "typ": "JWT",
        }
        signing_input = (
            f"{self._base64url_json(header)}."
            f"{self._base64url_json(payload)}"
        )
        signature = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input.encode("utf-8"),
            hashlib.sha256,
        ).digest()
        return f"{signing_input}.{self._base64url_encode(signature)}"

    def _decode_jwt(self, token: str) -> dict[str, Any]:
        try:
            header_value, payload_value, signature_value = token.split(".")
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token.",
            ) from exc

        signing_input = f"{header_value}.{payload_value}"
        expected_signature = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input.encode("utf-8"),
            hashlib.sha256,
        ).digest()

        if not hmac.compare_digest(
            self._base64url_encode(expected_signature),
            signature_value,
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token signature.",
            )

        header = json.loads(self._base64url_decode(header_value))
        if header.get("alg") != settings.JWT_ALGORITHM:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token algorithm.",
            )

        return json.loads(self._base64url_decode(payload_value))

    def _base64url_json(self, payload: dict[str, Any]) -> str:
        return self._base64url_encode(
            json.dumps(payload, separators=(",", ":")).encode("utf-8")
        )

    def _base64url_encode(self, value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode("utf-8")

    def _base64url_decode(self, value: str) -> bytes:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(value + padding)


auth_service = AuthService()
