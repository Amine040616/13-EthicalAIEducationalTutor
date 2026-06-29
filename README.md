# Ethical AI Educational Tutor

FastAPI-based educational tutor powered by Groq's Llama 3.3 70B model. The app includes JWT authentication, role-aware profiles, server-enforced safeguards, repository-backed persistence, input and output filtering, refusal responses, audit logging, rate limiting, and a simple browser chat UI.

## Features

- Educational tutoring chat endpoint
- Local user registration and login
- JWT access and refresh tokens
- Role-aware profiles: student, teacher, researcher
- Protected chat and session endpoints
- SaaS workspace shell with sidebar, chat, and insight panel
- Conversation reset and JSON/TXT export controls
- Server-side safety enforcement
- STRICT and BALANCED safety levels
- Risk scoring and dashboard metrics
- JSONL safety audit events
- Prometheus-compatible `/metrics` endpoint
- Request timing headers
- LLM token and estimated cost metrics hooks
- Document upload foundation for TXT, PDF, and DOCX files
- Local sentence-transformer embeddings
- User-scoped FAISS vector indexes
- Authenticated RAG document list and semantic search endpoints
- LangChain runnable wrappers for tutor and RAG flows
- JWT-protected LangServe endpoints under `/langserve/tutor` and `/langserve/rag`
- Authenticated analytics dashboard with topic tracking, learning metrics, audit summary, and usage trends
- RAG answer synthesis with opt-in grounded chat responses and source citations
- Document management for detail, chunks, delete, re-index, and upload validation
- RAG governance with prompt-injection quarantine, chunk safety metadata, retrieval audit logs, and dashboard metrics
- Enterprise analytics with topic trends, RAG usage, document usage, token/cost summaries, and JSON/CSV export
- Role-gated admin console APIs and UI panel for platform users, documents, safety, RAG, storage, and monitoring state
- Input and output safety filters
- Optional semantic safety classifier through Groq
- Refusal responses for unsafe requests
- SQLAlchemy persistence with SQLite now and PostgreSQL-ready configuration
- Session clearing endpoint
- SlowAPI rate limiting
- Environment-driven CORS
- Security headers middleware
- Trusted host enforcement, request size limits, readiness checks, and production startup validation
- Browser chat UI with safe text rendering
- Starter pytest suite

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create a `.env` file from `.env.example` and add your Groq API key.

```bash
copy .env.example .env
```

4. Run the app.

```bash
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000` in your browser.

Register or login before using the chat. The browser stores the access and refresh tokens in `localStorage` for the demo UI.

## Demo Admin Access

Public registration intentionally does not expose the `admin` role. For local demo/testing, register a normal user first, then promote it from your IDE terminal:

```bash
python scripts/promote_admin.py admin@example.com
```

After promotion, log out in the browser and log in again so the JWT token includes the admin role.

## Tests

```bash
pytest -q
```

## Configuration

Important environment variables:

- `GROQ_API_KEY`: Required Groq API key.
- `GROQ_MODEL`: Groq model name. Defaults to `llama-3.3-70b-versatile`.
- `APP_ENV`: Runtime environment. Set to `production` to enable strict production startup validation.
- `ENFORCE_PRODUCTION_CONFIG`: Fails production startup when critical hardening checks fail.
- `ENABLE_SAFEGUARD`: Enables server-side safety checks. Defaults to `true`.
- `ENABLE_SEMANTIC_SAFETY`: Uses Groq for semantic safety classification. Defaults to `true`.
- `RATE_LIMIT`: Chat endpoint rate limit. Defaults to `5/minute`.
- `ALLOWED_HOSTS`: Comma-separated hostnames accepted by TrustedHostMiddleware.
- `MAX_REQUEST_BYTES`: Maximum accepted HTTP request size in bytes.
- `MAX_HISTORY_MESSAGES`: Maximum messages kept per session. Defaults to `10`.
- `DATABASE_URL`: SQLAlchemy database URL. Defaults to `sqlite:///data/edtut.sqlite3`.
- `ALLOWED_ORIGINS`: Comma-separated browser origins allowed by CORS.
- `JWT_SECRET_KEY`: Secret key used to sign local JWTs. Set a long random value.
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token lifetime. Defaults to `30`.
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token lifetime. Defaults to `7`.
- `GROQ_INPUT_COST_PER_1M_TOKENS`: Estimated input token cost per 1M tokens.
- `GROQ_OUTPUT_COST_PER_1M_TOKENS`: Estimated output token cost per 1M tokens.
- `STORAGE_BACKEND`: Document storage backend. Defaults to `local`; S3-compatible settings are reserved for a later adapter.
- `UPLOAD_STORAGE_PATH`: Local path for uploaded source documents.
- `STORAGE_BACKUP_PATH`: Local path where storage and FAISS backups are written.
- `STORAGE_RETENTION_DAYS`: Retention target for uploaded documents and storage backups.
- `S3_BUCKET`, `S3_PREFIX`, `S3_ENDPOINT_URL`: Reserved S3-compatible storage configuration.
- `MAX_UPLOAD_BYTES`: Maximum accepted upload size in bytes.
- `ALLOWED_UPLOAD_EXTENSIONS`: Comma-separated document extensions accepted for upload.
- `FAISS_INDEX_PATH`: Local path for FAISS indexes and chunk metadata.
- `EMBEDDING_MODEL_NAME`: Local SentenceTransformers model used for RAG embeddings.
- `EMBEDDING_CACHE_PATH`: Local cache path for downloaded embedding models.
- `RAG_CHUNK_SIZE`: Character chunk size for indexed documents.
- `RAG_CHUNK_OVERLAP`: Character overlap between adjacent chunks.
- `RAG_TOP_K`: Default number of chunks returned by RAG search.

