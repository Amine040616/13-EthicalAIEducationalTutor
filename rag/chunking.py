# ─────────────────────────────────────────────────────────────────────────────
# chunking.py
#
# Responsibilities:
#   • Split parsed document text into overlapping chunks
#   • Preserve chunk order
#   • Keep chunks large enough for semantic retrieval
# ─────────────────────────────────────────────────────────────────────────────

from dataclasses import dataclass

from config.settings import settings


@dataclass
class TextChunk:
    """One chunk of document text."""

    chunk_id: str
    text: str
    index: int


class TextChunker:
    """Overlapping character-based chunker."""

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ) -> None:
        self.chunk_size = chunk_size or settings.RAG_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.RAG_CHUNK_OVERLAP

    def chunk(self, text: str, document_id: str) -> list[TextChunk]:
        """Split text into overlapping chunks."""
        normalized = " ".join(text.split())
        if not normalized:
            return []

        chunks: list[TextChunk] = []
        start = 0
        index = 0
        step = max(1, self.chunk_size - self.chunk_overlap)

        while start < len(normalized):
            chunk_text = normalized[start:start + self.chunk_size].strip()
            if chunk_text:
                chunks.append(
                    TextChunk(
                        chunk_id=f"{document_id}:{index}",
                        text=chunk_text,
                        index=index,
                    )
                )
            index += 1
            start += step

        return chunks


text_chunker = TextChunker()

