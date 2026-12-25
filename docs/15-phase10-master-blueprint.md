# BUDOLX — Master Blueprint

Version: 0.1 | Date: 2026-12-22
Status: **APPROVED by Owner 2026-12-22** — before Phase 11 (Implementation Roadmap).
Sources: All Phase 1–9 deliverables in `BUDOLX/docs/`. This document is the single source of truth for implementation.

---

## 1. Business Requirements (from Phase 1 + Phase 5)

### 1.1 Purpose
BUDOLX is a faceless, AI-powered product-discovery and affiliate media business. It discovers products, researches them, evaluates value, produces premium honest editorial content, distributes across platforms, and earns affiliate revenue — all through a coordinated AI workforce with Owner approval gates.

### 1.2 Two Audience Tracks
- **BUDOLX Global**: English only, international market, international affiliate programs.
- **BUDOLX PH**: Taglish only, Philippine market, PH affiliate programs.
- **No language mixing** within a single post. Separate analytics per track.

### 1.3 Brand
- Name: BUDOLX | Tagline: "Smart Finds. Better Choices."
- Colors: Midnight Navy, Champagne Gold, Warm Ivory, Burnt Orange
- Typography: Manrope + Inter
- Domain: budolx.com (primary), budolx.ph, budolx.co (secondary) — not purchased
- Fully faceless: no AI presenter, no virtual spokesperson, no AI influencer

### 1.4 Content (REQ-15/16/17/18)
- Premium cinematic 9:16 short-form video (20–45s initial test)
- AI voiceover, checked subtitles, licensed/generated visuals only
- **Fabrication prohibition**: never fabricate demos, reviews, testimonials, specs, claims, comparisons, certifications
- All claims traceable to sourced records

### 1.5 Distribution
- TikTok first (gradual rollout), Pinterest = international English channel
- ~28 posts/week is a PROPOSAL only, not a commitment
- No simultaneous multi-platform launch

### 1.6 Product Validation
- 30-day maximum window, NO auto-retire
- Classification: Continue / Retest / Pause / Retire (evidence-based, reason recorded)

### 1.7 Financial Constraint
- Zero starting capital. Free tools/tiers first.
- No spending, account creation, or paid service activation without explicit Owner approval.
- Architecture allows paid services later without rebuilding.

---

## 2. System Architecture (from Phase 9)

### 2.1 Layer Diagram

```
┌──────────────────────────────────────────────────────────┐
│  Owner Command Center (UI)                              │
│  — Approvals, escalations, dashboards, audit trails    │
├──────────────────────────────────────────────────────────┤
│  Frontend: React + TypeScript + Vite (PWA, responsive) │
│  — Dashboard, products, workflows, memory, approvals    │
├──────────────────────────────────────────────────────────┤
│  Backend API: Python 3.12 + FastAPI + Pydantic          │
│  — REST endpoints, validation, RBAC, audit logging     │
├──────────────────────────────────────────────────────────┤
│  Orchestration: LangGraph                               │
│  — Task state machine, agent coordination, approval     │
│    gates, workflow execution                           │
├──────────────────────────────────────────────────────────┤
│  AI Workforce: 9 logical agent roles (shared infra)    │
│  — See §3                                                │
├──────────────────────────────────────────────────────────┤
│  Memory System: 4 layers (Core/Operational/Learning/    │
│  Knowledge Repo) + MemoryAgent steward                 │
├──────────────────────────────────────────────────────────┤
│  Data Storage: SQLite + SQLAlchemy (dev/test)           │
│              PostgreSQL (production, later)             │
├──────────────────────────────────────────────────────────┤
│  Model Routing: Provider-agnostic (LiteLLM pattern)     │
│  — Free-tier first (OpenRouter nvidia/nemotron-3.5)    │
├──────────────────────────────────────────────────────────┤
│  External: Cloud free-tier (video/voice/publishing)     │
└──────────────────────────────────────────────────────────┘
```

### 2.2 Three Environments
| Environment | Purpose | Data | Publishing |
|-------------|---------|------|------------|
| **dev** | Build & experiment | Local SQLite | No external actions |
| **staging** | Verify changes | Separate DB (synthetic data) | No external actions |
| **production** | Live BUDOLX operations | PostgreSQL | TikTok/Pinterest (with approvals) |

