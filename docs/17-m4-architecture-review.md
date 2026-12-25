# BUDOLX — M4 Architecture Review Brief

Version: 0.3 (final wording after Owner verification, 2026-12-25) | Date: 2026-12-25
Status: **REVIEW ONLY — no implementation authorized.** This brief prepares the Owner to review and authorize M4 (AI Workforce). Per doc 16 §6, M4 approval is a separate gate from M3; M3.1/M3.2 hardening did not open M4.

**Owner review outcome (2026-12-25): SUBSTANTIVELY ACCEPTABLE — architecture findings addressed, M4 implementation NOT authorized.** The v0.2 corrections (Safeguard 4, execution boundary, handoff envelope, escalation contract, X-Actor restrictions, credential reconciliation, cloud/data-egress limits) were verified and accepted, and the three final precision notes below are incorporated into this wording. Doc 11's nine-agent architecture remains separately approved. **M4 is not authorized by passing the architecture review; a separate explicit Owner go-ahead on the M4 implementation scope (nine role definitions, router, handoff protocol, safeguards) is required.**

## 1. Why this review now

M3.1 (API hardening) and M3.2 (documentation reconciliation) are closed: 174/174 tests passing, all 16 docs version-controlled in the canonical repo (`F:/Development/BUDOLX`, commit `4f7e3cc` + `263edc0`). The M3 closeout known-limitation F6(a) — REST memory endpoints bypassing `MemoryService` — is resolved. The deterministic core (M2) and memory system (M3) that M4's agents depend on are stable. M4 is the next milestone and the first one that introduces AI reasoning; it is deliberately gated so the Owner reviews the 9 role definitions before any agent is built.

## 2. What M4 is (scope, from doc 16 §6)

Nine logical agent roles as **configured definitions** — system prompt, permissions, approved tools, I/O schemas — on shared model infrastructure (doc 11). Not nine independent always-running AI instances; nine roles behind one model gateway.

> **Wording correction (Owner):** "shared model infrastructure" does **not** mean one model or one provider. It means **one common model gateway/router** that serves a set of Owner-approved models and providers, with configurable fallback.

- Provider-agnostic model router (LiteLLM pattern, blueprint §2.1). No hardcoded provider credentials in code; router fails over per config.
- Structured JSON handoffs between roles with **unknown-type rejection** — malformed/unknown handoffs are rejected and logged, never silently accepted.
- Per-agent logging into the existing audit trail.

### Roles (doc 11 baseline)
1. Orchestrator (central AI brain) · 2. Product Intelligence · 3. Product Portfolio Manager · 4. Content Strategy & Scriptwriting · 5. Creative Production · 6. Quality & Risk · 7. Compliance Review · 8. Audience & Growth Intelligence · 9. Memory & Knowledge Steward.

### Handoff protocol (structured envelope, not bare JSON)

A valid JSON payload alone does not make a safe agent-to-agent channel. Every handoff travels in a **structured envelope** that a validator rejects on any missing/invalid field:

- Schema version and message type.
- Unique message ID; task and correlation IDs.
- **Server-established** sender and recipient identities (not self-declared by the model).
- Structured payload; timestamp and provenance.
- Trust classification.

Validation must reject: unauthorized sender→recipient combinations, malformed envelopes, unknown message types, **duplicate or replayed messages**, and oversized payloads. And the core trust rule: **text inside a valid JSON message is still untrusted data** — an agent cannot use a handoff to inject new system instructions or to elevate its own permissions.

## 3. The safeguards (E5a, must hold)

1. **Shared AI infrastructure.** Nine configured roles, one common router and model infrastructure.
2. **Controlled evolution.** No autonomous changes to approved role definitions, permissions, or architecture; the architecture evolves **only** via documented, approved changes.
3. **Owner authority and independent review.** The Orchestrator cannot assume Owner authority; Quality & Risk and Compliance Review retain independent review/block power within their respective scopes.
4. **Model selection is not authorization (Owner-mandated, non-negotiable).** The router decides **which approved model** handles an inference request. It never decides **whether an action is authorized**. Every proposed tool call or business action must pass deterministic permission checks **and** the Approval Engine before execution. Model selection and action authorization are separate controls.

