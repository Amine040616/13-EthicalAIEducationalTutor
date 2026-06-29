from pydantic import BaseModel, Field


class LangTutorInput(BaseModel):
    """LangServe tutor invocation payload."""

    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    safety_level: str = Field(default="STRICT", pattern="^(STRICT|BALANCED|strict|balanced)$")
    use_rag: bool = False
    rag_top_k: int | None = Field(default=None, ge=1, le=20)


class LangTutorOutput(BaseModel):
    """LangServe tutor invocation result."""

    session_id: str
    response: str
    safe: bool
    reason: str
    risk_score: int
    risk_level: str
    safety_level: str
    citations: list[dict] = Field(default_factory=list)


class LangRagSearchInput(BaseModel):
    """LangServe RAG retrieval payload."""

    query: str = Field(..., min_length=1)
    top_k: int | None = Field(default=None, ge=1, le=20)


class LangRagSearchResult(BaseModel):
    """One retrieved RAG chunk."""

    document_id: int
    filename: str
    chunk_id: str
    chunk_index: int
    score: float
    text: str


class LangRagSearchOutput(BaseModel):
    """LangServe RAG retrieval result."""

    query: str
    results: list[LangRagSearchResult]
