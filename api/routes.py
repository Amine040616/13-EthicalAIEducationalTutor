# ─────────────────────────────────────────────────────────────────────────────
# routes.py
#
# Responsibilities:
#   • Define FastAPI endpoints
#   • Authenticate users with local JWT
#   • Protect chat and session routes
#   • Call TutorService
#   • Handle request/response formatting
#   • Provide health check endpoint
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy.orm import Session

from api.schemas import (
    AdminDocumentRow,
    AdminStorageManifestResponse,
    AdminSummaryResponse,
    AdminUserRow,
    ChatRequest,
    ChatResponse,
    AnalyticsDashboardResponse,
    ConversationHistoryResponse,
    ConversationMessageResponse,
    ConversationSummary,
    DocumentChunk,
    DocumentDetail,
    DocumentSummary,
    EnterpriseAnalyticsResponse,
    DocumentUploadResponse,
    HealthResponse,
    LoginRequest,
    MessageResponse,
    RagSearchRequest,
    RagSearchResponse,
    RagGovernanceDashboardResponse,
    RefreshTokenRequest,
    RegisterRequest,
    SafetyDashboardResponse,
    StorageBackupResponse,
    StorageManifestResponse,
    TokenResponse,
    UserProfile,
)
from config.settings import settings
from core.dependencies import get_admin_user, get_current_user, get_database_session
from database.document_repository import DocumentRepository
from database.models import User
from database.session_repository import SessionRepository
from database.user_repository import UserRepository
from rag.rag_service import rag_service
from rag.governance import rag_governance_service
from services.admin_service import admin_service
from services.analytics_service import analytics_service
from services.audit_service import audit_service
from services.auth_service import auth_service
from services.memory_service import memory_service
from services.tutor_service import tutor_service
from utils.limiter import limiter
from utils.logger import app_logger


router = APIRouter()


def build_user_profile(user: User) -> UserProfile:
    """Convert a database user into a public profile."""
    return UserProfile(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
    )


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Simple health check endpoint."""
    app_logger.info("Health check called")
    return HealthResponse(
        status="ok",
        message="AI Tutor API is running",
    )


@router.post("/auth/register", response_model=TokenResponse)
def register(
    payload: RegisterRequest,
    db_session: Session = Depends(get_database_session),
):
    """Register a new local user and return JWT tokens."""
    user = auth_service.register_user(
        db_session=db_session,
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        role=payload.role,
    )
    return TokenResponse(**auth_service.issue_token_pair(user))


@router.post("/auth/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    db_session: Session = Depends(get_database_session),
):
    """Authenticate a local user and return JWT tokens."""
    user = auth_service.authenticate_user(
        db_session=db_session,
        email=payload.email,
        password=payload.password,
    )
    return TokenResponse(**auth_service.issue_token_pair(user))


@router.post("/auth/refresh", response_model=TokenResponse)
def refresh_token(
    payload: RefreshTokenRequest,
    db_session: Session = Depends(get_database_session),
):
    """Exchange a refresh token for a fresh token pair."""
    token_payload = auth_service.verify_token(
        payload.refresh_token,
        expected_type="refresh",
    )
    user = UserRepository(db_session).get_by_id(int(token_payload["sub"]))
    if not user:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
        )
    return TokenResponse(**auth_service.issue_token_pair(user))


@router.post("/auth/logout", response_model=MessageResponse)
def logout(current_user: User = Depends(get_current_user)):
    """Client-side logout endpoint for token disposal workflows."""
    return MessageResponse(
        status="ok",
        message=f"User {current_user.email} logged out.",
    )


@router.get("/users/me", response_model=UserProfile)
def get_me(current_user: User = Depends(get_current_user)):
    """Return authenticated user profile."""
    return build_user_profile(current_user)


@router.get("/admin/summary", response_model=AdminSummaryResponse)
def admin_summary(
    days: int = 30,
    _admin_user: User = Depends(get_admin_user),
    db_session: Session = Depends(get_database_session),
):
    """Return platform-level admin console summary."""
    return AdminSummaryResponse(
        **admin_service.summary(
            db_session=db_session,
            days=days,
        )
    )


@router.get("/admin/users", response_model=list[AdminUserRow])
def admin_users(
    limit: int = 100,
    _admin_user: User = Depends(get_admin_user),
    db_session: Session = Depends(get_database_session),
):
    """Return users for admin review."""
    return [
        AdminUserRow(**user)
        for user in admin_service.list_users(
            db_session=db_session,
            limit=limit,
        )
    ]


@router.get("/admin/documents", response_model=list[AdminDocumentRow])
def admin_documents(
    limit: int = 100,
    _admin_user: User = Depends(get_admin_user),
    db_session: Session = Depends(get_database_session),
):
    """Return uploaded documents across users for admin review."""
    return [
        AdminDocumentRow(**document)
        for document in admin_service.list_documents(
            db_session=db_session,
            limit=limit,
        )
    ]


@router.get("/admin/storage", response_model=AdminStorageManifestResponse)
def admin_storage(
    limit: int = 100,
    _admin_user: User = Depends(get_admin_user),
    db_session: Session = Depends(get_database_session),
):
    """Return user-scoped storage manifests for admin operations."""
    return AdminStorageManifestResponse(
        users=admin_service.storage_manifests(
            db_session=db_session,
            limit=limit,
        )
    )


@router.post("/chat", response_model=ChatResponse)
@limiter.limit(settings.RATE_LIMIT)
def chat(
    request: Request,
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """Main protected chat endpoint for AI tutor."""
    app_logger.info(
        f"Chat request received | session={payload.session_id} "
        f"| user={current_user.email}"
    )

    result = tutor_service.generate_answer(
        session_id=f"{current_user.id}:{payload.session_id}",
        user_message=payload.message,
        safety_enabled=settings.ENABLE_SAFEGUARD,
        user_role=current_user.role,
        safety_level=payload.safety_level,
        user_id=current_user.id,
        use_rag=payload.use_rag,
        rag_top_k=payload.rag_top_k,
    )

    return ChatResponse(
        session_id=payload.session_id,
        response=result["response"],
        safe=result["safe"],
        reason=result["reason"],
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        safety_level=result["safety_level"],
        citations=result.get("citations", []),
    )


@router.delete("/sessions/{session_id}", response_model=MessageResponse)
def clear_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    """Clear conversation memory for one authenticated user's session."""
    memory_service.clear_history(f"{current_user.id}:{session_id}")
    return MessageResponse(
        status="ok",
        message="Session history cleared",
    )


