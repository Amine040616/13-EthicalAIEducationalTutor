# ─────────────────────────────────────────────────────────────────────────────
# retriever.py
#
# Responsibilities:
#   • Embed queries
#   • Search FAISS indexes
#   • Return ranked document chunks
# ─────────────────────────────────────────────────────────────────────────────

from config.settings import settings
from rag.embeddings import LocalEmbeddingProvider, embedding_provider
from rag.vector_store import FaissVectorStore, faiss_vector_store


class Retriever:
    """Semantic retriever for uploaded user documents."""

    def __init__(
        self,
        embeddings: LocalEmbeddingProvider = embedding_provider,
        vector_store: FaissVectorStore = faiss_vector_store,
    ) -> None:
        self.embeddings = embeddings
        self.vector_store = vector_store

    def retrieve(
        self,
        user_id: int,
        query: str,
        top_k: int | None = None,
    ) -> list[dict]:
        """Return ranked chunks for a query."""
        query_embedding = self.embeddings.embed([query])
        return self.vector_store.search(
            user_id=user_id,
            query_embedding=query_embedding,
            top_k=top_k or settings.RAG_TOP_K,
        )


retriever = Retriever()