### 2.3 Deployment Progression
1. Local development (Windows, `F:\Projects\BUDOLX\`)
2. Local integration testing
3. Staging environment
4. Production deployment (cloud, after Owner budget approval)

---

## 3. AI Workforce Architecture (from Phase 6 — PROPOSED, pending Owner approval)

### 3.1 The 9 Agent Roles

| # | Agent | Core Responsibilities |
|---|-------|-----------------------|
| 1 | **Orchestrator (Central AI Brain)** | Task intake, breakdown, agent selection, state machine, output review, conflict resolution, approval requests, escalation |
| 2 | **Product Intelligence** | Product research, market intelligence, affiliate economics |
| 3 | **Product Portfolio Manager** | Product lifecycle, validation (30-day window), portfolio decisions |
| 4 | **Content Strategy & Scriptwriting** | Editorial direction, content planning, AI voiceover scripts |
| 5 | **Creative Production** | Video/visuals/voiceover asset generation (cloud-side) |
| 6 | **Quality & Risk** | Factual accuracy, product trust, risk assessment |
| 7 | **Compliance Review** | Affiliate disclosure, advertising policies, prohibited claims |
| 8 | **Audience & Growth Intelligence** | Distribution, SEO, audience analytics, performance, customer support |
| 9 | **Memory & Knowledge Steward** | Knowledge governance, 4-layer memory operations, verification, source attribution |

### 3.2 Key Design Decisions
- **Shared model infrastructure**: 9 logical roles, not 9 independent AI instances. Separate sessions only when needed.
- **Dual quality gates**: Quality & Risk AND Compliance Review independently review; either can block publication.
- **MemoryAgent restriction**: Must not rewrite approved business decisions or permanent policies. Owner approval required for protected knowledge.
- **Orchestrator constraint**: No direct Owner access; all escalation through Command Center.
- **Deterministic vs AI split**: Software controls permissions/approvals/financials/workflow state; AI supports research/writing/strategy/creative.

### 3.3 Communication Protocol
- Structured JSON handoffs between agents
- Unknown message types rejected (poisoning protection)
- Every handoff logged (audit trail)

---

## 4. Memory & Knowledge Architecture (from Phase 7)

| Layer | Contents | Write Access | Read Access |
|-------|----------|-------------|-------------|
| **Core (L1)** | Brand identity, approved decisions, policies, constraints | Owner only | All agents |
| **Operational (L2)** | Tasks, products, campaigns, workflow states | Agents within boundaries (Brain-verified) | Agents + Owner |
| **Learning (L3)** | Experiments, results, lessons, improvements | Verified changes only (Brain review) | Agents + Owner |
| **Knowledge Repo (L4)** | Verified external info with source attribution | Owner only | All agents (read-only) |

**Poison protection**: AI guesses never silently become approved facts. All external content is untrusted data. Credentials never in ordinary memory.

---

## 5. Database Architecture (from Phase 9)

### 5.1 Initial Schema (SQLite + SQLAlchemy)

| Table | Key columns |
|-------|-------------|
| `tasks` | id, type, status, input, output, dependencies, created_at, updated_at |
| `product_records` | id, name, category, track (global/ph), status, commission, seller, evidence_refs, created_at |
| `product_evaluations` | id, product_id, score, classification, reason, evaluator, date |
| `approvals` | id, task_id, tier, action_summary, decision, owner, timestamp |
| `agent_actions` | id, agent_role, task_id, input_ref, output_ref, timestamp |
| `memory_core` | id, key, value, version, approved_by, timestamp |
| `memory_operational` | id, agent_id, task_id, key, value, timestamp |
| `memory_learning` | id, experiment_id, input, output, lesson, verified, timestamp |
| `knowledge_repo` | id, topic, content, source_url, verified_by, verified_at, expires_at |
| `audit_trail` | id, actor, action, target, reason, timestamp |
| `redaction_events` | id, timestamp, data_type, action_taken |

### 5.2 Migration to PostgreSQL
- SQLAlchemy models are portable (no SQLite-only features)
- Alembic migrations for schema versioning
- Concurrency check before multi-agent simultaneous writes
- Triggered when production deployment is approved

---

## 6. Security & Governance (from Phase 8)

### 6.1 7-Tier Approval System

| Tier | Class | Owner Approval? |
|------|-------|-----------------|
| 1 | Read-only | No |
| 2 | Low-risk internal | No |
| 3 | Reversible operational | No |
| 4 | External actions (publish, communicate) | **Yes** |
| 5 | Financial actions (spend, paid services) | **Yes** |
| 6 | High-risk (security, critical config) | **Yes** |
| 7 | Critical system changes (deploy, core engine) | **Yes** |

### 6.2 Owner Command Center
- Priority tiers: Critical / High / Normal
- 7 escalation types (safety, policy, compromise, spend, workflow, conflict, reputation)
- Full audit history, approval management, system health, data governance view
- Orchestrator has NO direct Owner access; all interaction through Command Center

### 6.3 Redaction (Mandatory Default)
- Redact: API keys, tokens, passwords, auth secrets, recovery codes, payment info, PII
- Preserve: product names, commission rates, public specs, business performance
- Redact BEFORE storage AND before sending to external AI providers
- Audit redaction events (log the event, never the original secret)

### 6.4 Data Retention
- Audit trails: 2 years (configurable)
- Operational data: 1 year (configurable)
- Retention holds for legal/security investigations
- Financial/tax records follow statutory requirements
- Expired data: securely deleted or anonymized

### 6.5 Business Continuity
- 10 approved requirements (REQ-40)
- Manual Operations Kit: `docs/manual-operations/` (8 docs + secure offline copy, no secrets)
- Recovery order: Core → Operational → Learning
- No single provider/platform/channel can stop the business

---

## 7. Integration Map (from Phase 4 + Phase 9)

| Integration | Approach | Status |
|-------------|----------|--------|
| LLM provider | Provider-agnostic router (LiteLLM pattern); OpenRouter free tier first | Design complete; provider not yet selected/finalized |
| Video generation | Cloud free-tier (e.g., Runway, Pika, or similar) | Phase 4 research incomplete; needs Owner budget check |
| Voice generation | Cloud free-tier TTS | Phase 4 research incomplete |
| TikTok publishing | API or manual (Owner account) | Phase 5: gradual rollout, approval-gated |
| Pinterest | International English channel | Phase 5 design; separate from PH track |
| Analytics | GitHub Pages CSV (zero-capital baseline); hosted analytics later | Phase 4 recommendation |
| Affiliate programs | Platform-specific (SHOPLINE, CJ, Amazon PH, etc.) | Phase 5: track-specific research |
| Database | SQLite (dev) → PostgreSQL (prod) | Phase 9 design |
| Hosting | Local dev → cloud (Supabase/Render/Fly) after Owner approval | Phase 9 design |

---

## 8. Testing Strategy

| Level | Scope |
|-------|-------|
| Unit | Pydantic validators, business rule functions, memory layer access control |
| Integration | FastAPI endpoints, LangGraph workflow execution, SQLite queries |
| E2E | Full task lifecycle: intake → agent execution → approval → completion |
| Security | RBAC boundary tests, prompt injection tests, redaction tests (synthetic data) |
| Continuity | Manual operations kit drills, backup/restore simulation |
| Approval gates | 7-tier approval enforcement (each tier tested) |

---

## 9. Cost Management (Zero-Capital Constraint)

| Item | Current cost | When cost appears | Owner action |
|------|-------------|-------------------|--------------|
| Python/FastAPI/React | $0 | Never | None |
| SQLite/PostgreSQL | $0 (SQLite) → ~$5/mo VPS (PostgreSQL) | Production deployment | Approve hosting budget |
| OpenRouter free tier | $0 | Until free quota exhausted | Approve paid API budget |
| Video/voice generation | $0 (free tier) → ~$20-50/mo | Content production scale-up | Approve media budget |
| Domain (budolx.com) | ~$12/yr | When brand goes public | Approve domain purchase |
| Hosting (cloud) | $0 → ~$5-20/mo | Production deployment | Approve hosting |

**Rule**: No cost is incurred without explicit Owner approval (REQ-06).

---

## 10. Monitoring & Observability

| Signal | Source | Alert |
|--------|--------|-------|
| Agent task status | LangGraph state | Stuck > 24h |
| Approval latency | `approvals` table | Pending > 72h |
| Model provider health | Router response codes | 3+ consecutive failures |
| Memory DB size | SQLite `PRAGMA page_count` | Growth > 100 MB |
| Redaction events | `redaction_events` table | New pattern detected |
| Business continuity | Command Center dashboard | Critical function down |
| Audit trail completeness | `audit_trail` table | Gaps > 1h in production |

---

## 11. Human Handover (Owner Authority)

The Owner is the final authority at every gate:
- Approve/reject/pause any task at any tier
- Override any agent recommendation
- Pause or resume the entire system
- Inspect all audit trails and memory
- Trigger continuity procedures
- Disable any agent role
- Review business continuity status via Command Center

---

## 12. Maintenance & Operations

- **Weekly**: Agent performance review (error rates, handoff latency, approval turnaround)
- **Monthly**: Owner review of operational metrics, memory layer integrity, backup verification
- **Quarterly**: Credential rotation (dev tools), continuity exercise (simulated failure)
- **After each major phase**: Architecture review, risk register update
- **Continuous**: Redaction monitoring, security event monitoring, audit trail integrity

---

## 13. Commercial & Operational Considerations

- **Revenue model**: Affiliate commissions (no product sales, no ad revenue in V1)
- **Scaling path**: 1 product/day → 4 platform adaptations → ~28 posts/week (PROPOSAL)
- **Quality bar**: Honest editorial, premium cinematic — no content factory
- **Trust as moat**: Fabrication prohibition (REQ-17) is non-negotiable
- **Track expansion**: Global + PH tracks under one brand; additional markets possible later
- **Revenue tracking**: Per-track, per-product, per-platform analytics (separate records per REQ-13)

---

### Additional operational considerations

- **Product discovery pipeline**: Ongoing, structured (REQ-24 criteria)
- **Competitive landscape**: Differentiated by honesty + premium production quality (not volume)
- **Regulatory considerations**: PH affiliate disclosure requirements (research item Q3, Phase 4)
- **IP considerations**: BUDOLX brand, content, and workflow documentation are Owner assets
- **Exit/continuity**: Manual Operations Kit ensures business can operate without AI (REQ-40)

---

## 14. Document Index (BUDOLX/docs/)

| File | Phase | Content | Status |
|------|-------|---------|--------|
| 01-approved-decisions-register.md | 1 | Decision register A–J; per-item status labels | Approved register (APPROVED/CONFIRMED/PREFERENCE/PROPOSAL) |
| 02-open-questions-register.md | 1 | Resolved + open + deferred questions | Open (O1–O5, Q1–Q6, D1–D6) |
| 03-master-requirements.md | 1 | 54 requirements REQ-01…REQ-54 (count verified 2026-12-22) | Approved |
| 04-risk-register.md | 1 | 15 risks R01–R15 with L/I/mitigation/status (verified 2026-12-22) | Approved |
| 05-scope-and-exclusions.md | 1 | In/out of scope | Approved |
| 06-phase2-audit.md | 2 | Environment baseline audit (S1–S5) | Complete |
| 07-claude-mem-audit.md | 3 (ref. Phase 2) | Claude-mem security deep-dive | Complete |
| 08-phase4-research-model-providers.md | 4a | Model provider/gateway research | Research (gaps open) |
| 08b-phase4b-research-market-media-affiliate-ph-legal.md | 4b | Market, Media, Affiliate & Philippine Regulatory Research | Research complete — for Owner review |
| 09-phase4-research-analytics.md | 4c | Analytics platform research | Research (gaps open) |
| 10-phase5-business-architecture.md | 5 | Business & operational architecture | Approved |
| 11-phase6-ai-workforce-architecture.md | 6 | AI workforce design (9 agents) | **APPROVED (Owner, 2026-12-22) — with 3 safeguards** |
| 12-phase7-memory-knowledge-architecture.md | 7 | 4-layer memory architecture | Approved |
| 13-phase8-security-governance.md | 8 | Security, governance, Command Center | Approved |
| 14-phase9-technical-architecture.md | 9 | Technical stack & deployment | Approved |
| 15-phase10-master-blueprint.md | 10 | THIS BLUEPRINT | DRAFT — pending Owner approval |
| 16-implementation-roadmap.md | 11 | Prioritized implementation sequence (M0–M8), milestones, dependencies, acceptance criteria, testing gates, and Owner approval checkpoints | APPROVED (Owner, 2026-12-22) |

**Status legend (used across all BUDOLX docs):** Approved = Owner-approved · Proposed = recommendation, needs approval · Open = no final decision · Deferred = intentionally postponed · Rejected = not chosen by Owner. Doc 01 labels every item explicitly; anything not yet Owner-approved is marked PROPOSAL or PREFERENCE there and in the phase docs — never APPROVED.

**Phase 4b scope (Owner decision, 2026-12-22):** defined as **Market, Media, Affiliate & Philippine Regulatory Research** — (1) media & content-production tools, (2) affiliate networks/commissions/eligibility/operating requirements, (3) PH legal, advertising, privacy & affiliate-disclosure requirements. Phase 4c (Analytics, doc 09) is retained as a separate phase. No content is invented before the research runs; findings land in a new doc 08b.

---

## 15. Pre-Implementation Checklist & Approval Gates

Gate refinement (Owner review, 2026-12-22): items marked **(blocking)** must close before M1; items marked **(deferred)** are tracked and may be resolved while foundational components are built.

- [x] Owner approves this Master Blueprint (2026-12-22)
- [x] **(blocking)** Owner formally approves doc 11 (9-agent architecture) — ✅ APPROVED 2026-12-22 with 3 safeguards; authorizes no coding/installs/spending/deployment
- [x] **(blocking)** This roadmap (doc 16) approved — APPROVED by Owner 2026-12-22
- [x] **(blocking)** Final BUDOLX repository location decided (O2): `F:\Projects\BUDOLX\` decided 2026-12-22, **relocated to `F:\Development\BUDOLX\` as canonical 2026-12-25** — separate from V1 (R12). Remote backup live: private `github.com/iamcesame-cz/budolx` on `master`. `.gitignore` protects `.env`, secrets, local DBs; `.env.example` holds placeholders
- [ ] **(blocking)** Rotate the two keys redacted in doc 07 (OpenRouter + proxy) — Owner action; verify old values no longer work and are absent from logs/history. *Status (2026-12-25): local cleanup done for the Claude-Mem credential (doc 07); provider-side revocation unverified (open). BUDOLX router credentials not provisioned (separate, not needed for mock-based M4 testing).*
- [x] **(blocking)** Approved and verified Python 3.12 environment — DONE 2026-12-25: `F:/Development/BUDOLX/.venv`, deps installed, 174/174 tests green, Alembic head verified. Existing 3.15.2 installation left intact.
- [x] **(blocking)** `git init` at the approved repo location + repo committed/pushed (no secrets in git) — DONE 2026-12-25 at `F:/Development/BUDOLX`; remote `origin` = private `iamcesame-cz/budolx`; `.gitignore` guards `.env`/secrets/local DBs.
- [x] **(conditional)** Phase 4b decision (media tools / affiliate networks / PH legal disclosure) — ✅ SCOPE DEFINED 2026-12-22; research complete in doc 08b. Findings: no free AI video generator allows commercial use; Google Cloud TTS + Azure TTS are only free commercial-safe voice with Filipino (payment card needed); Lazada PH + TikTok Shop PH + SHOPLINE are PH shortlist; PH affiliate disclosure derives from DTI "material connection" (contradicted by secondary sources — needs lawyer); BIR Form 1901 + DTI name registration + LGU permit required once revenue starts; DPA applies if analytics capture IP/cookies.
- [ ] **(deferred)** O1: which track publishes on TikTok first
- [ ] **(deferred)** O3: launch volume target (REQ-23 stays PROPOSAL; provisional planning assumption only)
- [ ] **(deferred)** O4: domain purchase (separate Tier-5 spend approval when pursued)
- [ ] **(deferred)** O5: owner display name (temporary internal identifier until decided)
- [ ] Manual Operations Kit: architecture + directory structure planned in the documentation phase; operational procedures & templates completed before launch-readiness approval — does not block initial implementation
- [ ] Risk register reviewed and updated; hosting budget approval (when M8 production readiness is reached)

### When implementation (Phase 12) begins

Phase 12 is repository work — no Phase 12 document is created in advance. It begins only when ALL THREE are true:

1. This Master Blueprint is Owner-approved.
2. The Phase 11 roadmap (doc 16, with acceptance criteria + testing gates) is Owner-approved.
3. The Owner explicitly authorizes implementation work.

Even after authorization, every external, financial, or critical action still passes the 7-tier approval gates (§6.1) via the Owner Command Center.

---

**END OF MASTER BLUEPRINT v0.1**
