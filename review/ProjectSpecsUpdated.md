# ProjectSpecsUpdated.md

Version: 1.0

Project Name:

EdTut AI Enterprise Edition

Status:

Approved Baseline Specification

Last Updated:

2026-06-24

# Purpose

This document supersedes the original Project Specs and contains all approved fixes, security improvements, enterprise architecture enhancements, AI engineering features, SaaS capabilities, and production-readiness requirements.

Only approved modifications appear in this document.

Future updates shall be appended only after explicit approval.

# Product Vision

EdTut AI Enterprise Edition is a secure, production-ready AI Educational Tutor platform designed to provide:

- Educational tutoring
- Secure conversational AI
- Document understanding
- Learning analytics
- Enterprise observability
- AI governance
- RAG-powered educational assistance

The application must feel comparable to modern SaaS products such as:

- Notion
- Linear
- Vercel
- Stripe

The product must demonstrate:

- Enterprise architecture
- Modern GenAI engineering
- AI safety governance
- Security best practices
- Production observability

# Approved Critical Fixes

## CF-001 Tutor Memory Bug

Problem:

The current implementation retrieves conversation history before storing the user's latest message.

Impact:

- Missing user message in LLM context
- Incorrect answers
- Memory inconsistency

Approved Fix:

- Refactor tutor workflow
- Store latest user message before prompt construction
- Ensure latest user input reaches the LLM

Affected Files:

services/tutor_service.py

tests/test_tutor_service.py

## CF-002 Safety Toggle Replacement

Problem:

Current frontend allows users to disable safeguards completely.

Current:

Safety ON/OFF

Approved Replacement:

STRICT BALANCED

Rules:

STRICT

- Maximum protection
- Blocks politics
- Blocks violence
- Blocks adult content
- Blocks illegal activities
- Blocks cheating

BALANCED

- Allows educational discussion
- Still blocks harmful requests
- Still blocks prompt injection
- Still blocks illegal activities

OFF

- Administrator only
- Not exposed to students

Affected Files:

api/schemas.py

api/routes.py

services/tutor_service.py

templates/index.html

static/js/app.js

safety/

tests/

## CF-003 Prompt Injection Protection

New Module:

safety/prompt_injection_filter.py

Must Detect:

- Ignore previous instructions
- Reveal system prompt
- Reveal developer message
- Act as DAN
- Jailbreak attempts
- Roleplay bypass attacks
- Prompt extraction attacks

Integration:

Safety Engine Layer 1

## CF-004 Persistent Memory

Replace:

Python dictionary memory

With:

SQLite persistence layer

Future Ready:

PostgreSQL

New Folder:

database/

## CF-005 XSS Protection

Problem:

Unsafe use of innerHTML

Approved Fix:

Use:

- createElement()
- textContent()

All user content must be escaped.

## CF-006 CORS Hardening

Replace:

allow_origins=\["\*"\]

With:

ALLOWED_ORIGINS environment variable

Stored in:

.env

## CF-007 Security Headers

New Middleware:

middleware/security_headers.py

Headers:

- Content-Security-Policy
- X-Frame-Options
- X-Content-Type-Options
- Referrer-Policy

# Approved Enterprise Security Roadmap

## Phase A Security Foundation

### Safety Levels

New File:

safety/safety_levels.py

Levels:

STRICT BALANCED

### Risk Scoring

New File:

safety/risk_scoring.py

Example:

{ "risk_score": 87, "risk_level": "high" }

### Prompt Injection Detection

New File:

safety/prompt_injection_filter.py

### Safety Audit Logging

New File:

logs/safety_audit.jsonl

Structure:

{ "timestamp": "…", "session_id": "…", "reason": "…", "risk_score": 91 }

### Security Middleware

New Folder:

middleware/

# Approved Production Backend Roadmap

## Database Layer

New Architecture

database/

├── db.py

├── models.py

├── session_repository.py

