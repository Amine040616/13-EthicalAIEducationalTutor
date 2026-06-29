# ─────────────────────────────────────────────────────────────────────────────
# rag_service.py
#
# Responsibilities:
#   • Orchestrate upload parsing, chunking, embedding, and indexing
#   • Store document metadata
#   • Provide retrieval service for API routes
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import UploadFile
from datetime import datetime, timezone
import json
from pathlib import Path
from sqlalchemy.orm import Session

from config.settings import settings
from database.document_repository import DocumentRepository
from database.models import UploadedDocument
from rag.chunking import TextChunker, text_chunker
from rag.embeddings import LocalEmbeddingProvider, embedding_provider
from rag.governance import rag_governance_service
from rag.parsers import DocumentParser, document_parser
from rag.retriever import Retriever
from rag.storage import UploadStorage, upload_storage
from rag.vector_store import FaissVectorStore, faiss_vector_store


class RagService:
    """RAG foundation service."""

    def __init__(
        self,
        storage: UploadStorage | None = None,
        parser: DocumentParser | None = None,
        chunker: TextChunker | None = None,
        embeddings: LocalEmbeddingProvider | None = None,
        vector_store: FaissVectorStore | None = None,
        semantic_retriever: Retriever | None = None,
    ) -> None:
        self.storage = storage or upload_storage
        self.parser = parser or document_parser
        self.chunker = chunker or text_chunker
        self.embeddings = embeddings or embedding_provider
        self.vector_store = vector_store or faiss_vector_store
        self.retriever = semantic_retriever or Retriever(
            embeddings=self.embeddings,
            vector_store=self.vector_store,
        )

    async def ingest_upload(
        self,
        db_session: Session,
        user_id: int,
        upload: UploadFile,
    ) -> dict:
        """Persist, parse, chunk, embed, and index one upload."""
        await self._validate_upload(upload)
        saved_path = await self.storage.save(user_id, upload)
        text = self.parser.parse(saved_path)
        repository = DocumentRepository(db_session)
        placeholder_document = repository.create(
            user_id=user_id,
            filename=upload.filename or saved_path.name,
            content_type=upload.content_type or "",
            storage_path=str(saved_path),
            chunk_count=0,
            status="processing",
        )
        try:
            document_scan = rag_governance_service.scan_document(text)
            if not document_scan["safe"]:
                repository.update_status(
                    placeholder_document,
                    status="quarantined",
                    chunk_count=0,
                )
                rag_governance_service.log_event(
                    event_type="document_quarantined",
                    user_id=user_id,
                    document_id=placeholder_document.id,
                    safe=False,
                    reason=document_scan["reason"],
                    metadata={"filename": placeholder_document.filename},
                )
                return self._document_payload(placeholder_document)

            chunks = self.chunker.chunk(text, document_id=str(placeholder_document.id))
            if not chunks:
                raise ValueError("Uploaded document does not contain extractable text.")

            chunk_safety = [
                rag_governance_service.chunk_safety_metadata(chunk.text)
                for chunk in chunks
            ]
            vectors = self.embeddings.embed([chunk.text for chunk in chunks])
            self.vector_store.add_chunks(
                user_id=user_id,
                chunks=chunks,
                embeddings=vectors,
                document_id=placeholder_document.id,
                filename=placeholder_document.filename,
                safety_metadata=chunk_safety,
            )
            repository.update_status(
                placeholder_document,
                status="indexed",
                chunk_count=len(chunks),
            )
            rag_governance_service.log_event(
                event_type="document_indexed",
                user_id=user_id,
                document_id=placeholder_document.id,
                safe=True,
                metadata={
                    "filename": placeholder_document.filename,
                    "chunk_count": len(chunks),
                },
            )
        except Exception:
            repository.update_status(placeholder_document, status="failed", chunk_count=0)
            raise

        return {
            "document_id": placeholder_document.id,
            "filename": placeholder_document.filename,
            "status": placeholder_document.status,
            "chunk_count": placeholder_document.chunk_count,
        }

    def get_document(
        self,
        db_session: Session,
        user_id: int,
        document_id: int,
    ) -> dict | None:
        """Return one document with chunk metadata."""
        document = DocumentRepository(db_session).get_by_user(user_id, document_id)
        if not document:
            return None
        return self._document_payload(document)

    def list_chunks(
        self,
        user_id: int,
        document_id: int,
    ) -> list[dict]:
        """Return chunks for one indexed document."""
        return self.vector_store.list_chunks(user_id=user_id, document_id=document_id)

    def delete_document(
        self,
        db_session: Session,
        user_id: int,
        document_id: int,
    ) -> bool:
        """Delete document metadata, source file, and vector chunks."""
        repository = DocumentRepository(db_session)
        document = repository.get_by_user(user_id, document_id)
        if not document:
            return False

        self.vector_store.remove_document(
            user_id=user_id,
            document_id=document.id,
            embedding_provider=self.embeddings,
        )
        self.storage.delete(document.storage_path)
        repository.delete(document)
        rag_governance_service.log_event(
            event_type="document_deleted",
            user_id=user_id,
            document_id=document.id,
            safe=True,
            metadata={"filename": document.filename},
        )
        return True

    def reindex_document(
        self,
        db_session: Session,
        user_id: int,
        document_id: int,
    ) -> dict | None:
        """Re-parse a stored document and rebuild its vector chunks."""
        repository = DocumentRepository(db_session)
        document = repository.get_by_user(user_id, document_id)
        if not document:
            return None

        source_path = self.storage.resolve_path(document.storage_path)
        if not source_path.exists():
            repository.update_status(document, status="missing", chunk_count=0)
            raise ValueError("Stored document file is missing.")

        repository.update_status(document, status="processing", chunk_count=0)
        self.vector_store.remove_document(
            user_id=user_id,
            document_id=document.id,
            embedding_provider=self.embeddings,
        )
        try:
            text = self.parser.parse(source_path)
            document_scan = rag_governance_service.scan_document(text)
            if not document_scan["safe"]:
                repository.update_status(document, status="quarantined", chunk_count=0)
                rag_governance_service.log_event(
                    event_type="document_quarantined",
                    user_id=user_id,
                    document_id=document.id,
                    safe=False,
                    reason=document_scan["reason"],
                    metadata={"filename": document.filename, "operation": "reindex"},
                )
                return self._document_payload(document)

            chunks = self.chunker.chunk(text, document_id=str(document.id))
            if not chunks:
                raise ValueError("Stored document does not contain extractable text.")

            chunk_safety = [
                rag_governance_service.chunk_safety_metadata(chunk.text)
                for chunk in chunks
            ]
            vectors = self.embeddings.embed([chunk.text for chunk in chunks])
            self.vector_store.add_chunks(
                user_id=user_id,
                chunks=chunks,
                embeddings=vectors,
                document_id=document.id,
                filename=document.filename,
                safety_metadata=chunk_safety,
            )
            repository.update_status(document, status="indexed", chunk_count=len(chunks))
            rag_governance_service.log_event(
                event_type="document_indexed",
                user_id=user_id,
                document_id=document.id,
                safe=True,
                metadata={
                    "filename": document.filename,
                    "chunk_count": len(chunks),
                    "operation": "reindex",
                },
            )
        except Exception:
            repository.update_status(document, status="failed", chunk_count=0)
            raise

        return self._document_payload(document)

    def retrieve(
        self,
        user_id: int,
        query: str,
        top_k: int | None = None,
    ) -> list[dict]:
        """Retrieve relevant chunks for a query."""
        results = self.retriever.retrieve(user_id=user_id, query=query, top_k=top_k)
        rag_governance_service.log_event(
            event_type="retrieval",
            user_id=user_id,
            safe=True,
            query=query,
            result_count=len(results),
            metadata={
                "document_ids": sorted(
                    {
                        result.get("document_id")
                        for result in results
                        if result.get("document_id") is not None
                    }
                )
            },
        )
        return results

    def storage_manifest(
        self,
        db_session: Session,
        user_id: int,
    ) -> dict:
        """Return user-scoped document and vector storage inventory."""
        documents = DocumentRepository(db_session).list_by_user(user_id)
        return {
            "backend": getattr(self.storage, "backend_name", "unknown"),
            "retention_days": settings.STORAGE_RETENTION_DAYS,
            "upload_storage": self.storage.user_manifest(user_id),
            "vector_store": self.vector_store.manifest(user_id),
            "documents": {
                "count": len(documents),
                "by_status": self._count_by_status(documents),
            },
        }

    def backup_user_storage(
        self,
        db_session: Session,
        user_id: int,
    ) -> dict:
        """Create a local backup of user uploads and FAISS index files."""
        backup_root = (
            Path(settings.STORAGE_BACKUP_PATH)
            / f"user-{user_id}"
            / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        )
        backup_root.mkdir(parents=True, exist_ok=True)
        upload_backup = self.storage.backup_user(user_id, backup_root)
        vector_backup = self.vector_store.backup_user_index(user_id, backup_root)
        manifest = self.storage_manifest(db_session=db_session, user_id=user_id)
        manifest["backup_path"] = str(backup_root)

        manifest_path = backup_root / "storage_manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=True, indent=2, default=str),
            encoding="utf-8",
        )

        rag_governance_service.log_event(
            event_type="storage_backup_created",
            user_id=user_id,
            safe=True,
            metadata={
                "backup_path": str(backup_root),
                "upload_object_count": upload_backup["object_count"],
                "vector_file_count": vector_backup["file_count"],
            },
        )
        return {
            "status": "ok",
            "backup_path": str(backup_root),
            "manifest_path": str(manifest_path),
            "upload_backup": upload_backup,
            "vector_backup": vector_backup,
            "retention_days": settings.STORAGE_RETENTION_DAYS,
        }

    async def _validate_upload(self, upload: UploadFile) -> None:
        filename = upload.filename or ""
        suffix = Path(filename).suffix.lower()
        allowed = {extension.lower() for extension in settings.ALLOWED_UPLOAD_EXTENSIONS}
        if suffix not in allowed:
            raise ValueError(
                f"Unsupported file type. Allowed types: {', '.join(sorted(allowed))}."
            )

        size = getattr(upload, "size", None)
        if size is None and getattr(upload, "file", None) is not None:
            current_position = upload.file.tell()
            upload.file.seek(0, 2)
            size = upload.file.tell()
            upload.file.seek(current_position)
        if size is not None and int(size) > settings.MAX_UPLOAD_BYTES:
            raise ValueError("Uploaded document is too large.")

    def _document_payload(self, document: UploadedDocument) -> dict:
        return {
            "document_id": document.id,
            "filename": document.filename,
            "content_type": document.content_type,
            "status": document.status,
            "chunk_count": document.chunk_count,
            "created_at": document.created_at,
        }

    def _count_by_status(self, documents: list[UploadedDocument]) -> dict:
        counts: dict[str, int] = {}
        for document in documents:
            counts[document.status] = counts.get(document.status, 0) + 1
        return counts


rag_service = RagService()