**Hard constraint carried from F3:** an AI guess must never silently become an approved business fact; credentials/secrets never enter ordinary agent memory.

## 4. Acceptance criteria (what "done" looks like)

- Each role's prompt/permission spec matches doc 11 exactly — no drift.
- Handoff protocol per §2: envelopes validate and reject on missing/invalid fields; **text inside a valid JSON handoff is untrusted** — no instruction injection, no permission elevation via a message.
- All model calls go through the router; router fails over per config; zero hardcoded provider credentials in code.
- **Testing policy:** ordinary M4 unit and integration tests run against a **mock provider** — no live model calls, no provider keys required. Live-provider tests are a separate, explicitly-gated step.
- Testing gate: handoff, permission, router, and targeted security tests green; 80% coverage is a baseline that does **not** replace targeted security tests on every critical permission boundary.

### Execution boundary (Owner-mandated — the main blocker for this section)

This defines exactly how an AI-generated action reaches execution. It is a **logical control flow**, not a demand to put every component inside the router:

```
Agent/Model Request (untrusted model output)
  → Model Router (selects an approved model/provider)
    → Output & Schema Validation (rejects malformed/unsupported output)
      → Deterministic Authorization (validates trusted identity, role, tool & action permissions)
        → Seven-Tier Approval Engine (applies the applicable approval policy)
          → Allowlisted Tool Executor (executes only authorized operations)
            → Audit + Redaction (records the operation; protects sensitive information)
```

**The router must never directly execute tools or actions.** A model's request to perform an action is **not** permission to perform that action. Every proposed tool call or business action passes deterministic permission checks **and** the Approval Engine before execution (Safeguard 4).

### Enforcement precision notes (Owner verification, 2026-12-25)

Three refinements that pin down where enforcement actually happens:

1. **Permissions are enforced by deterministic server-side controls, not by the prompts.** Agent prompts *describe* permitted behavior only; actual permissions are enforced by deterministic **server-side** authorization controls. A system prompt can neither grant nor protect a permission — prompts are data, not authority.
2. **Independent review blocks are enforceable, and the Orchestrator cannot override them.** Quality & Risk and Compliance Review can independently place applicable workflows on **hold**; the deterministic state machine enforces that hold, and the **Orchestrator cannot override it**. Neither reviewer can independently **authorize publication** or **override an Owner decision** — their power is block/hold, not approve.
3. **Audit and redaction happen at the correct sequence boundaries.** Redact sensitive information **before** persistence or external transmission; record the authorization decision **before** tool execution; record the execution result **afterward**. Ordering matters for a trustworthy audit trail.

### Identity requirements until M6 authentication exists

- Never grant Owner privileges based on `X-Actor` — M3.1's header is a **development-stage placeholder, not proof of identity** (client-forgeable HTTP header). Acceptable only while the app has no external surface (local-only, no public deployment, Tier-4 not reached).
- Use **trusted server-side test principals** for development tests.
- **Deny** privileged operations when authenticated identity cannot be established.
- Keep the application **local-only**; no public deployment, no externally exposed privileged API.
- Development identity injection must **not be enable-able in a production configuration**.

M4 role permission specs derive from **authenticated identity and trusted server-side authorization** (Owner auth lands in M6 — secure hashing, sessions, RBAC); until then, actor claims are untrusted input unless validated against the authenticated session.

### Command Center escalation contract

M6 (Owner Command Center) is not yet built, so M4 must define the **durable backend escalation/approval queue and its interface**; the Command Center UI connects to that interface in M6. The Orchestrator has **no direct Owner-access or Owner-permission path** — every escalation route lands in that queue.

### Router tests (explicit)

- No direct model-provider calls outside the router.
- Failover only to Owner-approved providers and models.
- No hardcoded credentials.
- **No tool execution directly from model output.**
- No permission escalation through structured handoffs.
- Audit records exist for **blocked and rejected** actions, not only allowed ones.

## 5. What blocks authorization (Owner decisions, not code)