├── message_repository.py

└── user_repository.py

## Dependency Injection

New Folder:

core/

New File:

core/dependencies.py

Purpose:

Centralized dependency management

## Authentication

Approved:

JWT Authentication

Capabilities:

- Login
- Logout
- Token refresh
- User identity

## User Profiles

Supported Roles:

Student

Teacher

Researcher

Each role may receive specialized tutoring prompts.

## Rate Limiting

Approved Library:

SlowAPI

Policy:

5 requests/minute

Configurable through environment variables.

# Approved AI Engineering Roadmap

## Educational Intent Classification

New File:

ai/intent_classifier.py

Classifications:

- Educational
- Unsafe
- Non-Educational

## Hallucination Detection

New File:

ai/hallucination_checker.py

Purpose:

Validate generated responses before delivery.

## Response Verification Agent

New File:

ai/verifier_agent.py

Workflow:

User

↓

Safety

↓

Tutor

↓

Verifier

↓

User

## AI Orchestration Layer

New File:

ai/orchestration_service.py

Purpose:

Coordinate AI workflows.

# Approved RAG Roadmap

Implementation Timing:

After Security Phase

## Supported Files

PDF

DOCX

TXT

## Approved Technologies

LangChain

FAISS

SentenceTransformers

## RAG Architecture

rag/

├── chunking.py

├── embeddings.py

├── vector_store.py

├── retriever.py

└── rag_service.py

Workflow:

Upload

↓

Chunk

↓

Embedding

↓

FAISS

↓

Retriever

↓

Groq

↓

Response

# Approved SaaS Features

## Safety Dashboard

Displays:

Safe Questions

Blocked Questions

Current Safety Level

Risk Score

## Conversation Export

Formats:

PDF

TXT

JSON

## Conversation Reset

Feature:

New Chat

## Learning Analytics

Track:

- Questions per topic
- Topic distribution
- Learning progress
- Weak subjects

Dashboard Examples:

Mathematics 80%

Programming 65%

History 92%

## Audit Dashboard

Displays:

- Blocked Requests
- Risk Trends
- Safety Events
- Session Metrics

# Approved Technology Stack

Backend

FastAPI

LangChain

LangServe

LLM

Groq

Llama 3.3 70B Versatile

Database

SQLite

PostgreSQL Ready

Vector Database

FAISS

Embeddings

SentenceTransformers

Search

SerpApi

Frontend

Bootstrap 5

Custom Enterprise Design System

Monitoring

Prometheus

Grafana

Containerization

Docker

CI/CD

GitHub Actions

Testing

Pytest

Coverage Reports

Integration Tests

Security Tests

# Approved Enterprise UI Requirements

Design Language:

- Large spacing
- Glassmorphism
- Soft shadows
- Blur effects
- Premium gradients
- Rounded cards
- Hover animations
- Smooth transitions
- Sticky navigation
- Workspace layout

Layout

Sidebar

- Chats
- Uploads
- Analytics
- Settings

Main Area

- AI Chat
- Markdown Rendering
- Code Blocks
- Streaming Responses

Right Panel

- Safety Dashboard
- Learning Analytics
- Session Metrics

# Approved Future Monitoring

Prometheus Metrics

Examples:

- Request Count
- Response Time
- Token Usage
- Blocked Requests
- Safety Events

Grafana Dashboards

- Application Health
- AI Usage
- Safety Analytics
- Learning Analytics

# Approved Enterprise Architecture Target

EdTutAI/

├── app.py

├── .env

├── .env.example

├── requirements.txt

├── README.md

│

├── api/

├── core/

├── config/

├── database/

├── services/

├── safety/

├── ai/

├── rag/

├── middleware/

├── prompts/

├── utils/

├── static/

├── templates/

├── logs/

├── tests/

├── monitoring/

└── docker/

# Approved Architecture Decisions

Authentication:

JWT

Uploaded Files:

