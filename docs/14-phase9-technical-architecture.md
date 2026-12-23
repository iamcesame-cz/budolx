# BUDOLX — Phase 9: Technical Architecture

Version: 0.1 (draft) | Date: 2026-12-22
Inputs: Phase 8 security/governance design, Phase 6 AI workforce (6 agents), Phase 7 memory architecture, Phase 4 research findings, handoff doc candidates (Python, LangGraph, FastAPI, Pydantic, React, TypeScript, Vite, SQLite, SQLAlchemy, Supabase/PostgreSQL optional).
Status: draft for Owner approval.

## 1. Design Principle

A modular, provider-independent architecture that allows:
- Free-tier cloud services first (REQ-05/06)
- Later adoption of paid services without rebuilding (REQ-07)
- Separation of dev/test/production environments
- BUDOLX remains the single source of truth; other projects (V1, TMI, etc.) stay separate (REQ-49)

## 2. Technology Stack Candidates (from handoff §7 and environment)

| Layer | Candidate | Why (verified or proposed) |
|-------|------------|---------------------------|
| Backend framework | Python + FastAPI | Handoff candidate; Pydantic for validation |
| Orchestration | LangGraph | Handoff candidate; agent task state management |
| Model routing | LiteLLM (or provider-agnostic router) | Handoff candidate; provider abstraction (REQ-07/32) |
| Frontend | React + TypeScript + Vite | Handoff candidate; responsive PWA (desktop/tablet/mobile) per V1 rules (no native apps in V1) |
| Database | SQLite + SQLAlchemy (local dev) / Supabase/PostgreSQL (later) | Handoff; SQLite viable for small data (memory DB ~47 MB, task/product data small) |
| Content/media | Cloud free-tier (video/voice generation; no local rendering — REQ-48) | Phase 4 research: cloud-first |
| Secrets | `.env` files (BUDOLX `.env`); env vars at runtime | Phase 8 design |
| Version control | Git (once BUDOLX repo created; O2 open) | Phase 11 will specify |

**Not selected yet:** Python version choice, DB scale, deployment target, auth method. These are deferred to this phase's open questions.

## 3. Layer Architecture

```
┌─────────────────────────────────────────────────────┐
│  Owner Command Center (UI) — Phase 8 design        │
├─────────────────────────────────────────────────────┤
│  Frontend (React+TS+Vite) — dashboard, approvals   │
├─────────────────────────────────────────────────────┤
│  Backend API (FastAPI) — REST endpoints, Pydantic   │
├─────────────────────────────────────────────────────┤
│  Orchestration (LangGraph) — task state machine,    │
│    agent coordination, approval gates              │
├─────────────────────────────────────────────────────┤
│  Workforce (9 logical agent roles, shared infra)   │
├─────────────────────────────────────────────────────┤
│  Memory system (Phase 7 design) — 4 layers          │
├─────────────────────────────────────────────────────┤
│  Data storage (SQLite + SQLAlchemy locally;       │
│   Supabase/PostgreSQL later)                        │
├─────────────────────────────────────────────────────┤
│  External services (cloud free-tier) — models,       │
│   video/voice generation, platform publishing      │
└─────────────────────────────────────────────────────┘
```

## 4. Component Breakdown

### 4.1 Backend API (FastAPI)

**Modules (design):**
- `api/products.py` — product CRUD, evaluation
- `api/tasks.py` — task state machine endpoints
- `api/approvals.py` — approval proposal management (7-tier system)
- `api/workflows.py` — workflow execution status
- `api/memory.py` — memory layer access interfaces
- `api/health.py` — health checks

**Design rules:**
- All endpoints validate input via Pydantic schemas
- Responses follow consistent envelope (success/status + data/error/message) per ECC patterns
- Read-only endpoints for memory layers where data is immutable
- REST for human access; internal agents use the same interface via structured handoffs

### 4.2 Orchestration (LangGraph)

LangGraph is the agent coordination layer (Phase 6 design):

**Workflows (design):**
1. **Task Intake Workflow** — accept task, break down, assign
2. **Agent Execution Workflow** — dispatch task to agent role, collect output
3. **Approval Workflow** — when AwaitingApproval, pause; Owner decides via Command Center
4. **Task Completion Workflow** — verify output against business rules (REQ-17 fabrication ban etc.)

**State management:**
- Task state machine states (from Phase 6)
- Deterministic logic (permissions, approvals, business rules) in software, AI reasoning in analysis/writing (REQ-31)

### 4.3 Model Routing (provider-agnostic)

**Design:**
- All model calls go through a provider-agnostic router (LiteLLM pattern).
- Router config in `.env` (provider, model IDs) — secrets in `.env`, never code.
- Current active provider: OpenRouter (free tier, observed in Phase 2/3).
- Free-tier limits must be re-verified before each major phase.
- Paid provider upgrade only with Owner approval (REQ-06/07).

### 4.4 Frontend (React + TypeScript + Vite)

**Pages (design):**
- Dashboard (system health, task status, memory status)
- Approvals (review approval proposals, decision controls)
- Products (list, evaluation status)
- Workflows (task lifecycle view)
- Memory (view layers, knowledge repository)

**Design rules:**
- Responsive (desktop/tablet/Android/iOS) — PWA per V1 rules (no native apps in V1)
- No direct secrets in frontend (API base URL only)

### 4.5 Database

