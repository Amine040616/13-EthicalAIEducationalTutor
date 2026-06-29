# ─────────────────────────────────────────────────────────────────────────────
# schemas.py
#
# Responsibilities:
#   • Define API request models
#   • Define API response models
#   • Ensure type safety for FastAPI
# ─────────────────────────────────────────────────────────────────────────────

from datetime import datetime

from pydantic import BaseModel, Field


# ── Chat Request ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    """
    Incoming user message payload.
    """

    session_id: str = Field(
        ...,
        description="Unique session identifier for memory tracking",
    )

    message: str = Field(
        ...,
        min_length=1,
        description="User input message",
    )

    safety_level: str = Field(
        default="STRICT",
        pattern="^(STRICT|BALANCED|strict|balanced)$",
        description="Safety policy level for this request",
    )

    use_rag: bool = Field(
        default=False,
        description="Use uploaded documents as grounding context",
    )

    rag_top_k: int | None = Field(
        default=None,
        ge=1,
        le=20,
        description="Optional number of retrieved chunks to use",
    )


# ── Chat Response ────────────────────────────────────────────────────────────

class ChatResponse(BaseModel):
    """
    Response returned to frontend.
    """

    session_id: str
    response: str
    safe: bool = True
    reason: str = ""
    risk_score: int = 0
    risk_level: str = "low"
    safety_level: str = "STRICT"
    citations: list[dict] = Field(default_factory=list)


# ── Health Response ──────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    message: str


# ── Auth Models ──────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    """
    New user registration payload.
    """

    email: str = Field(
        ...,
        description="User email address",
    )
    password: str = Field(
        ...,
        min_length=8,
        description="Plaintext password submitted over HTTPS",
    )
    full_name: str = Field(
        default="",
        description="Display name",
    )
    role: str = Field(
        default="student",
        pattern="^(student|teacher|researcher)$",
        description="User profile role",
    )


class LoginRequest(BaseModel):
    """
    User login payload.
    """

    email: str
    password: str


class RefreshTokenRequest(BaseModel):
    """
    Refresh token payload.
    """

    refresh_token: str


class TokenResponse(BaseModel):
    """
    JWT token response.
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserProfile(BaseModel):
    """
    Public user profile.
    """

    id: int
    email: str
    full_name: str
    role: str


class MessageResponse(BaseModel):
    """
    Generic status response.
    """

    status: str
    message: str


class ConversationMessageResponse(BaseModel):
    """One message in a conversation."""

    role: str
    content: str
    timestamp: str


class ConversationSummary(BaseModel):
    """One conversation available to the authenticated user."""

    session_id: str
    title: str
    created_at: datetime


class ConversationHistoryResponse(BaseModel):
    """Conversation history payload."""

    session_id: str
    title: str
    messages: list[ConversationMessageResponse]


class SafetyDashboardResponse(BaseModel):
    """
    Safety dashboard metrics for the authenticated user.
    """

    safe_questions: int
    blocked_questions: int
    current_safety_level: str
    latest_risk_score: int
    latest_risk_level: str
    top_block_reasons: dict
    recent_events: list[dict]


class DocumentUploadResponse(BaseModel):
    """Result returned after a document is indexed."""

    document_id: int
    filename: str
    status: str
    chunk_count: int


class DocumentSummary(BaseModel):
    """Authenticated user's uploaded document metadata."""

    document_id: int
    filename: str
    status: str
    chunk_count: int
    created_at: datetime


class DocumentDetail(DocumentSummary):
    """Detailed metadata for one uploaded document."""

    content_type: str = ""


class DocumentChunk(BaseModel):
    """One indexed document chunk."""

    chunk_id: str
    chunk_index: int
    text: str
    filename: str
    safety: dict = Field(default_factory=dict)


class RagSearchRequest(BaseModel):
    """Semantic search request over uploaded documents."""

    query: str = Field(..., min_length=1)
    top_k: int | None = Field(default=None, ge=1, le=20)


class RagSearchResult(BaseModel):
    """One retrieved document chunk."""

    document_id: int
    filename: str
    chunk_id: str
    chunk_index: int
    score: float
    text: str


class RagSearchResponse(BaseModel):
    """Semantic search response."""

    query: str
    results: list[RagSearchResult]


class AnalyticsDashboardResponse(BaseModel):
    """Analytics dashboard metrics for the authenticated user."""

    learning_metrics: dict
    topic_tracking: dict
    audit_dashboard: dict
    usage_trends: list[dict]


class EnterpriseAnalyticsResponse(BaseModel):
    """Enterprise analytics dashboard metrics."""

    overview: dict
    topic_trends: list[dict]
    rag_usage: dict
    document_usage: dict
    cost_and_tokens: dict
    exports: dict


class RagGovernanceDashboardResponse(BaseModel):
    """RAG governance dashboard metrics."""

    total_events: int
    quarantined_documents: int
    indexed_documents: int
    retrieval_events: int
    top_reasons: dict
    recent_events: list[dict]


class StorageManifestResponse(BaseModel):
    """User-scoped RAG storage inventory."""

    backend: str
    retention_days: int
    upload_storage: dict
    vector_store: dict
    documents: dict


class StorageBackupResponse(BaseModel):
    """User-scoped storage backup result."""

    status: str
    backup_path: str
    manifest_path: str
    upload_backup: dict
    vector_backup: dict
    retention_days: int


class AdminSummaryResponse(BaseModel):
    """Admin console platform summary."""

    overview: dict
    users: dict
    documents: dict
    safety: dict
    rag: dict
    storage: dict
    monitoring: dict


class AdminUserRow(BaseModel):
    """Admin-safe user row."""

    id: int
    email: str
    full_name: str
    role: str
    created_at: datetime


class AdminDocumentRow(BaseModel):
    """Admin document inventory row."""

    document_id: int
    user_id: int
    user_email: str
    filename: str
    content_type: str
    status: str
    chunk_count: int
    created_at: datetime


class AdminStorageManifestResponse(BaseModel):
    """Admin storage manifests for users."""

    users: list[dict]
