# ─────────────────────────────────────────────────────────────────────────────
# storage.py
#
# Responsibilities:
#   • Persist uploaded files to local storage
#   • Sanitize filenames
#   • Scope uploaded files by user
# ─────────────────────────────────────────────────────────────────────────────

import re
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol
from uuid import uuid4

from fastapi import UploadFile

from config.settings import settings


@dataclass(frozen=True)
class StoredObject:
    """Persisted storage object metadata."""

    path: Path
    uri: str
    size_bytes: int


class DocumentStorageBackend(Protocol):
    """Document storage adapter contract."""

    backend_name: str

    async def save(self, user_id: int, upload: UploadFile) -> Path:
        """Persist an upload and return a local path or resolved object path."""

    def resolve_path(self, uri: str) -> Path:
        """Return a readable local path for a stored object."""

    def delete(self, uri: str) -> bool:
        """Delete a stored object."""

    def user_manifest(self, user_id: int) -> dict:
        """Return user-scoped storage inventory."""

    def backup_user(self, user_id: int, destination_base: str | Path) -> dict:
        """Back up user-scoped storage objects."""


class LocalDocumentStorage:
    """Local filesystem implementation of the document storage contract."""

    backend_name = "local"

    def __init__(self, base_path: str | None = None) -> None:
        self.base_path = Path(base_path or settings.UPLOAD_STORAGE_PATH)
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def save(self, user_id: int, upload: UploadFile) -> Path:
        """Save an uploaded file and return its path."""
        user_directory = self.base_path / str(user_id)
        user_directory.mkdir(parents=True, exist_ok=True)
        safe_name = self._safe_filename(upload.filename or "document")
        destination = user_directory / f"{uuid4().hex}-{safe_name}"

        content = await upload.read()
        destination.write_bytes(content)
        return destination

    def resolve_path(self, uri: str) -> Path:
        """Resolve a stored local object path."""
        return Path(uri)

    def delete(self, uri: str) -> bool:
        """Delete one stored local object if it exists."""
        path = self.resolve_path(uri)
        if not path.exists():
            return False
        path.unlink()
        return True

    def user_manifest(self, user_id: int) -> dict:
        """Return local upload inventory for one user."""
        user_directory = self.base_path / str(user_id)
        files = []
        total_bytes = 0
        if user_directory.exists():
            for path in sorted(user_directory.iterdir()):
                if not path.is_file():
                    continue
                size = path.stat().st_size
                total_bytes += size
                files.append(
                    {
                        "name": path.name,
                        "path": str(path),
                        "size_bytes": size,
                        "updated_at": datetime.fromtimestamp(
                            path.stat().st_mtime,
                            tz=timezone.utc,
                        ).isoformat(),
                    }
                )
        return {
            "backend": self.backend_name,
            "base_path": str(self.base_path),
            "user_path": str(user_directory),
            "object_count": len(files),
            "total_bytes": total_bytes,
            "objects": files,
        }

    def backup_user(self, user_id: int, destination_base: str | Path) -> dict:
        """Copy one user's uploaded source files to a backup folder."""
        source = self.base_path / str(user_id)
        destination = Path(destination_base) / "uploads" / str(user_id)
        destination.mkdir(parents=True, exist_ok=True)

        copied = []
        if source.exists():
            for path in sorted(source.iterdir()):
                if not path.is_file():
                    continue
                target = destination / path.name
                shutil.copy2(path, target)
                copied.append(str(target))

        return {
            "backend": self.backend_name,
            "source": str(source),
            "destination": str(destination),
            "object_count": len(copied),
            "objects": copied,
        }

    def _safe_filename(self, filename: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
        return cleaned[:120] or "document"


class S3CompatibleDocumentStorage:
    """Placeholder adapter for future S3-compatible object storage."""

    backend_name = "s3"

    def __init__(self) -> None:
        raise NotImplementedError(
            "S3-compatible storage is planned but not implemented in this batch."
        )


def build_document_storage() -> DocumentStorageBackend:
    """Build the configured document storage backend."""
    backend = settings.STORAGE_BACKEND.lower()
    if backend == "local":
        return LocalDocumentStorage()
    if backend in {"s3", "s3-compatible"}:
        return S3CompatibleDocumentStorage()
    raise ValueError(f"Unsupported storage backend: {settings.STORAGE_BACKEND}")


UploadStorage = LocalDocumentStorage
upload_storage = build_document_storage()
