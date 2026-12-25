# BUDOLX — Phase 11: Implementation Roadmap

Version: 0.1 | Date: 2026-12-22
Status: **APPROVED by Owner 2026-12-22.**
Basis: Master Blueprint (doc 15, approved 2026-12-22). This document defines the sequence, milestones, dependencies, acceptance criteria, testing gates, and Owner approval checkpoints for building BUDOLX. It is still planning — no code is written by this document.

**Hard rule in force:** Phase 12 (actual implementation in a repository) begins only when (1) this roadmap is Owner-approved, (2) M0 gates are passed, and (3) the Owner explicitly authorizes implementation work. No external publishing, spending, or account creation happens at any milestone without the corresponding 7-tier approval (blueprint §6.1).

---

## 1. Implementation Sequence (Priority Order)

| # | Milestone | One-line purpose | Depends on |
|---|-----------|------------------|------------|
| M0 | Pre-implementation gates | All checklist items resolved | — |
| M1 | Repo scaffold + data layer | Python 3.12 pinned, FastAPI skeleton, SQLite schema from blueprint §5.1, Alembic, pytest baseline | M0 |
| M2 | Deterministic core | Task state machine, 7-tier approval engine, audit trail, redaction module — **no AI yet** | M1 | ✅ COMPLETE 2026-12-23 (Owner formally closed; 119/119 at closeout) |
| M3 | Memory system | 4-layer memory with access control, verification, attribution, poisoning protection (doc 12) | M2 | ✅ COMPLETE 2026-12-23 (M3: 167/167, commit `daf8f71`; M3.1 API hardening: 174/174, commit `4f7e3cc`; M3.2 docs reconciled) |
| M4 | AI workforce | 9 logical agent roles (doc 11) on shared model infra; provider-agnostic router; JSON handoffs; permissions | M3 | AUTHORIZED 2026-12-25 (Owner; mock providers by default, live calls gated) — **M4.1 Execution Boundary Layer complete (23 tests passing, full suite green; commit applied)**; M4 itself proceeding with mock providers only. Nine role specs match doc 11 exactly (no drift). Model calls only through the router; router fails over per config; no hardcoded provider credentials in code. Owner reviews the 9 role definitions (prompts + permissions) once before the pipeline milestone — one review, not nine. |
| M5 | Content pipeline | Product research → structured evaluation (REQ-24 criteria) → 30-day validation window (REQ-25/26, classification with recorded reason) → scriptwriting → creative production hooks (cloud video/voice — tool selection is the open Phase 4b/media decision; M5 works against a provider interface so tools can be swapped) → **dual gates: Quality & Risk AND Compliance Review, either can block** → publish queue (always Tier-4, never auto-published) | M4 |
| M6 | Owner Command Center | React + TS + Vite PWA: approvals, escalations, dashboards, audit view | M2 (starts after M2; can run in parallel with M4–M5) |
| M7 | Security & quality hardening | 80%+ coverage, RBAC/injection/redaction tests, continuity drills, audit-trail integrity checks | M5, M6 |
| M8 | Staging & production readiness | PostgreSQL migration, deployment pipeline, backup/restore — **production launch is a separate Owner gate (hosting budget)** | M7 |

Total: 9 milestones. Everything in M1–M7 runs on local dev environment; M8 is the last step before any external surface.

---

## 2. M0 — Pre-Implementation Gates (Checklist)

Gate refinement (Owner review, 2026-12-22): **hard blockers** must close before M1 starts; **deferred decisions** are tracked but may be resolved while foundational components are built. Foundational development must not wait on undecided business choices such as the domain purchase or the initial publishing language.

