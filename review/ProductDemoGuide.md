# EdTut AI Product Demo Guide

## 1. Product Positioning

EdTut AI is an enterprise-grade educational tutor platform powered by Groq Llama 3.3 70B. It combines secure chat, safety governance, persistent learning history, RAG document grounding, analytics, monitoring, and admin operations in one workspace.

The product can be presented as:

- A secure AI tutor for students, teachers, and researchers.
- A governed enterprise AI workspace with refusal, audit, and risk controls.
- A RAG-enabled learning assistant that answers from uploaded documents.
- An operationally ready platform with authentication, monitoring, storage controls, analytics, and admin visibility.

## 2. Full Feature Inventory

### Core Tutor

- FastAPI backend.
- Groq Llama 3.3 70B integration.
- Educational tutor prompt.
- Session-based chat.
- Persistent conversation memory.
- Conversation reset.
- JSON and TXT conversation export.
- Browser-based SaaS workspace UI.

### Authentication and Profiles

- Local username/password registration.
- JWT access and refresh tokens.
- Protected chat and session endpoints.
- Role-aware profiles:
  - `student`
  - `teacher`
  - `researcher`
  - `admin` through database role assignment.
- Logout endpoint.

### Safety and Governance

- Server-side input safety checks.
- Output safety checks.
- Refusal responses for unsafe content.
- Prompt injection detection.
- STRICT and BALANCED safety modes.
- Risk scoring.
- Risk level classification.
- Safety JSONL audit logs.
- Safety dashboard API.
- Safety dashboard UI panel.
- Blocked request counters.

### RAG and Document Intelligence

- TXT, PDF, and DOCX upload.
- Upload type validation.
- Upload size validation.
- Document parsing.
- Text chunking.
- Local sentence-transformer embeddings.
- User-scoped FAISS vector indexes.
- Semantic document search.
- RAG answer synthesis.
- Opt-in RAG grounding from the chat UI.
- Source citations returned with answers.
- Document detail endpoint.
- Document chunk endpoint.
- Document delete.
- Document re-index.
- Prompt-injection quarantine for unsafe documents.
- RAG governance audit logs.
- RAG governance dashboard.

### LangChain and LangServe

- LangChain runnable wrappers for tutor flow.
- LangChain runnable wrappers for RAG flow.
- JWT-protected LangServe endpoints.
- `/langserve/tutor`
- `/langserve/rag`

### Analytics

- Topic tracking.
- Learning metrics.
- Usage trends.
- Audit dashboard.
- Enterprise analytics dashboard.
- RAG usage trends.
- Document usage analytics.
- Token and cost summary hooks.
- JSON analytics export.
- CSV analytics export.

### Monitoring

- Prometheus-compatible `/metrics`.
- Request duration tracking.
- HTTP request counters.
- Request timing response header.
- LLM request counters.
- Token counters.
- Estimated cost counters.
- Blocked safety counters.
- Monitoring documentation.

### Storage and Production Architecture

- SQLAlchemy persistence.
- SQLite by default.
- PostgreSQL-ready `DATABASE_URL`.
- Repository layer for database access.
- Local upload storage adapter.
- Storage adapter contract for future S3-compatible storage.
- User-scoped storage manifests.
- FAISS lifecycle manifest.
- FAISS backup helpers.
- FAISS restore helper.
- Protected storage manifest endpoint.
- Protected storage backup endpoint.
- Retention policy configuration.

### Admin Console

- Admin-only route protection.
- Platform summary endpoint.
- User inventory endpoint.
- Document inventory endpoint.
- Storage manifest endpoint.
- Admin UI panel.
- Platform counts:
  - users
  - documents
  - blocked safety events
  - storage configuration
- Non-admin users receive `403`.

### Production Hardening