@router.get("/sessions", response_model=list[ConversationSummary])
def list_sessions(
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """List previous conversations for the authenticated user."""
    sessions = SessionRepository(db_session).list_by_user(
        user_id=current_user.id,
        limit=limit,
    )
    return [
        ConversationSummary(
            session_id=session.session_id.split(":", 1)[-1],
            title=session.title,
            created_at=session.created_at,
        )
        for session in sessions
    ]


@router.get("/sessions/{session_id}", response_model=ConversationHistoryResponse)
def get_session_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Return one previous conversation for the authenticated user."""
    scoped_session_id = f"{current_user.id}:{session_id}"
    repository = SessionRepository(db_session)
    session = repository.get_or_create(scoped_session_id, user_id=current_user.id)
    messages = memory_service.get_history(scoped_session_id)
    return ConversationHistoryResponse(
        session_id=session_id,
        title=session.title,
        messages=[ConversationMessageResponse(**message) for message in messages],
    )


@router.get("/sessions/{session_id}/export")
def export_session(
    session_id: str,
    format: str = "json",
    current_user: User = Depends(get_current_user),
):
    """Export one authenticated user's conversation as JSON or TXT."""
    scoped_session_id = f"{current_user.id}:{session_id}"
    history = memory_service.get_history(scoped_session_id)

    if format.lower() == "txt":
        lines = [
            f"Session: {session_id}",
            f"User: {current_user.email}",
            "",
        ]
        lines.extend(
            f"{message['role'].upper()}: {message['content']}"
            for message in history
        )
        return PlainTextResponse(
            "\n".join(lines),
            headers={
                "Content-Disposition": f'attachment; filename="{session_id}.txt"',
            },
        )

    return JSONResponse(
        {
            "session_id": session_id,
            "user": current_user.email,
            "messages": history,
        },
        headers={
            "Content-Disposition": f'attachment; filename="{session_id}.json"',
        },
    )


@router.post("/rag/documents", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Upload and index a document for authenticated semantic retrieval."""
    try:
        result = await rag_service.ingest_upload(
            db_session=db_session,
            user_id=current_user.id,
            upload=file,
        )
        return DocumentUploadResponse(**result)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        app_logger.exception(f"Document ingestion failed | user={current_user.email}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document ingestion failed.",
        ) from exc


@router.get("/rag/documents", response_model=list[DocumentSummary])
def list_documents(
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """List uploaded documents for the authenticated user."""
    documents = DocumentRepository(db_session).list_by_user(current_user.id)
    return [
        DocumentSummary(
            document_id=document.id,
            filename=document.filename,
            status=document.status,
            chunk_count=document.chunk_count,
            created_at=document.created_at,
        )
        for document in documents
    ]


@router.get("/rag/documents/{document_id}", response_model=DocumentDetail)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Return one uploaded document for the authenticated user."""
    document = rag_service.get_document(
        db_session=db_session,
        user_id=current_user.id,
        document_id=document_id,
    )
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )
    return DocumentDetail(**document)


@router.get("/rag/documents/{document_id}/chunks", response_model=list[DocumentChunk])
def list_document_chunks(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Return indexed chunks for one uploaded document."""
    document = rag_service.get_document(
        db_session=db_session,
        user_id=current_user.id,
        document_id=document_id,
    )
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )
    return [
        DocumentChunk(
            chunk_id=chunk["chunk_id"],
            chunk_index=chunk["chunk_index"],
            text=chunk["text"],
            filename=chunk["filename"],
            safety=chunk.get("safety", {}),
        )
        for chunk in rag_service.list_chunks(
            user_id=current_user.id,
            document_id=document_id,
        )
    ]


@router.delete("/rag/documents/{document_id}", response_model=MessageResponse)
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Delete one uploaded document and its indexed chunks."""
    deleted = rag_service.delete_document(
        db_session=db_session,
        user_id=current_user.id,
        document_id=document_id,
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )
    return MessageResponse(status="ok", message="Document deleted.")


@router.post("/rag/documents/{document_id}/reindex", response_model=DocumentDetail)
def reindex_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Re-index a stored document from its original file."""
    try:
        document = rag_service.reindex_document(
            db_session=db_session,
            user_id=current_user.id,
            document_id=document_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )
    return DocumentDetail(**document)


@router.post("/rag/search", response_model=RagSearchResponse)
def search_documents(
    payload: RagSearchRequest,
    current_user: User = Depends(get_current_user),
):
    """Search authenticated user's uploaded document chunks."""
    results = rag_service.retrieve(
        user_id=current_user.id,
        query=payload.query,
        top_k=payload.top_k,
    )
    return RagSearchResponse(query=payload.query, results=results)


@router.get("/rag/governance/dashboard", response_model=RagGovernanceDashboardResponse)
def rag_governance_dashboard(
    current_user: User = Depends(get_current_user),
):
    """Return RAG governance events for the authenticated user."""
    return RagGovernanceDashboardResponse(
        **rag_governance_service.dashboard_summary(user_id=current_user.id)
    )


@router.get("/rag/storage/manifest", response_model=StorageManifestResponse)
def rag_storage_manifest(
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Return user-scoped upload and vector storage inventory."""
    return StorageManifestResponse(
        **rag_service.storage_manifest(
            db_session=db_session,
            user_id=current_user.id,
        )
    )


@router.post("/rag/storage/backups", response_model=StorageBackupResponse)
def create_rag_storage_backup(
    current_user: User = Depends(get_current_user),
    db_session: Session = Depends(get_database_session),
):
    """Create a local backup for the authenticated user's RAG storage."""
    return StorageBackupResponse(
        **rag_service.backup_user_storage(
            db_session=db_session,
            user_id=current_user.id,
        )
    )


@router.get("/safety/dashboard", response_model=SafetyDashboardResponse)
def safety_dashboard(
    safety_level: str = "STRICT",
    current_user: User = Depends(get_current_user),
):
    """Return safety dashboard metrics for the authenticated user."""
    return SafetyDashboardResponse(
        **audit_service.dashboard_summary(
            user_id=current_user.id,
            current_safety_level=safety_level.upper(),
        )
    )


@router.get("/analytics/dashboard", response_model=AnalyticsDashboardResponse)
def analytics_dashboard(
    days: int = 14,
    current_user: User = Depends(get_current_user),
):
    """Return learning, topic, audit, and usage analytics for the user."""
    return AnalyticsDashboardResponse(
        **analytics_service.dashboard_summary(
            user_id=current_user.id,
            days=days,
        )
    )


@router.get("/analytics/enterprise/dashboard", response_model=EnterpriseAnalyticsResponse)
def enterprise_analytics_dashboard(
    days: int = 30,
    current_user: User = Depends(get_current_user),
):
    """Return enterprise learning, RAG, document, and cost analytics."""
    return EnterpriseAnalyticsResponse(
        **analytics_service.enterprise_summary(
            user_id=current_user.id,
            days=days,
        )
    )


@router.get("/analytics/enterprise/export")
def enterprise_analytics_export(
    format: str = "json",
    days: int = 30,
    current_user: User = Depends(get_current_user),
):
    """Export enterprise analytics as JSON or CSV."""
    exported = analytics_service.enterprise_export(
        user_id=current_user.id,
        days=days,
        format=format,
    )
    if format.lower() == "csv":
        return PlainTextResponse(
            str(exported),
            media_type="text/csv",
            headers={
                "Content-Disposition": 'attachment; filename="enterprise-analytics.csv"',
            },
        )
    return JSONResponse(exported)
