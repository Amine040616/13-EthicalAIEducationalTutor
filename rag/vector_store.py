# ─────────────────────────────────────────────────────────────────────────────
# vector_store.py
#
# Responsibilities:
#   • Store FAISS indexes per user
#   • Persist chunk metadata beside each index
#   • Search indexed chunks by vector similarity
# ─────────────────────────────────────────────────────────────────────────────

from datetime import datetime, timezone
from pathlib import Path
import json
import shutil

import numpy as np

from config.settings import settings
from rag.chunking import TextChunk


class FaissVectorStore:
    """User-scoped FAISS vector store."""

    def __init__(self, base_path: str | None = None) -> None:
        self.base_path = Path(base_path or settings.FAISS_INDEX_PATH)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def add_chunks(
        self,
        user_id: int,
        chunks: list[TextChunk],
        embeddings: np.ndarray,
        document_id: int,
        filename: str,
        safety_metadata: list[dict] | None = None,
    ) -> None:
        """Add chunks to a user-scoped FAISS index."""
        if not chunks:
            return

        import faiss

        index_path, metadata_path = self._paths(user_id)
        dimension = int(embeddings.shape[1])
        if index_path.exists():
            index = faiss.read_index(str(index_path))
        else:
            index = faiss.IndexFlatIP(dimension)

        metadata = self._read_metadata(metadata_path)
        start_position = len(metadata)
        index.add(embeddings)

        for offset, chunk in enumerate(chunks):
            chunk_safety = (
                safety_metadata[offset]
                if safety_metadata and offset < len(safety_metadata)
                else {"safe": True, "reason": "", "risk": "low"}
            )
            metadata.append(
                {
                    "vector_position": start_position + offset,
                    "chunk_id": chunk.chunk_id,
                    "document_id": document_id,
                    "filename": filename,
                    "text": chunk.text,
                    "chunk_index": chunk.index,
                    "safety": chunk_safety,
                }
            )

        faiss.write_index(index, str(index_path))
        metadata_path.write_text(
            json.dumps(metadata, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )

    def search(
        self,
        user_id: int,
        query_embedding: np.ndarray,
        top_k: int,
    ) -> list[dict]:
        """Search user index and return matching chunk metadata."""
        import faiss

        index_path, metadata_path = self._paths(user_id)
        if not index_path.exists() or not metadata_path.exists():
            return []

        index = faiss.read_index(str(index_path))
        metadata = self._read_metadata(metadata_path)
        scores, indexes = index.search(query_embedding, top_k)

        results: list[dict] = []
        for score, vector_index in zip(scores[0], indexes[0]):
            if vector_index < 0 or vector_index >= len(metadata):
                continue
            item = dict(metadata[vector_index])
            if item.get("safety", {}).get("safe") is False:
                continue
            item["score"] = float(score)
            results.append(item)

        return results

    def list_chunks(
        self,
        user_id: int,
        document_id: int | None = None,
    ) -> list[dict]:
        """Return persisted chunk metadata for one user."""
        _index_path, metadata_path = self._paths(user_id)
        metadata = self._read_metadata(metadata_path)
        if document_id is None:
            return metadata
        return [
            item
            for item in metadata
            if int(item.get("document_id", -1)) == int(document_id)
        ]

    def remove_document(
        self,
        user_id: int,
        document_id: int,
        embedding_provider=None,
    ) -> None:
        """Rebuild the user index without one document's chunks."""
        metadata = [
            item
            for item in self.list_chunks(user_id=user_id)
            if int(item.get("document_id", -1)) != int(document_id)
        ]
        self._rebuild_from_metadata(
            user_id=user_id,
            metadata=metadata,
            embedding_provider=embedding_provider,
        )

    def manifest(self, user_id: int) -> dict:
        """Return FAISS index lifecycle metadata for one user."""
        index_path, metadata_path = self._paths(user_id)
        metadata = self._read_metadata(metadata_path)
        paths = [path for path in [index_path, metadata_path] if path.exists()]
        total_bytes = sum(path.stat().st_size for path in paths)
        updated_at = None
        if paths:
            updated_at = datetime.fromtimestamp(
                max(path.stat().st_mtime for path in paths),
                tz=timezone.utc,
            ).isoformat()

        return {
            "base_path": str(self.base_path),
            "user_path": str(index_path.parent),
            "index_path": str(index_path),
            "metadata_path": str(metadata_path),
            "exists": index_path.exists() and metadata_path.exists(),
            "chunk_count": len(metadata),
            "document_ids": sorted(
                {
                    int(item["document_id"])
                    for item in metadata
                    if item.get("document_id") is not None
                }
            ),
            "size_bytes": total_bytes,
            "updated_at": updated_at,
        }

    def backup_user_index(self, user_id: int, destination_base: str | Path) -> dict:
        """Copy one user's FAISS index files to a backup folder."""
        index_path, metadata_path = self._paths(user_id)
        destination = Path(destination_base) / "faiss" / str(user_id)
        destination.mkdir(parents=True, exist_ok=True)

        copied = []
        for source in [index_path, metadata_path]:
            if not source.exists():
                continue
            target = destination / source.name
            shutil.copy2(source, target)
            copied.append(str(target))

        manifest = self.manifest(user_id)
        manifest["backup_destination"] = str(destination)
        manifest_path = destination / "manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )

        return {
            "source": str(index_path.parent),
            "destination": str(destination),
            "file_count": len(copied),
            "files": copied,
            "manifest_path": str(manifest_path),
        }

    def restore_user_index(self, user_id: int, source_base: str | Path) -> dict:
        """Restore one user's FAISS index files from a backup folder."""
        source = Path(source_base) / "faiss" / str(user_id)
        index_path, metadata_path = self._paths(user_id)
        restored = []
        for target in [index_path, metadata_path]:
            backup_file = source / target.name
            if not backup_file.exists():
                continue
            shutil.copy2(backup_file, target)
            restored.append(str(target))

        return {
            "source": str(source),
            "destination": str(index_path.parent),
            "file_count": len(restored),
            "files": restored,
        }

    def _rebuild_from_metadata(
        self,
        user_id: int,
        metadata: list[dict],
        embedding_provider=None,
    ) -> None:
        import faiss

        index_path, metadata_path = self._paths(user_id)
        if not metadata:
            if index_path.exists():
                index_path.unlink()
            if metadata_path.exists():
                metadata_path.unlink()
            return

        if embedding_provider is None:
            from rag.embeddings import embedding_provider as default_embedding_provider

            embedding_provider = default_embedding_provider

        texts = [item["text"] for item in metadata]
        embeddings = embedding_provider.embed(texts)
        index = faiss.IndexFlatIP(int(embeddings.shape[1]))
        index.add(embeddings)

        rebuilt_metadata = []
        for position, item in enumerate(metadata):
            copied = dict(item)
            copied["vector_position"] = position
            rebuilt_metadata.append(copied)

        faiss.write_index(index, str(index_path))
        metadata_path.write_text(
            json.dumps(rebuilt_metadata, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )

    def _paths(self, user_id: int) -> tuple[Path, Path]:
        user_path = self.base_path / str(user_id)
        user_path.mkdir(parents=True, exist_ok=True)
        return user_path / "index.faiss", user_path / "metadata.json"

    def _read_metadata(self, metadata_path: Path) -> list[dict]:
        if not metadata_path.exists():
            return []
        return json.loads(metadata_path.read_text(encoding="utf-8"))


faiss_vector_store = FaissVectorStore()
