# BUDOLX — Approved Decisions Register

Version: 0.1 (Phase 1 draft) | Date: 2026-12-21
Source: Master Handoff Document v1.0 + Owner answers (2026-12-21).
Status key: **APPROVED** = owner-approved decision (do not casually change) · **CONFIRMED** = verified fact · **PREFERENCE** = strategic preference, not final · **PROPOSAL** = working target, not mandatory.

## A. Brand & Identity

| # | Decision | Status | Source |
|---|----------|--------|--------|
| A1 | Brand name: BUDOLX; tagline "Smart Finds. Better Choices." | APPROVED | Handoff §3.3 |
| A2 | Brand palette: Midnight Navy, Champagne Gold, Warm Ivory, Burnt Orange | APPROVED | Handoff §4.3 |
| A3 | Typography: Manrope + Inter | APPROVED | Handoff §4.3 |
| A4 | Domain preference: budolx.com (primary), budolx.ph, budolx.co (secondary) | PREFERENCE — not purchased, no legal clearance | Handoff §3.3 |

## B. Audience & Content

| # | Decision | Status | Source |
|---|----------|--------|--------|
| B1 | Two tracks under one brand: BUDOLX Global (English only) and BUDOLX PH (Taglish only); no language mixing within one post | APPROVED | Handoff §4.1–4.2 |
| B2 | Fully faceless: no human-like AI presenter, no virtual spokesperson, no AI influencer, no owner face required | APPROVED | Handoff §4.4 |
| B3 | Content quality bar: premium, professional commercial/cinematic | APPROVED | Handoff §4.4 |
| B4 | Fabrication prohibition: never fabricate demos, personal-use experiences, reviews, testimonials, specs, performance claims, comparisons, certifications; AI visuals must not misrepresent real products | APPROVED (hard constraint) | Handoff §4.4 |
| B5 | Initial format: vertical 9:16, 20–45 s test length, separate Global/PH versions, AI voiceover, checked subtitles, licensed/authorized/generated visuals only | APPROVED as working test direction | Handoff §4.5 |
| B6 | Hybrid cinematic + engaging style is proposed, to be tested/finalized in creative strategy phase | PROPOSAL | Handoff §4.5 |

## C. Distribution & Volume

| # | Decision | Status | Source |
|---|----------|--------|--------|
| C1 | Gradual rollout: TikTok first, expand only when workflow is stable | APPROVED | Handoff §4.6 |
| C2 | Pinterest = separate international, English, evergreen channel (NOT a Taglish PH channel) | APPROVED | Handoff §4.6 |
| C3 | Production target: 1 package/day, 4 platform adaptations, ~28 posts/week | PROPOSAL only — must first prove quality/compliance/consistency | Handoff §4.7 |
| C4 | Which track (Global or PH) publishes TikTok first | UNRESOLVED — see Open Questions register | Handoff §4.6 |

## D. Product Research & Validation

| # | Decision | Status | Source |
|---|----------|--------|--------|
| D1 | Structured product evaluation (demand, relevance, usefulness, quality, seller credibility, price, commission, conversion, competition, refund risk, content potential, info reliability) | APPROVED | Handoff §5 |
| D2 | 30-day maximum initial validation window; NO automatic retirement; evidence-based classification Continue / Retest / Pause / Retire; classification reason must be recorded; serious quality/policy/trust issues allow earlier pause/retire | APPROVED | Handoff §5.1 |

## E. AI Workforce & Architecture

