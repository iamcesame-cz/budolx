# BUDOLX — M4 Architecture Review Brief

Version: 0.1 (draft for Owner review) | Date: 2026-12-25
Status: **REVIEW ONLY — no implementation authorized.** This brief prepares the Owner to review and authorize M4 (AI Workforce). Per doc 16 §6, M4 approval is a separate gate from M3; M3.1/M3.2 hardening did not open M4.

## 1. Why this review now

M3.1 (API hardening) and M3.2 (documentation reconciliation) are closed: 174/174 tests passing, all 16 docs version-controlled in the canonical repo (`C:/Projects/BUDOLX`, commit `4f7e3cc` + `263edc0`). The M3 closeout known-limitation F6(a) — REST memory endpoints bypassing `MemoryService` — is resolved. The deterministic core (M2) and memory system (M3) that M4's agents depend on are stable. M4 is the next milestone and the first one that introduces AI reasoning; it is deliberately gated so the Owner reviews the 9 role definitions before any agent is built.

## 2. What M4 is (scope, from doc 16 §6)

Nine logical agent roles as **configured definitions** — system prompt, permissions, approved tools, I/O schemas — on a single shared model infrastructure (doc 11). Not nine independent AI instances; one inference backend, nine roles.

- Provider-agnostic model router (LiteLLM pattern, blueprint §2.1). No hardcoded provider credentials in code; router fails over per config.
- Structured JSON handoffs between roles with **unknown-type rejection** — malformed/unknown handoffs are rejected and logged, never silently accepted.
- Per-agent logging into the existing audit trail.

### Roles (doc 11 baseline)
Orchestrator · Product Intelligence · Product Portfolio Manager · Content Strategy & Scriptwriting · Creative Production · Quality & Risk · Compliance Review · Audience & Growth Intelligence · Memory & Knowledge Steward.

## 3. The three safeguards (E5a, must hold)

1. Nine logical roles share **one** model infrastructure — not nine disconnected AI agents.
2. The architecture evolves **only** via documented, approved changes.
3. The Orchestrator **cannot** override Owner authority; Quality & Risk and Compliance Review each retain independent review/block power.

**Hard constraint carried from F3:** an AI guess must never silently become an approved business fact; credentials/secrets never enter ordinary agent memory.

## 4. Acceptance criteria (what "done" looks like)

- Each role's prompt/permission spec matches doc 11 exactly — no drift.
- Code-level test: Orchestrator has **no** Owner-access path; every escalation route lands in the Command Center queue.
- Handoff protocol: valid JSON moves between roles; malformed/unknown handoffs rejected and logged.
- All model calls go through the router; router fails over per config; zero hardcoded provider credentials in code.
- **Identity boundary:** M3.1's `X-Actor` header is a **development-stage placeholder, not proof of identity** — HTTP headers are client-forgeable. It is acceptable only while the app has no external surface (no public deployment; Tier-4 not reached). M4 role permission specs must derive from **authenticated identity and trusted server-side authorization** (Owner auth lands in M6, blueprint §2.1/Q3 Phase 9: secure hashing, sessions, RBAC); until then, M4 code must treat actor claims as untrusted input unless validated against the authenticated session.
- **Testing policy:** ordinary M4 unit and integration tests run against a **mock provider** — no live model calls, no provider keys required. Live-provider tests are a separate, explicitly-gated step that requires the doc 07 key-rotation gate closed.
- Testing gate: handoff protocol tests, permission boundary tests, router unit tests green; 80% coverage.

## 5. What blocks authorization (Owner decisions, not code)

M4 does not implement anything until these are settled. They are tracked in doc 02; the ones touching M4/M5 are:

| Open question | Blocks | Note |
|---|---|---|
| O1 — which track (Global or PH) publishes TikTok first | First production workflow, affiliate program, first 30-day batch | Deferrable for M4 code, but shapes M5 |
| O3 — volume target (28 posts/week is a proposal) | Quality/compliance load | Proposal only |
| O4 — domain strategy (budolx.com/.ph/.co) | Brand surface | Free checks; purchase is a spend decision |
| O5 — confirm Owner name to replace "Project Owner" | Approval records identity | Trivial; do early |
| OpenRouter key rotation (doc 07, M0 gate) | Any cloud model access | **M4's router needs working provider keys.** Owner action, 4 sub-items (rotate OpenRouter + proxy keys, verify old revoked, store new securely). Gate must close before M4 tests run real model calls. |

## 6. Cost / environment constraints

Free-first (I1): no paid services without explicit approval. Environment (I4/I5): i5-8265U, 8 GB RAM, no discrete GPU — local LLM inference is not practical. M4's router therefore assumes **cloud free-tier-first** model access; local models only for tiny/quantized edge cases. Model provider selection stays UNSELECTED (E5) until the router is Owner-approved.

## 7. Review request to the Owner

One review, not nine: the Owner approves the 9 role definitions (prompts + permissions) as one package, plus the router pattern and the three safeguards. Until that approval, M4 remains unauthorized. Nothing in this brief authorizes coding, installs, spending, or deployment.

## 8. Suggested next sequence (pending M4 authorization)

1. Owner closes O5 (trivial) and starts OpenRouter key rotation (doc 07) so the router has working keys.
2. Owner reviews doc 11 nine-role definitions + router + 3 safeguards → **M4 authorization**.
3. M4 implementation: role definition modules, JSON handoff protocol + unknown-type rejection, model router, per-agent audit logging.
4. M4 testing gate: handoff/permission/router tests green, 80% coverage → M4 closeout.
5. M5 (content pipeline) and M6 (Owner Command Center) follow; M6 can run in parallel after M2.
