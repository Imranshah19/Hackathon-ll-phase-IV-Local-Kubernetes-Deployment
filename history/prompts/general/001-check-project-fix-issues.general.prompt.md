---
id: "001"
title: "Check Project Fix Issues"
stage: general
date: "2026-02-28"
surface: agent
model: claude-sonnet-4-6
feature: none
branch: main
user: Aksystems
command: "check the project if some issue fix it from start to end"
labels: ["bug-fix", "audit", "kubernetes", "backend", "security"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_modified:
  - helm/todo-app/templates/frontend-deployment.yaml
  - backend/src/models/user.py
  - backend/src/auth/password.py
  - backend/src/api/health.py
  - backend/src/services/conversation_service.py
files_created:
  - backend/alembic/versions/b2c3d4e5f6a7_add_email_unique_index.py
tests: []
---

## Prompt

check the project if some issue fix it from start to end

## Response

Performed a full project audit covering backend (FastAPI/Python), frontend (Next.js/TypeScript), Helm chart, Docker Compose, Alembic migrations, and deployment scripts. Found and fixed 5 bugs:

### Bugs Fixed

**1. [CRITICAL] Helm frontend double `/api` URL — `helm/todo-app/templates/frontend-deployment.yaml`**
- `NEXT_PUBLIC_API_URL` was set to `http://todo.local/api`
- The frontend API client (`src/lib/api.ts`) already prefixes every call with `/api/...`
- Result: all API calls would hit `/api/api/auth/...`, `/api/api/tasks/...`, etc. — 404 on every request in Kubernetes
- **Fix**: Changed value to `http://todo.local` (no `/api` suffix)

**2. [REAL] Missing database-level unique constraint on `users.email`**
- `src/models/user.py` EmailStr field lacked `unique=True` — only application-level duplicate check existed
- Race conditions (two simultaneous registrations) could create duplicate email records
- Initial migration `8335fb1bfb29` also didn't include a unique constraint
- **Fix**: Added `unique=True, index=True` to the email Field in `user.py`; created new migration `b2c3d4e5f6a7_add_email_unique_index.py`

**3. [REAL] Too-narrow exception handling in `verify_password`**
- `src/auth/password.py` only caught `VerifyMismatchError`
- If the stored hash is malformed, `VerificationError` (parent class) would propagate uncaught, potentially returning a 500 instead of failing gracefully
- **Fix**: Added `except VerificationError` clause after `VerifyMismatchError`

**4. [REAL] Synchronous blocking DB call inside async health endpoints**
- `src/api/health.py` — `check_database_connection()` used `engine.connect()` (synchronous) directly in async route handlers
- This blocks the uvicorn event loop thread while waiting for the DB, degrading performance
- **Fix**: Split into `_check_database_connection_sync()` (sync helper) and `check_database_connection()` (async, runs the sync helper via `loop.run_in_executor`)

**5. [MEDIUM] Inefficient `COUNT` in `conversation_service.list_conversations()`**
- `src/services/conversation_service.py` used `len(session.exec(count_query).all())` to get the total count
- This fetches **all rows** from the database into memory just to count them
- **Fix**: Replaced with `select(func.count()).select_from(Conversation).where(...)` — executes `SELECT COUNT(*) FROM conversations WHERE user_id = ?` at the SQL level

## Outcome

All 5 bugs fixed. The most impactful fix is #1 (Kubernetes deployment was completely broken for frontend→backend API calls). Fix #2 addresses a race-condition data integrity issue. Fixes #3–5 are correctness/robustness improvements.