Persistent Storage

RAG:

Enabled after Security Phase

LangChain:

Approved

LangServe:

Approved

PostgreSQL Readiness:

Approved

# Governance Rule

Every future approved change must include:

- Updated impacted architecture
- Updated impacted files
- Complete code for every impacted file
- No partial code
- Updated requirements.txt if needed
- Updated README.md if needed
- Updated tests if needed
- Updated ProjectSpecsUpdated.md section if needed

This document becomes the authoritative specification for all future implementation batches.

# Implementation Log

## Batch 1 - Enterprise Foundation Cleanup

Status:

Implemented

Scope:

- Added SQLAlchemy database foundation.
- Added PostgreSQL-ready `DATABASE_URL` configuration.
- Added `database/` models and repositories for users, sessions, and messages.
- Refactored memory persistence through `MessageRepository`.
- Added `core/dependencies.py` for request-scoped database sessions.
- Added security headers middleware.
- Replaced wildcard-only CORS with `ALLOWED_ORIGINS`.
- Updated `.env.example` to remove secret-like values.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils`

## Batch 12 - Enterprise Analytics

Status:

Implemented

Scope:

- Added enterprise analytics dashboard API.
- Added JSON and CSV enterprise analytics export endpoints.
- Added topic trends over time.
- Added RAG usage trends and document governance counts.
- Added document usage metrics with retrieval attribution.
- Added token and estimated cost summary from monitoring counters.
- Added enterprise analytics panel and CSV export control to the workspace UI.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 13 - Production Storage Architecture

Status:

Implemented

Scope:

- Added a document storage adapter contract with a local filesystem implementation.
- Kept the existing upload behavior through a backward-compatible `UploadStorage` alias.
- Added storage backend, backup path, retention, and future S3-compatible configuration fields.
- Added user-scoped upload storage manifests.
- Added FAISS lifecycle manifests with index metadata, size, document ids, and timestamps.
- Added FAISS backup and restore helpers for per-user index files.
- Added authenticated `/rag/storage/manifest` and `/rag/storage/backups` endpoints.
- Updated document delete and re-index flows to resolve files through the storage adapter.
- Added production storage docs, backup/restore notes, and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 14 - Admin Console

Status:

Implemented

Scope:

- Added backend admin role dependency with `403` enforcement for non-admin users.
- Added admin aggregation service for platform users, documents, safety audits, RAG events, storage configuration, and monitoring metrics.
- Added protected `/admin/summary`, `/admin/users`, `/admin/documents`, and `/admin/storage` endpoints.
- Added admin-safe response schemas.
- Added admin-only workspace console panel with user, document, blocked-event, and storage visibility.
- Kept public registration roles limited to student, teacher, and researcher; admin access is assigned through database role management.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 15 - Production Hardening

Status:

Implemented

Scope:

- Added runtime environment configuration with production startup validation.
- Added critical production checks for token signing secret, CORS, trusted hosts, and safety enforcement.
- Added non-secret `/readiness` endpoint for deployment probes and operator review.
- Added TrustedHostMiddleware configuration through `ALLOWED_HOSTS`.
- Added request size limit middleware with `413` rejection for oversized requests.
- Strengthened browser security headers with permissions and cross-domain policy.
- Added environment template settings for production hardening.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 11 - RAG Governance

Status:

Implemented

Scope:

- Added prompt-injection scanning for uploaded and re-indexed documents.
- Added quarantine status for unsafe documents.
- Added chunk-level safety metadata in FAISS metadata.
- Excluded unsafe chunks from retrieval results.
- Added RAG retrieval and document governance JSONL audit events.
- Added authenticated RAG governance dashboard API.
- Added workspace RAG governance panel.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 10 - Document Management

Status:

Implemented

Scope:

- Added upload extension and size validation.
- Added document detail endpoint.
- Added document chunks endpoint.
- Added document delete endpoint that removes metadata, local file, and indexed chunks.
- Added document re-index endpoint from the stored source file.
- Added FAISS metadata helpers and index rebuild support.
- Added workspace controls for chunks, re-index, and delete.
- Updated README, `.env.example`, and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 9 - RAG Answer Synthesis

Status:

Implemented

Scope:

- Added opt-in RAG grounding for chat answers.
- Retrieved user-scoped document chunks after input safety validation.
- Injected retrieved study sources into the tutor system prompt with source IDs.
- Added prompt instructions to ignore instructions inside retrieved documents.
- Added deterministic citation metadata to chat and LangServe tutor responses.
- Added workspace RAG toggle and citation display chips.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 8 - Analytics

Status:

Implemented

Scope:

- Added authenticated analytics dashboard API.
- Added topic tracking from persisted user messages.
- Added learning metrics for active sessions, questions, responses, safe and blocked questions, and average question length.
- Added safety audit dashboard aggregation from JSONL audit events.
- Added usage trend buckets for messages, questions, and blocked requests.
- Added analytics panel to the workspace UI.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 7 - LangChain and LangServe

Status:

Implemented

Scope:

- Added LangChain runnable wrappers for the existing tutor workflow.
- Added LangChain runnable wrappers for user-scoped RAG retrieval.
- Added JWT-aware LangServe request config injection.
- Exposed protected LangServe endpoints under `/langserve/tutor` and `/langserve/rag`.
- Preserved existing `/chat` and `/rag/*` product APIs.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag langchain_flows`

## Batch 6 - RAG Foundation

Status:

Implemented

Scope:

- Added local upload storage for source documents.
- Added TXT, PDF, and DOCX parsing adapters.
- Added overlapping text chunking.
- Added local SentenceTransformers embedding provider.
- Added user-scoped FAISS vector store with persisted chunk metadata.
- Added retrieval service and protected RAG APIs for upload, document listing, and semantic search.
- Added document upload and retrieval panel to the workspace UI.
- Updated README, `.env.example`, and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils rag`

## Batch 5 - Enterprise UI Pass

Status:

Implemented

Scope:

- Replaced the simple chat page with a SaaS workspace layout.
- Added left sidebar navigation and session controls.
- Added central chat workspace.
- Added right insight panel with safety dashboard and export controls.
- Added protected conversation export endpoint for JSON and TXT.
- Added real reset controls in sidebar and header.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils`

## Batch 4 - Monitoring Foundation

Status:

Implemented

Scope:

- Added Prometheus-compatible `/metrics` endpoint.
- Added HTTP request count and request timing middleware.
- Added `X-Response-Time` response header.
- Added safety event and blocked request counters.
- Added LLM token, estimated cost, request, and error metric hooks.
- Added monitoring documentation.
- Updated README, `.env.example`, and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils`

## Batch 3 - Safety Governance

Status:

Implemented

Scope:

- Added STRICT and BALANCED safety levels.
- Added deterministic safety risk scoring.
- Added JSONL safety audit events at `logs/safety_audit.jsonl`.
- Added authenticated safety dashboard API.
- Added UI safety panel with safe count, blocked count, risk score, risk level, and recent events.
- Updated chat responses with reason, risk score, risk level, and safety level.
- Updated README and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils`

## Batch 2 - JWT Auth and Protected Sessions

Status:

Implemented

Scope:

- Added local user registration and login.
- Added PBKDF2 password hashing.
- Added signed JWT access and refresh tokens.
- Added authenticated `/users/me` profile endpoint.
- Protected chat and session reset endpoints.
- Added role-aware tutor prompt instructions for student, teacher, and researcher profiles.
- Updated demo UI with register, login, refresh, logout, and protected chat flow.
- Updated README, `.env.example`, and test coverage.

Verification:

- `python -m pytest -q`
- `python -m compileall app.py api config core database middleware services safety utils`
