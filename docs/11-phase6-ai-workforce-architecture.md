# BUDOLX — Phase 6: AI Workforce Architecture

Version: 0.1 (draft) | Date: 2026-12-21
Design inputs: REQ-28, REQ-31 (Central AI Brain), Phase 5 business architecture, 15 responsibility areas.
Status: **APPROVED by Owner 2026-12-22** — baseline nine-agent architecture, with three safeguards (below). Owner's final Q1–Q4 answers recorded 2026-12-22. **Formally re-confirmed by Owner 2026-12-22 (explicit approval, post-rewind) — approval chain: E5a (doc 01), R6 (doc 02).**

## Approval Safeguards (Owner, 2026-12-22)

1. **Nine logical roles, not nine independent AI instances** — roles share one model infrastructure; independent instances only where and when needed.
2. **Architecture can evolve as BUDOLX grows**, but only through documented and approved changes (Change & Decision Log, REQ-51).
3. **The Orchestrator cannot override Owner authority**; Quality & Risk and Compliance Review each retain their respective independent review/block responsibilities.

**Approving this architecture authorizes no coding, installations, spending, or deployment.** It closes M0's nine-agent architecture gate only.

## 1. Design Principle

The workforce is a **controlled collaboration**, not a loose collection of chatbots:

- **Central AI Brain** = deterministic orchestration + decision support. It selects agents, coordinates dependencies, manages task state, and gates on approvals.
- **Specialist agents** = bounded, permissioned units that do defined work and hand off.
- **Human (Owner) intervention** only at approval gates, escalations, and ownership of critical decisions.

## 2. Central AI Brain (REQ-31)

The Brain receives tasks, understands business priorities, breaks work into manageable tasks, selects appropriate agents, coordinates dependencies, manages task states, reviews agent outputs, resolves conflicts, requests Owner approval when required, records decisions, monitors execution, escalates critical issues.

**Brain internals (design, no code yet):**

| Component | Responsibility |
|------------|----------------|
| Task Intake & Prioritization | Accept tasks from Owner/agents; rank by business priority (product value, risk, urgency) |
| Task Breakdown | Split large work into bounded tasks (input + output defined) |
| Agent Selection | Choose agent(s) based on task requirements; dependency graph check |
| Task State Machine | States: `New → InProgress → WaitingForApproval → Approved → Completed / Failed / Blocked` |
| Output Review | Compare agent output against business rules (REQ-17 fabrication ban etc.) before handoff |
| Conflict Resolution | Deterministic rule engine for contradictions (e.g., two agents give different product scores) |
| Approval Request | Emit a proposal with: action summary, affected requirements, evidence; stops until Owner approves |
| Decision Recording | Log every decision to Core Memory (Layer 1) with source and version |
| Monitoring | Track agent status, task age, approval latency; escalate if critical issue detected |
| Escalation | Route to Owner Command Center (Priority Tier) when: (a) critical compliance issue, (b) 2+ consecutive failures, (c) Owner unresponsive >72h |

**Brain authority boundaries:** The Brain cannot approve anything by itself (REQ-43: agent recommendation ≠ Owner approval). Every external-facing action (publishing, spending, account creation) requires Owner approval.

## 3. Agent Design: 15 Responsibilities → Groups

The 15 responsibility areas are regrouped into **9 agent groups** (design decision: fewer agents = less duplication, per REQ-28 "avoid unnecessary agents that simply duplicate responsibilities").

| Group | Agent responsibilities (from the 15 areas) | Boundary (input → output) |
|-------|-----------------------------------------------|---------------------------|
| **P1 Product Research** | Product Research, Market Intelligence, Affiliate Economics | Research inputs (product categories, seller lists, metrics) → Research report (findings + scores) |
| **P2 Portfolio & Content** | Product Portfolio Management, Content Strategy, Scriptwriting | Portfolio inputs (approved products) → Content plan (titles, angles, scripts) |
| **P3 Quality & Compliance** | Quality & Risk assessment, Compliance Review | Content/plan inputs → Quality report (passes/fails REQ-17 fabrication ban, REQ-18 format, REQ-46 compliance) |
| **P4 Finance & Ops** | Business Operations & Reporting | Ops inputs (task list) → Financial/ops report (spend tracking, continuity status) |
| **P5 Governance** | Approval requests + decision records | Approval proposals → Owner decision log |

**Group boundaries (permissions):**
- P1 may read product data, query external APIs (free tiers), but cannot approve.
- P2 may read product records, design content (scripts), but cannot generate visuals without an external creator.
- P3 may review content against rules, but cannot approve.
- No group can spend money, create accounts, or publish content without Owner approval (REQ-43).

## 4. Agent Interface & Communication Protocols

### 4.1 Inter-agent communication protocol
- **Format**: Structured JSON (deterministic software controls the format; AI reasoning populates content).
- **Example handoff (P1 → P2)**:
  ```json
  {
    "from": "ProductResearchAgent",
    "to": "PortfolioAgent",
    "type": "research_report",
    "data": {
      "source": "product_research_batch_001",
      "products": [
        {"id": "PRD-001", "score": 4.5, "verdict": "candidate", "evidence": ["seller_credit_ok", "commission_known"]}
      ],
      "classification": {"PRD-001": "Continue"}
    }
  }
- **Rules**:
  - Agents only read messages they are permitted to read (memory boundary REQ-34).
  - Every handoff is logged (audit trail).
  - Unknown message type → rejection with error, not guess (REQ-38 poisoning protection).

### 4.2 Human handover
- **Escalation to Owner** occurs at approval gates and critical issues (see Brain §1).
- **Handover format**: clear summary of what's blocked, why, and the options Owner may choose.

## 5. Task Lifecycle (shared with Brain state machine)

```
New → Assigned → InProgress → AwaitingApproval → Approved → Completed
   ↓                    ↓
   Failed/Blocked      (rejection) → New (retry with revised plan)
