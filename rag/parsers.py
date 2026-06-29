# ─────────────────────────────────────────────────────────────────────────────
# parsers.py
#
# Responsibilities:
#   • Extract text from TXT, PDF, and DOCX documents
#   • Keep parser dependencies isolated
#   • Return normalized text for chunking
# ─────────────────────────────────────────────────────────────────────────────

from pathlib import Path


class DocumentParser:
    """Document text extraction service."""

    SUPPORTED_SUFFIXES = {".txt", ".pdf", ".docx"}

    def parse(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".txt":
            return path.read_text(encoding="utf-8", errors="ignore")
        if suffix == ".pdf":
            return self._parse_pdf(path)
        if suffix == ".docx":
            return self._parse_docx(path)
        raise ValueError(f"Unsupported file type: {suffix}")

    def _parse_pdf(self, path: Path) -> str:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    def _parse_docx(self, path: Path) -> str:
        from docx import Document

        document = Document(str(path))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)


document_parser = DocumentParser()