| Item | Gate | M1 Blocking? | Notes / Status |
|------|------|--------------|----------------|
| Master Blueprint (doc 15) approved | Approval | **YES** | ✅ Done 2026-12-22 |
| This roadmap (doc 16) approved | Approval | **YES** | ✅ Done 2026-12-22 |
| Nine-agent architecture (doc 11) formally approved | Approval | **YES** | ✅ DONE 2026-12-22 — Owner approved doc 11 as the baseline nine-agent architecture with 3 safeguards (logical roles not independent instances; evolution only via approved change; Orchestrator can't override Owner authority and Q&R + Compliance retain block power). Approval authorizes no coding/installs/spending/deployment. |
| Final BUDOLX repository location (O2) | Owner decision | **YES** (hard blocker) | ✅ RESOLVED 2026-12-22: `F:\Development\BUDOLX\` is canonical (relocated 2026-12-25 from `F:\Projects\BUDOLX\` due to C: space pressure; old copy deleted after subset verification). **Remote backup live:** private `github.com/iamcesame-cz/budolx` on `master` (push is a Tier-4 external action, done with Owner approval 2026-12-25). `.gitignore` protects `.env`, secrets, credentials, local databases, and sensitive files; `.env.example` holds placeholders; the real `.env` is never committed. |
| Rotate OpenRouter + proxy keys (doc 07) | Security | **YES** (before using affected integrations) | 🔶 **PARTIALLY CLOSED — two separate credential matters, keep them distinct.** **(A) Claude-Mem dev config** (doc 07): local cleanup done (rotated key in `settings.json`, proxy key emptied) + healthy worker. Not closed on provider-side: removal from local config ≠ the issuing service revoked the old key — **OpenRouter provider-side revocation still UNVERIFIED (open)**. **(B) BUDOLX router credentials**: BUDOLX needs its **own** provider selection, provisioning, and Owner approval — **not started, and not needed for mock-based testing.** The Claude-Mem credential is not a BUDOLX router credential. Never paste keys into project docs or chat. (A) does not block M4 mock testing; it only gates live model calls. |
| Approved & verified Python 3.12 environment | Install approval | **YES** | ✅ **DONE 2026-12-25** — Python 3.12 venv exists at `F:/Development/BUDOLX/.venv`, dependencies installed, 174/174 tests green, Alembic head `a1f2c3d4e5b6` verified. The pre-existing Python installation was left intact. |
| `git init` + `.env` setup | Setup | **YES** | ✅ **DONE 2026-12-25** — repo git-initialized at canonical `F:/Development/BUDOLX`, committed and pushed to remote `origin`; `.gitignore` guards `.env`/secrets/local DBs, `.env.example` is placeholder-only, real `.env` never committed. |
| Phase 4b decision | Owner decision | Conditional | ✅ SCOPE DEFINED + RESEARCH COMPLETE 2026-12-22 (doc 08b): Phase 4b = "Market, Media, Affiliate & Philippine Regulatory Research". Key findings: no free AI video generator allows commercial use; Google Cloud TTS + Azure TTS only free commercial-safe voice with Filipino (payment card needed = Tier-5 approval); Lazada PH / TikTok Shop PH / SHOPLINE PH shortlist (commission/AI-policies UNVERIFIED); PH affiliate disclosure from DTI "material connection" (RA 11967 §§21-22 cited by DTI, contradicted by secondary sources — needs lawyer); BIR Form 1901 + DTI name reg + LGU permit required once revenue starts; DPA applies if analytics capture IP/cookies. Phase 4c (Analytics, doc 09) retained separately. |
| Manual Operations Kit planning | Plan | No | Architecture and directory structure are planned during the documentation phase; operational procedures and templates are completed before launch-readiness approval. Does not block initial implementation. |
| O1 — which track publishes on TikTok first | Owner decision | No | Can be deferred; tracked. |
| O3 — launch volume target | Owner decision | No | Can be deferred; use a provisional planning assumption (REQ-23 remains PROPOSAL). |
| O4 — domain purchase | Owner decision | No | Can be deferred; purchasing requires a separate Tier-5 spend approval. |
| O5 — Owner display name | Owner decision | No | Can be deferred; a temporary internal identifier is used until decided. |

### Primary M1 Blockers (Owner-confirmed set)

1. Master Blueprint (doc 15) and this roadmap (doc 16) approvals.
2. Owner decision on the final nine-agent architecture — or an explicitly approved initial implementation scope.
3. Final BUDOLX repository location (O2).
4. Security credential rotation before using the affected integrations.
5. Approved and verified Python environment.
6. Phase 4b decision, only if its research findings materially affect the initial architecture.

**Owner checkpoint:** all six primary blockers closed → explicit Phase 12 implementation-start authorization. Deferred decisions (O1/O3/O4/O5) stay tracked in doc 02 and can be resolved in parallel with M1–M4.

---

## 3. M1 — Repo Scaffold + Data Layer

**Scope:** BUDOLX repo at approved location (O2); Python 3.12 pinned + venv; `pyproject.toml` lockfile; FastAPI app skeleton; SQLAlchemy models for the 11 tables in blueprint §5.1; Alembic migrations; pytest with SQLite test fixtures; CI-free local test runner; `.env.example` (no real secrets).

**Acceptance criteria:**
- `pytest` green on schema creation + basic CRUD for all 11 tables
- Alembic up/down migrations verified on a fresh DB
- No SQLite-only features used (blueprint §5.2)
- No secret in any tracked file (verified by a scan before commit)

**Testing gate:** unit + integration (DB) tests pass; secrets scan clean.

**Owner approval checkpoint:** commit access to the new repo is Owner's. Remote: private `github.com/iamcesame-cz/budolx` live on `master` (push done 2026-12-25 with Owner approval as a Tier-4 external action).

---

## 4. M2 — Deterministic Core (No AI)

**Scope:** LangGraph task state machine (`New → InProgress → AwaitingApproval → Approved → Completed / Failed / Blocked`); 7-tier approval engine (tiers 4–7 create pending approvals that only the Owner can clear); audit_trail + redaction_events writes on every state change; redaction module (blueprint §6.3) applied before any storage or external-provider call.

**Acceptance criteria:**
- A task cannot leave `AwaitingApproval` without an approval record
- Tiers 1–3 auto-complete; tiers 4–7 block correctly (one test per tier)
- Redaction module redacts all mandatory categories on synthetic test data; business data (commission rates, product names) preserved
- Audit trail is complete and queryable; redaction events logged without originals

**Testing gate:** 7-tier enforcement tests + redaction tests + state-machine transition tests, all green; 80% coverage on core module.

**Owner approval checkpoint:** demo to Owner of one task passing through the approval gate end-to-end before continuing.

---

## 5. M3 — Memory System

**Scope:** 4-layer memory tables + access-control logic per doc 12 (Core owner-write-only; Learning verified-only; Knowledge repo untrusted-content rules); Memory & Knowledge Steward role logic; expiration/revalidation fields; version history on Core.

**Acceptance criteria:**
- An agent role cannot write Core or Knowledge layers (test: write attempts rejected + audited)
- An unverified external claim cannot reach Learning layer (poison test)
- Core changes require an owner-approval record
- Read access matrix matches doc 12 table

**Testing gate:** memory access-control suite green; poisoning scenario test passes.

**Owner approval checkpoint:** none beyond test evidence (internal, Tier 1–3).

**M3 closeout (2026-12-23, commit `daf8f71`):** 167/167 tests passing (M1: 17, M2: 102, M3: 48 — including 7 new Knowledge-Repo provenance tests). Provenance requirement met: `KnowledgeRepo` stores `source_url` / `source_identifier` / `captured_at` / `verification_status` (unverified→verified→revalidated) / `verified_by` / `verified_at` / `expires_at`; `get_knowledge_provenance()` returns the full record; migration `a1f2c3d4e5b6` up/down verified. **M3.1 API hardening (2026-12-23, commit `4f7e3cc`):** all `app/api/memory.py` endpoints route through `MemoryService` (owner-only Core/Knowledge writes, agent-scoped Operational, owner-only Learning verify/promote at the REST boundary); 7 new API integration tests. **M3.2 docs reconciliation (2026-12-23, commit `263edc0`).** **M3 closeout: 174/174 tests passing** (last full run 2026-12-25). Known limitations (all cosmetic/known): `datetime.utcnow()` deprecation warnings; SQLite single-file local DB (PostgreSQL migration is an M7/M8 concern). Known F6(a) — the old REST-bypass of `MemoryService` — is **RESOLVED** by M3.1. Git remote is **live**: private `github.com/iamcesame-cz/budolx` on `master` (HEAD `3317bc3` at last push), with the old `C:/Projects/BUDOLX` copy deleted after subset verification.

---

## 6. M4 — AI Workforce (9 Roles)

> **Authorized 2026-12-25.** M4 implementation is now Owner-authorized (M4 architecture review closed as substantially acceptable — doc 17 v0.3, register E8). Implementation proceeds in controlled stages with **mock providers by default** per doc 17 §4/§8; live model calls remain gated on the provider-credential work in §2. The nine role specs must match doc 11 exactly (no drift); Safeguard 4 (model selection ≠ authorization) and the execution boundary are binding requirements.

**Scope:** 9 logical agent roles as configured definitions (system prompt, permissions, tools, I/O schemas) on shared model infrastructure (doc 11 — must be Owner-approved first, see M0); provider-agnostic model router (LiteLLM pattern, blueprint §2.1); structured JSON handoffs with unknown-type rejection; per-agent logging.

**Acceptance criteria:**
- Each role's prompt/permission spec matches doc 11 exactly (no drift)
- Orchestrator has no Owner-access path (code-level test: all escalation routes go to Command Center queue)
- Handoff protocol: valid JSON moves between roles; malformed/unknown handoffs rejected and logged
- Model calls only through the router; router fails over per config; no hardcoded provider credentials in code

**Testing gate:** handoff protocol tests, permission boundary tests, router unit tests green; 80% coverage.

**Owner approval checkpoint:** Owner reviews the 9 role definitions (prompts + permissions) once before the pipeline milestone — one review, not nine.

### M4.1 — Execution Boundary Layer (in progress, authorized under E9)

The Execution Boundary Layer (doc 17 §4) is being implemented in five controlled components. **M4 foundation is complete, but M4 itself is not complete until the Execution Boundary Layer passes its acceptance tests.**

1. **Deterministic Authorization** — trusted server-side identity; role/permitted-action validation; unknown tools rejected; model claims never trusted.
2. **Seven-Tier Approval Integration** — existing rules; Owner approval where required; expired/rejected/revoked approvals blocked; approvals bound to exact action + parameters via content hash.
3. **Allowlisted Tool Executor** — only registered, approved tools; direct execution from model output rejected; re-authorization immediately before execution; duplicate execution and unsafe retries prevented.
4. **Independent Review and Escalation** — Quality & Risk and Compliance Review can each enforce a workflow hold; neither can authorize publication or override Owner decisions; escalations enter durable backend queue for Command Center.
5. **Audit and Redaction** — fixed ordering: sanitize sensitive data before persistence/transmission → record authorization decision → execute → record result/failure/rejection. High-risk operations fail closed if audit cannot be written safely.

**Acceptance tests required (Owner-specified):** unauthorized identity and permission escalation; modified action parameters after approval; expired and replayed approvals; unknown or disallowed tools; duplicate execution and retry behavior; independent Quality & Risk and Compliance Review holds; audit failure and redaction failure; escalation queue integrity.

**Status at 2026-12-25:** `app/execution_boundary.py` implemented; 23 acceptance tests passing (`tests/test_m41_execution_boundary.py`); full suite 226 passed. Escalations table migration `b2e3f4a5b6c7` applied. Mock providers only — no live model calls, credentials, or deployment.

---

## 7. M5 — Content Pipeline

**Status at 2026-12-25:** M5 Content Pipeline module implemented at `app/services/product_pipeline.py`; 10 acceptance tests (`tests/test_m45_product_pipeline.py`) passing, all deterministic stages verified — research → evaluation → validation window → classification → validation info query → valid classifications set. REQ-24/25/26 compliance confirmed (fabrication guard: missing evidence_refs blocked; no automatic retirement; classification from valid set {Continue, Retest, Pause, Retire}). Track separation: Global and PH content never mix. Publish step produces an approval request, not a published post. Validation window metadata persisted per product. The pipeline uses the existing task state machine and approval engine so every stage transition is authorized.

**Scope:** Product research → structured evaluation (REQ-24 criteria) → 30-day validation workflow (REQ-25/26, classification with recorded reason) → scriptwriting → creative production hooks (cloud video/voice — tool selection is the open Phase 4b/media decision; M5 works against a provider interface so tools can be swapped) → **dual gates: Quality & Risk AND Compliance Review, either can block** → publish queue (always Tier-4, never auto-published).

**Acceptance criteria:**
- A product record flows through all stages with evidence references intact
- Fabrication guard: any claim without a sourced record is blocked at Quality & Risk gate (negative test)
- Compliance gate checks disclosure requirements (PH research Q3 must be done first — feeds M0/Phase 4b)
- Publish step produces an approval request, not a published post
- Track separation: Global and PH content never mix (test)

**Testing gate:** pipeline integration tests + dual-gate negative tests green; 80% coverage.

**Owner approval checkpoint:** first real publish (Tier 4) is the **first external action** of the whole project — explicit Owner approval via Command Center, single post, both quality gates passed.

---

## 8. M6 — Owner Command Center

**Scope:** React + TypeScript + Vite responsive PWA: approval inbox (tiers 4–7), escalation queue (7 types, 3 priorities), dashboards (products, workflows, agent status, provider health per blueprint §10), full audit-trail view. Owner-only auth (blueprint §2.1/Q3 Phase 9): secure hashing, sessions, rate limiting, no public registration, RBAC scaffolding, not publicly exposed.

**Acceptance criteria:**
- Approving a Tier-4 request in the UI clears the task in M2's state machine (integration test)
- Escalations surface with priority + type; no agent-initiated message bypasses the Command Center
- Auth: unauthenticated access to any dashboard route is blocked; default password does not exist
- Works responsive (mobile/tablet/desktop) — manual check on phone + desktop

**Testing gate:** E2E (Playwright) of login → approve → task-completes; RBAC negative tests; 80% coverage.

**Owner approval checkpoint:** none (internal). Owner uses the real UI from this milestone onward for all Tier-4+ actions.

---

## 9. M7 — Security & Quality Hardening

**Scope:** full test matrix from blueprint §8 (unit/integration/E2E/security/continuity/approval-gates) at ≥80% coverage; prompt-injection tests on all external-content paths; redaction regression suite; continuity drill (restore from backup, run Manual Operations Kit steps for any live function); audit-trail integrity check (no gaps); dependency + secrets audit before any deployment.

**Acceptance criteria:**
- Coverage report ≥80% on all modules
- All security tests green, including synthetic-data redaction tests
- Continuity drill documented with result (pass/fail per function)
- Risk register updated: each R01–R15 status reviewed against build state

**Testing gate:** this IS the gate — nothing proceeds to M8 until M7 passes.

**Owner approval checkpoint:** Owner signs off on the M7 test + drill report.

---

## 10. M8 — Staging & Production Readiness

**Scope:** PostgreSQL migration (blueprint §5.2 — concurrency check for multi-agent writes done first); staging environment (synthetic data, no external actions per blueprint §2.2); deployment pipeline; backup/restore schedule (blueprint §6.4 retention: 2y audit / 1y operational defaults, configurable).

**Acceptance criteria:**
- Staging run of one full content cycle succeeds with zero external actions
- Backup restored from scratch and verified
- Migration SQLite→PostgreSQL verified (same test suite green on both)

**Owner approval checkpoint (the big one):** production deployment = **Owner-approved hosting budget first** (Tier-5 financial gate, blueprint §9). No production, no external publishing, no spend until that explicit approval. M8 without budget approval ends at "staging verified, ready to deploy."

---

## 11. Effort & Sequencing Notes

- M1 ≈ smallest; M2–M4 are the weight (deterministic core is what makes the AI workforce safe — this order is deliberate: **software controls before AI reasons**).
- M6 can start after M2 and run in parallel with M4–M5 (separate codebase, no shared files).
- Everything before M8 is $0 (blueprint §9). The only money moments are: domain purchase (O4, any time), production hosting (M8 gate), paid media/tools (only after free tiers proven insufficient — each its own Tier-5 approval).
- Any milestone can pause/resume; the state machine (M2) is the single source of workflow truth.

---

## 12. What This Roadmap Does NOT Cover

- Phase 12 execution itself (that's the repository work after authorization)
- Paid-service selection beyond free-tier-first (owner-approved when needed)
- TMI or any other project (fully separate — doc 01 I3)

---

**END OF PHASE 11 ROADMAP v0.1**