```

**Task states:**
- `New`: task registered
- `Assigned`: task given to agent(s) (dependency resolved)
- `InProgress`: agent actively working
- `AwaitingApproval`: task output ready for Owner approval (every external action)
- `Approved`: Owner approved (or default approvals: read-only tasks)
- `Completed`: task output accepted
- `Failed` / `Blocked`: terminal with error reason (logged)

**Work units:** Each task has: ID, Type, Input (data), Output (data), Dependencies, Status, Owner-required approval flag, Evidence log.

## 6. Approval Gates (REQ-43, REQ-31)

Gate list for BUDOLX workflows:

| Gate | When | Action required | Owner approval? |
|------|------|----------------|-----------------|
| Content compliance gate | Before any publishing | Review content against REQ-17 (no fabrication), REQ-18 (format), brand rules | Yes (external action) |
| Affiliate link gate | Before publishing affiliate links | Verify links resolve, commission/recruiter credibility | Yes |
| Product validation gate | After 30-day window | Classify product (Continue/Retest/Pause/Retire) + record reason | No (decision record only; no external action) |
| Spending gate | Any spend | Amount, justification, business case | Yes (financial action) |
| Account creation | Any account | Account details, intended use | Yes |
| Deployment gate | Any production deploy | Scope, rollback plan | Yes (critical system change) |
| Critical config gate | Any critical config change | Scope, impact analysis | Yes |

**Default approvals:** read-only tasks (view, research, analysis) do not require approval.

## 7. Performance Evaluation (REQ-28)

Each agent has:
- **Performance metrics**: tasks completed, output quality score (self and cross-agent review), error rate, escalation frequency, handoff latency.
- **Feedback loop**: Brain reviews agent outputs; metrics recorded in Learning Memory (Layer 3).
- **Evaluation cycles**: Weekly (internal quality), monthly (Owner review of workload/performance), after each major phase.

## 8. Agent Summary (9 agents)

| Agent | Responsibilities (from 15) | Authority |
|-------|-----------------------------|-----------|
| Orchestrator (Central AI Brain) | Task intake, breakdown, agent selection, state machine, output review, conflict resolution, escalation | Coordination only; no Owner access; all escalation via Command Center |
| Product Intelligence | Product research, market intelligence, affiliate economics | Read-only on product data |
| Product Portfolio Manager | Product lifecycle, 30-day validation window, portfolio classification | Proposes classifications; approval gate applies |
| Content Strategy & Scriptwriting | Editorial direction, content planning, AI voiceover scripts | Creation only; no publishing |
| Creative Production | Video/visual/voiceover generation (cloud-side) | Execution after approval gates |
| Quality & Risk | Factual accuracy, product trust, risk assessment | Review only; **can block publication** |
| Compliance Review | Affiliate disclosure, advertising policies, prohibited claims | Review only; **can block publication** |
| Audience & Growth Intelligence | Distribution, SEO, audience analytics, performance, support | Analytics read-only; publishing requires Owner approval |
| Memory & Knowledge Steward | 4-layer memory governance, verification, source attribution | Cannot rewrite approved decisions (Owner approval required) |

**Design note:** These are nine **logical roles sharing one model infrastructure** (not nine independent AI instances).

## 10. Design Decisions (Owner-answered 2026-12-22; doc APPROVED 2026-12-22)

| # | Question | Answer | Reasoning |
|---|----------|--------|------------|
| Q1 | Merge or split Quality & Risk and Compliance Review? | **TWO separate agents — Quality & Risk and Compliance Review; either can block publication** (Owner's final answer) | Independent risk vs. policy review; two independent block points reduce missed issues |
| Q2 | Separate MemoryAgent or Brain-managed memory? | **Separate MemoryAgent** (dedicated) | Critical boundary enforcement (REQ-34-39); a dedicated agent is the smallest enforceable unit. |
| Q3 | Total agent count? | **NINE roles: Orchestrator, Product Intelligence, Product Portfolio Manager, Content Strategy & Scriptwriting, Creative Production, Quality & Risk, Compliance Review, Audience & Growth Intelligence, Memory & Knowledge Steward.** Nine logical roles sharing model infrastructure (not independent instances). Add roles only when a proven gap appears. |
| Q4 | Does Orchestrator need direct Owner access for escalations? | **Via Command Center only** | Brain has no direct Owner contact; all escalation proposals go through the Owner Command Center (Phase 8 design). |

## 9. Design Constraints

- **Immutability**: agents produce outputs via structured handoffs; no silent state mutation (ECC rule).
- **No fabrication**: agents may not invent data; all outputs trace to evidence (REQ-24, REQ-38).
- **Provider abstraction**: all AI calls go through provider-agnostic router (LiteLLM pattern) to allow future provider changes (REQ-07/32).
- **Local-first**: BUDOLX works without internet for core workflows? — **Design decision: cloud required** for models and media generation (REQ-48); only deterministic software logic (approvals, workflow state) runs locally.

## 10. Open Design Questions (for Owner)

| # | Question | Options |
|---|----------|---------|
| Q1 | Should Quality & Risk and Compliance Review be one agent or two? | One (simpler) vs Two (specialized) |
| Q2 | Should MemoryAgent exist as a separate agent? | Yes (dedicated) vs No (Brain manages memory) |
| Q3 | How many agents total? | 9 (current design) vs fewer (merge more) |
| Q4 | Does Orchestrator need direct Owner access for escalations? | Yes (Command Center) vs No (via Command Center only) |
