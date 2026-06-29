# ─────────────────────────────────────────────────────────────────────────────
# document_repository.py
#
# Responsibilities:
#   • Store uploaded document metadata
#   • List user-scoped documents
#   • Keep RAG API routes independent from SQLAlchemy queries
# ─────────────────────────────────────────────────────────────────────────────

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from database.models import UploadedDocument


class DocumentRepository:
    """Repository for uploaded document metadata."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def create(
        self,
        user_id: int,
        filename: str,
        content_type: str,
        storage_path: str,
        chunk_count: int,
        status: str = "indexed",
    ) -> UploadedDocument:
        document = UploadedDocument(
            user_id=user_id,
            filename=filename,
            content_type=content_type,
            storage_path=storage_path,
            chunk_count=chunk_count,
            status=status,
        )
        self.db_session.add(document)
        self.db_session.commit()
        self.db_session.refresh(document)
        return document

    def list_by_user(self, user_id: int) -> list[UploadedDocument]:
        return list(
            self.db_session.scalars(
                select(UploadedDocument)
                .where(UploadedDocument.user_id == user_id)
                .order_by(UploadedDocument.created_at.desc())
            ).all()
        )

    def get_by_user(self, user_id: int, document_id: int) -> UploadedDocument | None:
        return self.db_session.scalar(
            select(UploadedDocument).where(
                UploadedDocument.id == document_id,
                UploadedDocument.user_id == user_id,
            )
        )

    def update_status(
        self,
        document: UploadedDocument,
        status: str,
        chunk_count: int | None = None,
    ) -> UploadedDocument:
        document.status = status
        if chunk_count is not None:
            document.chunk_count = chunk_count
        self.db_session.commit()
        self.db_session.refresh(document)
        return document

    def delete(self, document: UploadedDocument) -> None:
        self.db_session.execute(
            delete(UploadedDocument).where(UploadedDocument.id == document.id)
        )
        self.db_session.commit()