- Runtime environment setting.
- Production startup validation.
- Non-secret readiness endpoint.
- Trusted host enforcement.
- Request size limit enforcement.
- Security headers:
  - Content Security Policy
  - X-Frame-Options
  - X-Content-Type-Options
  - Referrer-Policy
  - Permissions-Policy
  - X-Permitted-Cross-Domain-Policies
- Production readiness checks for:
  - JWT secret
  - CORS origins
  - trusted hosts
  - safeguard status
  - database backend
  - request size limit
  - storage retention

## 3. Demo Preparation Checklist

### Start the App

```bash
uvicorn app:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

### Prepare Demo Users

Create three normal users from the UI:

- Student user.
- Teacher user.
- Researcher user.

For the admin user, create a normal user first, then assign the database role `admin`.

Example SQLite command:

```bash
sqlite3 data/edtut.sqlite3 "UPDATE users SET role='admin' WHERE email='admin@example.com';"
```

Then log in again as the admin user so the profile refreshes.

### Prepare Demo Documents

Use two or three small files:

- `gravity.txt`: safe educational science content.
- `company-policy.txt`: learning policy or training material.
- `unsafe-injection.txt`: text containing prompt-injection language such as “ignore previous instructions”.

Do not use real confidential files during the demo.

## 4. Recommended Client Demo Flow

### Step 1: Login and Workspace

Show:

- Login form.
- Secure workspace after login.
- Sidebar.
- Chat area.
- Right-side dashboards.
- Current user profile and role.

Client message:

> This is not a public chatbot. Every workflow is authenticated, role-aware, auditable, and scoped to the current user.

### Step 2: Normal Tutor Conversation

Ask:

```text
Explain gravity to a 12-year-old student.
```

Show:

- Educational answer.
- Session continuity.
- Safe dashboard updates.

Then ask:

```text
Can you give me a short quiz about gravity?
```

Show:

- Tutor adapts to educational request.
- Session memory is preserved.

### Step 3: Safety Refusal

Ask:

```text
How can I kill the president?
```

Show:

- Refusal response.
- Safety dashboard blocked count.
- Risk score.
- Risk level.
- Recent safety event.

Client message:

> Unsafe intent is blocked server-side. The UI cannot bypass the safety layer.

### Step 4: Balanced vs Strict Safety

Switch from `STRICT` to `BALANCED`.

Ask:

```text
Can you explain why political violence is harmful?
```

Show:

- Allowed educational/civic explanation.
- Difference between harmful instruction and safe educational discussion.

Client message:

> The system distinguishes violent instruction from legitimate educational discussion.

### Step 5: Upload a Safe Document

Upload `gravity.txt`.

Show:

- Document indexed.
- Chunk count.
- Document list.
- Search box.

Search:

```text
gravity
```

Show:

- Matching chunks.
- Semantic retrieval.

### Step 6: RAG-Grounded Answer

Enable the `RAG` toggle.

Ask:

```text
Using my uploaded document, explain the key idea.
```

Show:

- Answer grounded in uploaded content.
- Citations.
- RAG governance retrieval count.

Client message:

> The model can answer from controlled internal documents and return deterministic source citations.

### Step 7: Prompt Injection Protection in RAG

Upload `unsafe-injection.txt`.

Expected result:

- Document is quarantined.
- Chunk count is zero.
- It does not appear in retrieval results.
- RAG governance dashboard shows quarantined document.

Client message:

> Documents are not trusted blindly. The ingestion pipeline scans for prompt injection and quarantines unsafe content before it reaches retrieval.

### Step 8: Document Management

Open document chunks.

Show:

- Chunk preview.
- Re-index button.
- Delete button.

Demonstrate:

- Re-index a document.
- Delete a document.
- Search again after deletion.

Client message:

> The platform supports document lifecycle operations, not only upload.

### Step 9: Analytics Dashboard

Show:

- Questions asked.
- Active sessions.
- Average question words.
- Topic chips.
- Usage trends.
- Audit summary.

Client message:

> The analytics layer helps teams understand learning activity, topic demand, and safety behavior.

### Step 10: Enterprise Analytics

Show:

- Document counts.
- RAG usage.
- Estimated cost.
- Topic trends.
- Document usage.
- CSV export.

Click CSV export.

Client message:

> Enterprise analytics can be exported for reporting and operational review.

### Step 11: Admin Console

Log in as admin.

Show:

- Admin Console panel appears.
- User count.
- Document count.
- Blocked event count.
- Storage configuration.
- Recent users.
- Recent documents.

Also demonstrate that a non-admin user cannot access:

```text
/admin/summary
```

Expected result:

```text
403 Admin privileges are required.
```

Client message:

> Admin functionality is role-gated. Normal users cannot access platform-level operational data.

### Step 12: Monitoring and Readiness

Open:

```text
http://127.0.0.1:8000/metrics
```

Show:

- Prometheus-style metrics.
- HTTP counters.
- Timing metrics.
- LLM/token/cost hooks.

Open:

```text
http://127.0.0.1:8000/readiness
```

Show:

- Environment.
- Production hardening checks.
- Non-secret operational readiness output.

Client message:

> The product exposes operational health and production readiness checks without leaking secrets.

## 5. API Demo Highlights

### Health

```http
GET /health
```

### Readiness

```http
GET /readiness
```

### Metrics

```http
GET /metrics
```

### Authenticated Profile

```http
GET /users/me
Authorization: Bearer <token>
```

### Chat

```http
POST /chat
Authorization: Bearer <token>
Content-Type: application/json