M4 does not implement anything until these are settled. They are tracked in doc 02; the ones touching M4/M5 are:

| Open question | Blocks | Note |
|---|---|---|
| O1 — which track (Global or PH) publishes TikTok first | First production workflow, affiliate program, first 30-day batch | Deferrable for M4 code, but shapes M5 |
| O3 — volume target (28 posts/week is a proposal) | Quality/compliance load | Proposal only |
| O4 — domain strategy (budolx.com/.ph/.co) | Brand surface | Free checks; purchase is a spend decision |
| O5 — confirm Owner name to replace "Project Owner" | Approval records identity | **Defer for M4.** Use a stable internal Owner ID; display names are not authentication. |

**Defer for M4** (they shape M5/production, not the architecture): O1 (first TikTok track), O3 (publishing volume), O4 (domain purchase — separate spend approval), O5 (Owner display name — see above).

### Credential gate — reconciliation (Owner point, corrects a record inconsistency)

The Claude-Mem credential closeout recorded in **doc 07** (M0 gate, **CLOSED 2026-12-22**) and the gate my earlier draft described here as "still open, both keys need rotation" were **conflicting records**. Reconciled:

- **What doc 07's closeout actually supports:** local configuration cleanup (OpenRouter key rotated, old proxy key emptied in `settings.json`) + a healthy worker restart. **Removing a credential from local config does not prove the issuing service revoked it.** Provider-side revocation was **not** independently established. That distinction is now recorded in doc 07.
- **Project separation:** the OpenRouter credential in doc 07 is the **Claude-Mem** one. It is **not** automatically a BUDOLX model-router credential. BUDOLX needs its **own** provider selection, credential provisioning, and Owner approval — kept separate from the Claude-Mem credential.

**Consequence for M4:** this reconciliation does **not** block mock-based M4 testing (no provider calls, no keys). It only gates **live** M4 model calls, which additionally require BUDOLX's own provider to be selected and provisioned.

## 6. Cost / environment constraints

Free-first (I1): no paid services without explicit approval. Environment (I4/I5): i5-8265U, 8 GB RAM, no discrete GPU — local LLM inference is not practical. M4's router therefore assumes **cloud free-tier-first** model access; local models only for tiny/quantized edge cases. Model provider selection stays UNSELECTED (E5) until the router is Owner-approved.

**Cloud-provider and data-egress restrictions (Owner-mandated):**

1. No paid provider or model without explicit Owner approval.
2. Free-tier availability and usage limits are **never assumed** — verified per provider.
3. Provider fallback is limited to **approved** providers only.
4. No sensitive or private information is sent to external model providers without the applicable data-handling approval.
5. Provider retention, logging, and data-processing terms are evaluated **before** any live use.

## 7. Review request to the Owner — approval scope clarified

The nine-agent **logical architecture** was already formally approved in the doc 11 approval chain. This M4 review must **not reopen that decision**. The approval scopes are kept separate:

- **Doc 11 (already approved):** the nine-agent logical architecture.
- **This M4 review (separate, pending):** the role **prompt and permission implementation profiles**, the **router architecture**, and the **security safeguards** (incl. Safeguard 4 and the execution boundary).

Any change to the approved role definitions follows the documented change-approval process. Nothing in this brief authorizes coding, installs, spending, or deployment. M4 remains unauthorized until the Owner explicitly approves the implementation specification.

## 8. Next sequence (corrected — pending M4 authorization)

1. Reconcile doc 07 credential records against doc 17's security-gate reference (done — §5).
2. Finalize the nine role implementation profiles, router contract, handoff protocol, and the four safeguards.
3. Review the revised architecture against the deterministic core (M2) and memory (M3) interfaces.
4. Obtain **explicit M4 implementation authorization** from the Owner.
5. Implement in controlled stages using **mock providers by default**.
6. Complete handoff, authorization, router, audit, redaction, and failure tests.
7. Complete formal M4 closeout before any dependent production workflow.

M6 authentication can be developed separately or in parallel, but its absence must **prevent** privileged or externally exposed M4 operation (see §4 identity requirements).
