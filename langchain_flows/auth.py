from typing import Any

from fastapi import HTTPException, Request, status

from database.db import SessionLocal
from database.user_repository import UserRepository
from services.auth_service import auth_service


def langserve_auth_config(config: dict[str, Any], request: Request) -> dict[str, Any]:
    """Validate bearer auth and inject the current user into LangChain config."""
    authorization = request.headers.get("authorization", "")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
        )

    token_payload = auth_service.verify_token(token, expected_type="access")
    db_session = SessionLocal()
    try:
        user = UserRepository(db_session).get_by_id(int(token_payload["sub"]))
    finally:
        db_session.close()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
        )

    updated_config = dict(config or {})
    metadata = dict(updated_config.get("metadata") or {})
    metadata["current_user"] = {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "full_name": user.full_name,
    }
    updated_config["metadata"] = metadata
    return updated_config


def current_user_from_config(config: dict[str, Any] | None) -> dict[str, Any]:
    """Read current user metadata injected by the LangServe request modifier."""
    metadata = (config or {}).get("metadata") or {}
    current_user = metadata.get("current_user")
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user context is required.",
        )
    return current_user