## Production Storage

RAG document storage is behind an adapter contract. The current implementation is local filesystem storage, with user-scoped upload directories and user-scoped FAISS index folders. S3-compatible fields are present in configuration so the object-storage adapter can be added without changing RAG service callers.

Authenticated users can inspect their storage state through `GET /rag/storage/manifest` and create a local backup through `POST /rag/storage/backups`. A backup copies uploaded source documents, FAISS index files, FAISS metadata, and a storage manifest under `STORAGE_BACKUP_PATH`.

Restore procedure today is operator-driven: copy the backed-up upload files back under `UPLOAD_STORAGE_PATH`, copy the backed-up FAISS files back under `FAISS_INDEX_PATH`, and keep database document rows aligned with the restored source files. The FAISS store also has `restore_user_index(...)` for controlled maintenance scripts.

## Production Hardening

Set `APP_ENV=production` before deployment. Startup validation then fails fast if critical controls are unsafe: default token signing secret, wildcard CORS, wildcard trusted hosts, or disabled safeguards. The `/readiness` endpoint exposes non-secret readiness checks for deployment probes and operator review.

The app enforces `ALLOWED_HOSTS` through TrustedHostMiddleware, rejects oversized HTTP requests with `413`, and attaches browser security headers including CSP, frame protection, MIME sniffing protection, referrer policy, permissions policy, and cross-domain policy.

## Demo Limitations

- Conversation memory is stored through SQLAlchemy. SQLite is suitable for a demo or single-process app; production should use PostgreSQL through `DATABASE_URL` and stronger session ownership controls.
- Demo tokens are stored in browser `localStorage`; production should consider secure cookies or a hardened frontend token strategy.
- Blocked prompts are written to `logs/blocked_requests.log` for auditability. Treat these logs as sensitive user data and define retention/privacy rules before using this beyond a demo.
- Safety governance events are written to `logs/safety_audit.jsonl` and surfaced through the authenticated safety dashboard.
- Analytics are computed from persisted conversation rows and safety audit events. The current topic tracker is deterministic keyword-based and designed as a foundation for a later model-assisted taxonomy.
- Enterprise analytics are available at `/analytics/enterprise/dashboard` and can be exported from `/analytics/enterprise/export?format=json` or `/analytics/enterprise/export?format=csv`.
- Admin console endpoints are available under `/admin/...` and require a user whose database role is `admin`.
- Monitoring setup notes live in `monitoring/README.md`.
- RAG uploads and FAISS indexes are stored on local disk by default. Configure retention through `STORAGE_RETENTION_DAYS`; production deployments should pair this with scheduled cleanup and managed backup policy.
- RAG-grounded chat is opt-in from the workspace toggle or `use_rag=true` in the chat payload. Retrieved source citations are returned separately in the API response for deterministic provenance.
- Document management endpoints are user-scoped. Deleting a document removes its local source file, metadata row, and FAISS chunks; re-indexing rebuilds chunks from the original stored file.
- RAG governance events are written to `logs/rag_audit.jsonl`. Documents containing prompt-injection instructions are quarantined and excluded from retrieval.
