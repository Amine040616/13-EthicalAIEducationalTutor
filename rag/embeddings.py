# ─────────────────────────────────────────────────────────────────────────────
# embeddings.py
#
# Responsibilities:
#   • Generate local sentence-transformer embeddings
#   • Normalize embeddings for FAISS similarity search
#   • Allow tests to inject deterministic embedding providers
# ─────────────────────────────────────────────────────────────────────────────

from pathlib import Path
import os

import numpy as np

from config.settings import settings


class LocalEmbeddingProvider:
    """SentenceTransformers-backed local embedding provider."""

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or settings.EMBEDDING_MODEL_NAME
        self._model = None

    @property
    def model(self):
        if self._model is None:
            cache_path = Path(settings.EMBEDDING_CACHE_PATH)
            cache_path.mkdir(parents=True, exist_ok=True)
            os.environ.setdefault("HF_HOME", str(cache_path.resolve()))
            os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", str(cache_path.resolve()))

            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, texts: list[str]) -> np.ndarray:
        """Return normalized float32 embeddings."""
        if not texts:
            return np.zeros((0, 384), dtype="float32")

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        return np.asarray(vectors, dtype="float32")


embedding_provider = LocalEmbeddingProvider()