**Design (Phase 9 initial):**
- **SQLite + SQLAlchemy** (local dev) for: task records, product records, audit trail, Core Memory.
- **Supabase/PostgreSQL** (later) for: operational scale, multi-agent shared access, backup/restore.

**Schema notes (design, not yet created):**
- Tables: `tasks`, `task_states`, `products`, `product_evaluations`, `approvals`, `agent_actions`, `memory_core`, `memory_operational`, `memory_learning`, `knowledge_repository`, `audit_trail`, `redaction_events`.

## 5. Environment Separation (REQ-49)

Three environments, same codebase:
- **dev**: local SQLite, local proxy for models, no publish permissions
- **test**: separate DB (copy of dev), synthetic data, no external platform access
- **production**: SQLite/PostgreSQL, cloud free-tier, TikTok/Pinterest publish (with approvals)

Separation enforced by environment variables and distinct config files (never shared secrets).

## 6. Deployment & Backup (Phase 8 design)

**Deployment design:**
- Start: **Python + FastAPI on Windows** (matching dev environment), Vite dev server for frontend, data in `F:\Projects\BUDOLX\` folder.
- Later: containerized (Docker) or cloud-hosted (Supabase/Render/Fly) with backup integration (Phase 8 design).
- Deployment requires Owner approval (REQ-43: critical system change).

**Backup design (REQ-40.6):**
- Automated backup of SQLite memory DB + audit trail + backups encrypted.
- Recovery order: Core → Operational → Learning (Phase 8 design).
- Manual Operations Kit provides offline recovery (docs/manual-operations/).

## 7. External Integrations (Phase 4 research findings)

| Integration | Status (Phase 4) | Design decision |
|-------------|------------------|-----------------|
| Model providers | OpenRouter free tier in use (claude-mem observed) | Provider-agnostic router; free tier re-verified each phase |
| Video/voice generation | Cloud free-tier candidates (Phase 4 limited) | Cloud-first; no local rendering (REQ-48) |
| TikTok publishing | Platform policy research in Phase 4 open questions | Gradual rollout (Phase 5) with approval gates |
| Pinterest | International English channel (Phase 5) | Separate channel, no Taglish (REQ-21) |
| Analytics | GitHub Pages CSV baseline planned (Phase 4) | Move to hosted analytics only with Owner budget approval |

## 8. Resolved Design Decisions (Owner-confirmed, 2026-12-22)

| # | Question | Decision | Status |
|---|----------|----------|--------|
| Q1 | Backend Python version | **Python 3.12** | ✅ Owner-approved |
| Q2 | Database | **SQLite now, PostgreSQL later** | ✅ Owner-approved |
| Q3 | Dashboard authentication | **Owner-only authentication** | ✅ Owner-approved |
| Q4 | Deployment strategy | **Local development first** | ✅ Owner-approved |

> Note: Phase 9 overall remains draft — these four Q answers are locked in; the rest of the technical design (layer architecture, component breakdown, environment separation, external integrations) is also approved as part of Phase 9 sign-off.

### Q1 Details — Python 3.12
- Rationale: mature ecosystem, broad library compatibility, lower risk of dependency compatibility issues. Suitable for FastAPI, Pydantic, SQLAlchemy, LangGraph.
- **Architecture requirement**: pin the Python version and dependency versions so development and production environments remain reproducible.

### Q2 Details — SQLite now, PostgreSQL later
- **Initial (SQLite)**: free, lightweight, no separate database server, easy local development and backup, suitable for single-owner operations.
- **Future (PostgreSQL)**: concurrency, stronger production capabilities, multi-agent and multi-user operations.
- **Migration constraints (important)**:
  - Use SQLAlchemy + migrations with consistent database models.
  - Avoid SQLite-only features where possible.
  - Evaluate concurrency and reliability before allowing many agents to write to the same database simultaneously.

### Q3 Details — Owner-only authentication
- First version: one Owner account; no public registration; no default or hardcoded password.
- Security requirements: secure password hashing, session-based authentication, login rate limiting, secure session expiration, CSRF protection where applicable.
- **Future-proofing**: design the permission architecture from the beginning to accommodate future roles (Administrator, Manager, specialized staff) — even with one Owner login initially.
- The dashboard remains private and must not be exposed publicly without proper authentication and deployment security.

### Q4 Details — Local development first
Four-stage progression:
1. **Local development** — build and test BUDOLX locally without hosting expenses.
2. **Local integration testing** — test the database, agents, dashboard, approvals, and workflows together.
3. **Staging environment** — controlled test deployment once the architecture is stable.
4. **Production deployment** — cloud infrastructure only after the Owner approves the hosting budget and deployment plan.

**Additional insight**: design for cloud portability from day one — local development must not create dependencies that make future deployment difficult.

### Three-Environment Separation
- **Development**: where we build and experiment.
- **Testing/Staging**: where we verify changes without affecting production.
- **Production**: where the actual BUDOLX business operates.
This separation becomes critical once agents can publish content, manage affiliate links, and perform external actions.

## 9. Deliverable

- **Document**: `14-phase9-technical-architecture.md` (this file)
- **Status**: Draft — requires Owner approval before Phase 10 (Complete Master Blueprint).

## 10. Next Steps

1. Owner approval of this draft.
2. Phase 10: Complete Master Blueprint (consolidate all phase documents into one implementation-ready blueprint).

---

**Final Note**: All design-phase; no code changes made.