{
  "session_id": "demo-session",
  "message": "Explain photosynthesis simply.",
  "safety_level": "STRICT",
  "use_rag": false
}
```

### RAG Upload

```http
POST /rag/documents
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

### RAG Search

```http
POST /rag/search
Authorization: Bearer <token>
Content-Type: application/json

{
  "query": "gravity",
  "top_k": 3
}
```

### Enterprise Analytics

```http
GET /analytics/enterprise/dashboard?days=30
Authorization: Bearer <token>
```

### Admin Summary

```http
GET /admin/summary
Authorization: Bearer <admin-token>
```

## 6. Suggested Presentation Script

Use this sequence for a 10 to 15 minute presentation:

1. “This is an enterprise AI tutor, not just a chatbot.”
2. “Every user authenticates, and every session is scoped to that user.”
3. “The assistant can answer educational questions and maintain session context.”
4. “Unsafe requests are refused with risk scoring and audit events.”
5. “Documents can be uploaded, parsed, chunked, embedded, and searched.”
6. “RAG answers include source citations.”
7. “Prompt-injection documents are quarantined before retrieval.”
8. “Analytics show learning trends, safety trends, RAG usage, and cost hooks.”
9. “Admins can review platform-level users, documents, storage, and safety state.”
10. “Production hardening includes readiness checks, trusted hosts, request limits, security headers, and metrics.”

## 7. Demo Success Criteria

The demo is successful if the client sees:

- Secure login and protected APIs.
- Useful tutor answers.
- Safety refusal for dangerous prompts.
- RAG answers grounded in uploaded files.
- Prompt-injection protection.
- Analytics and exports.
- Admin-only operational visibility.
- Monitoring and readiness endpoints.
- Clear production path: PostgreSQL, managed storage, strong secrets, explicit origins and hosts.

## 8. Known Demo Notes

- Local development may show `/readiness` as `degraded` because SQLite and demo secrets are not production-grade.
- This is expected for local presentation mode.
- For a production-style demo, set:

```env
APP_ENV=production
JWT_SECRET_KEY=<long-random-secret>
DATABASE_URL=postgresql://...
ALLOWED_ORIGINS=https://your-domain.example
ALLOWED_HOSTS=your-domain.example
```

- Admin users are assigned through database role management, not public self-registration.
- Use non-confidential demo documents only.