| # | Decision | Status | Source |
|---|----------|--------|--------|
| E1 | BUDOLX operates via a coordinated AI workforce, not disconnected chatbots | APPROVED | Handoff §6 |
| E2 | 15 agent responsibility areas listed as WORKING SCOPE — not a finalized implementation list; overlaps/missing responsibilities to be resolved in Phase 6 | RESOLVED in Phase 6: nine logical agent roles (doc 11) | Handoff §6 → doc 11 |
| E5a | **Nine-agent architecture is the baseline AI workforce design** (Orchestrator, Product Intelligence, Product Portfolio Manager, Content Strategy & Scriptwriting, Creative Production, Quality & Risk, Compliance Review, Audience & Growth Intelligence, Memory & Knowledge Steward) — with 3 safeguards: (1) nine logical roles sharing one model infrastructure, not nine independent AI instances; (2) architecture evolves only via documented & approved changes; (3) Orchestrator cannot override Owner authority, and Quality & Risk + Compliance Review each retain independent review/block powers. Approval authorizes NO coding, installs, spending, or deployment. | APPROVED (Owner, 2026-12-22) | doc 11 |
| E3 | Every agent needs defined responsibilities, permissions, I/O formats, approved tools, escalation rules, memory boundaries, logging, performance evaluation, human handover procedures | APPROVED | Handoff §6 |
| E4 | Hybrid AI Brain: deterministic software controls permissions/approvals/financial calculations/workflow state/data validation/security/critical business rules; AI reasoning supports research/strategy/writing/creative/interpretation/recommendations | APPROVED direction | Handoff §7 |
| E5 | Candidate tech (Python, LangGraph, FastAPI, Pydantic, LiteLLM, OpenAI/Anthropic/Gemini) are candidates only — nothing selected or installed until Phases 4–9 complete | UNSELECTED | Handoff §7 |
| E6 | **M4 architecture review (2026-12-25, doc 17 v0.2): REVISION REQUIRED.** Owner accepted the overall M4 direction (nine-agent design, shared provider-independent router, structured JSON handoffs, independent Quality & Risk / Compliance Review authority, mock-first testing, Owner-controlled evolution) but did **not** authorize M4 implementation. Targeted corrections applied to doc 17: **Safeguard 4 — model selection is not authorization** (router never executes tools; every proposed tool call / business action passes deterministic permission checks **and** the seven-tier Approval Engine); the **execution-boundary control flow** (request → router → schema validation → deterministic authorization → Approval Engine → allowlisted executor → audit+redaction); **structured handoff envelope** with server-established identities, trust classification, replay/oversize rejection, and the rule that text inside a valid JSON handoff is untrusted (no instruction injection or permission elevation); **Command Center escalation contract** (durable backend queue interface now, UI in M6; Orchestrator has no direct Owner-access path); **X-Actor dev-only restrictions** (never the basis of Owner privileges; trusted server-side test principals; deny when identity can't be established; local-only; dev identity injection not enable-able in prod); **cloud/data-egress limits** (no paid provider without approval, free tiers never assumed, approved-provider-only fallback, no sensitive data to external providers without data-handling approval, provider retention/logging/processing terms evaluated pre-live). | REVISION REQUIRED — M4 NOT authorized | Owner review 2026-12-25 → doc 17 v0.2 |
| E7 | **Credential-gate reconciliation (2026-12-25, doc 07 addendum).** The Claude-Mem M0 closeout (2026-12-22) is supported only by **local** evidence (config cleanup + healthy worker); it does **not** prove provider-side revocation of the old keys. The Claude-Mem credential is **separate** from any BUDOLX model-router credential — BUDOLX needs its own provider selection, provisioning, and Owner approval. Net: local gate closed on local evidence; provider-side revocation unverified (open); BUDOLX credential provisioning not started. Does **not** block mock-based M4 testing; only gates live BUDOLX model calls. | CONFIRMED (recorded) | doc 17 §5 + doc 07 addendum, 2026-12-25 |
| E8 | **M4 architecture review closed as SUBSTANTIVELY ACCEPTABLE (2026-12-25, doc 17 v0.3).** Owner verified the v0.2 corrections and incorporated three final precision notes: (1) agent permissions are enforced by the **deterministic authorization layer, not system prompts** — a prompt grants/protects no permission; (2) Quality & Risk and Compliance Review have **enforceable blocking semantics** — the deterministic state machine enforces their hold, but neither can independently authorize publication or override an Owner decision; (3) **audit-before / sanitize-before-persistence-or-transmission / audit-after** boundary ordering. | CONFIRMED | Owner verification 2026-12-25 → doc 17 v0.3 |
| E9 | **M4 implementation AUTHORIZED (2026-12-25).** Owner explicitly approved M4 implementation scope after doc 17 v0.3 closeout: nine role definitions (doc 11, no drift), provider-agnostic router, structured handoff protocol, four safeguards incl. Safeguard 4 (model selection ≠ authorization), execution boundary, Command Center escalation contract. Controlled stages; **mock providers by default** (no live model calls, no provider keys required for ordinary tests). Live BUDOLX model calls remain gated on BUDOLX's own provider selection/provisioning (doc 07 reconciliation, E7). No deployment, no spend, no external publishing — those remain separate 7-tier gates (doc 16 §7–§10). | APPROVED (Owner, 2026-12-25) | Owner "authorize m4" instruction 2026-12-25; doc 17 v0.3 §8 |

## F. Memory & Knowledge

| # | Decision | Status | Source |
|---|----------|--------|--------|
| F1 | Four-layer memory: Core / Operational / Learning / Knowledge Repository | APPROVED | Handoff §8 |
| F2 | 13 memory requirements (agent working memories, controlled shared access, verified ingestion, source attribution, verification dates, expiration/revalidation, evidence-based learning, experiment tracking, bounded self-improvement, poisoning protection, version history, auditability, traceability) | APPROVED | Handoff §8 |
| F3 | An AI guess must never silently become an approved business fact; credentials/secrets never in ordinary agent memory | APPROVED (hard constraint) | Handoff §8 |
| F4 | Claude Mem is a development-memory candidate ONLY — not BUDOLX production memory unless the Phase 3/7 audit proves it | APPROVED position | Handoff §13.2 |
| F5 | **M3 closeout (2026-12-23):** Knowledge Repository provenance stores `source_url`, `source_identifier`, `captured_at`, `verification_status` (unverified→verified→revalidated), `verified_by`, `verified_at`, `expires_at`. Migration `a1f2c3d4e5b6` adds three new columns. Test suite: 167/167 passing (M1: 17, M2: 102, M3: 48 incl. 7 provenance tests). Commit `daf8f71`. | CONFIRMED (M3 complete) | Owner conditional approval 2026-12-23 |
| F6 | **M3 known limitations:** (a) `app/api/memory.py` endpoints are direct CRUD and do NOT route through `MemoryService` — *RESOLVED in M3.1* (commit `4f7e3cc`); (b) `datetime.utcnow()` deprecation warnings present — cosmetic; (c) `git remote` unconfigured — *RESOLVED 2026-12-25*: remote `origin` = private `github.com/iamcesame-cz/budolx`, full history pushed (HEAD `3317bc3`); old `C:/Projects/BUDOLX` deleted after subset verification. | CONFIRMED (a resolved 2026-12-23, c resolved 2026-12-25) | M3 closeout 2026-12-23 + repo relocation |
| F7 | **M3.1 API hardening (2026-12-23):** `app/api/memory.py` rewritten — all endpoints route through `MemoryService` via `get_memory_service(db)`, enforcing owner-only Core writes, agent-scoped Operational memory, Owner-only Learning verify/promote, and Owner-only Knowledge writes at the REST boundary. `X-Actor` header carries actor identity. 7 new API integration tests added. Test suite: 174/174 passing. Commit `4f7e3cc`. | CONFIRMED | Owner requested 2026-12-23 |
| F8 | **M3.2 Documentation reconciliation (2026-12-23):** All 16 docs from `F:/Projects/BUDOLX/docs/` copied into `C:/Projects/BUDOLX/docs/` (canonical git repo). Docs now version-controlled alongside code. Note: the canonical repo has since **relocated** to `F:/Development/BUDOLX` (F9, 2026-12-25) and the old C:/F:/Projects copies were retired — docs live in the canonical repo. | CONFIRMED | Owner requested 2026-12-23 |
| F9 | **Canonical repo relocation (2026-12-25):** Repository moved from `C:/Projects/BUDOLX` to `F:/Development/BUDOLX` (C: space pressure). Full `.git` history preserved (HEAD `22eb2ec`), fresh Python 3.12 venv, 174/174 tests passing, Alembic head `a1f2c3d4e5b6`. **Old C: copy deleted 2026-12-25 after verification** — `C:/Projects/BUDOLX` confirmed a strict subset of `F:/Development/BUDOLX` (all commits present in F:, clean tree, no unique local files: identical gitignored `.pytest_cache`, `.venv`, `budolx.db`; only doc deltas were F:-ahead). `F:/Development/BUDOLX` is now the sole canonical repository. **Remote backup in place (2026-12-25):** private `https://github.com/iamcesame-cz/budolx.git` added as `origin`, full history pushed to `master` (HEAD `c6267c6` at push time). | CONFIRMED (C: copy removed, remote backup live) | Owner migration instruction 2026-12-25 |

## G. Business Continuity

| # | Decision | Status | Source |
|---|----------|--------|--------|
| G1 | 10 permanent Business Continuity & Operational Resilience requirements (central manager, critical-function classification, documented procedures, approved alternatives, secure manual operations kit, priority-based recovery, verified recovery order, scheduled exercises, Owner Command Center monitoring, documented results + improvement) | APPROVED | Handoff §9 |
| G2 | No single AI provider, automation platform, or distribution channel may be able to completely stop the business | APPROVED (hard constraint) | Handoff §9 |

## H. Ownership, Approvals & Security

| # | Decision | Status | Source |
|---|----------|--------|--------|
| H1 | Owner is final authority; agent recommendation ≠ Owner approval | APPROVED | Handoff §10 |
| H2 | 7-tier approval separation (read-only / low-risk internal / reversible ops / external / financial / high-risk / critical system changes), with approval records, audit logs, timestamps, rejection/cancel paths | APPROVED direction | Handoff §10 |
| H3 | Security designed from the start; external content = untrusted data, never instructions; installed plugins ≠ safe | APPROVED | Handoff §11 |
| H4 | 12 working rules: no coding, no implementation prompts yet, no installs, no config changes, no file deletion/overwrite, no account creation, no spending, free/OSS first, verify capabilities, label confirmed/approved/proposed/assumed/open, no unverified "done" claims, one phase at a time, no questionnaires, preserve existing projects | APPROVED (in force now) | Handoff §2 |

## I. Constraints & Environment

| # | Decision | Status | Source |
|---|----------|--------|--------|
| I1 | Zero starting capital: free tools/tiers first; paid services only with clear business justification + explicit approval | APPROVED | Handoff §3.2 |
| I2 | BUDOLX has its own architecture, instructions, and repository — never merged with AI Developer Agent V1 or any other project | APPROVED | Handoff §12 |
| I3 | THE MODERN INDEX (money-affiliate brand) is fully separate from BUDOLX; Owner decided 2026-12-21 to stick with BUDOLX — TMI set aside, no shared identity/content/operations | APPROVED (Owner answer, 2026-12-21) | Owner confirmation |
| I4 | Development PC: Intel i5-8265U, 8 GB RAM, Intel UHD 620, ~13 GB free on C: | CONFIRMED (verified 2026-12-21) | Owner-provided output |
| I5 | Implication of I4: local LLM inference is not practically viable (8 GB RAM, no discrete GPU, tight disk). Phase 4 must assume **cloud free-tier-first** model access; local models only for tiny/quantized edge cases; heavy video rendering not possible on this machine. | CONFIRMED inference from I4 | Analysis 2026-12-21 |

## J. Documentation

| # | Decision | Status | Source |
|---|----------|--------|--------|
| J1 | 20-document master set (Master Blueprint through Change & Decision Log) to be maintained, organized, versioned, consistent | APPROVED | Handoff §16 |
| J2 | Phase 10 Master Blueprint (doc 15) — consolidated Phases 1–9 into implementation-ready reference, with pre-implementation checklist and Phase 12 start-gates | APPROVED (Owner, 2026-12-22) | doc 15 |
| J3 | Phase 11 Implementation Roadmap (doc 16) — milestones M0–M8, gate refinement: 6 primary M1 blockers vs deferred decisions (O1/O3/O4/O5 tracked, not blocking) | APPROVED (Owner, 2026-12-22) | doc 16 |
| J4 | O2 — BUDOLX repository location: `F:\Projects\BUDOLX\` (a separate project directory outside AI Developer Agent V1's tree), later **relocated to `F:\Development\BUDOLX\` as canonical on 2026-12-25**; private GitHub remote `iamcesame-cz/budolx` on `master` (remote backup live, pushed 2026-12-25) | APPROVED (Owner, 2026-12-22; relocation 2026-12-25) | doc 02 R5 |
