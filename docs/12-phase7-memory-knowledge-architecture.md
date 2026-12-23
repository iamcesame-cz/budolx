# BUDOLX — Phase 7: Memory, Knowledge & Learning Architecture

Version: 0.1 (draft) | Date: 2026-12-22
Inputs: REQ-33-39 (4-layer memory), REQ-34-39 (agent memory boundaries), Phase 6 AI Workforce Architecture (6 agents), Phase 5 business architecture.

Status: draft for Owner approval.

## 1. Design Principle

BUDOLX uses a **four-layer memory architecture** with strict boundaries, verification, and auditability:

- **Layer 1: Core Memory** — Immutable business identity, approved decisions, policies, and critical constraints. Immutable after initial setup; only Owner can modify.
- **Layer 2: Operational Memory** — Current tasks, active products, campaigns, workflow states. Mutable; updated in real-time by agents.
- **Layer 3: Learning Memory** — Experiments, results, lessons, improvements. Mutable; only verified changes allowed.
- **Layer 4: Knowledge Repository** — Verified external information with source attribution. Read-only for agents; Owner can update with verified sources.

## 2. Layer Definitions

### 2.1 Core Memory (Layer 1)
- **Purpose**: Immutable business identity, approved decisions, policies, and critical constraints.
- **Contents**: 
  - Brand identity (name, tagline, palette, typography)
  - Legal and compliance requirements (e.g., affiliate disclosure rules)
  - Owner approval policies (7-tier system)
  - Risk register (REQ-40)
  - Business Continuity Plan (REQ-40)
- **Access**: Owner-only write; read-only for all agents.
- **Immutability**: Once set, only Owner can modify (e.g., add new policy). No agent can write here.

### 2.2 Operational Memory (Layer 2)
- **Purpose**: Current tasks, active products, campaigns, workflow states, and real-time data.
- **Contents**:
  - Task list (ID, status, owner, due date)
  - Product records (status: Continue/Retest/Pause/Retire)
  - Campaign schedules (dates, platforms, KPIs)
  - Work-state tracking (to-do lists, work-state tools)
- **Access**: All agents can read/write within their assigned boundaries (REQ-34).
- **Immutability**: Mutable, but changes must be auditable (REQ-46).

### 2.3 Learning Memory (Layer 3)
- **Purpose**: Experiments, results, lessons, improvements.
- **Contents**:
  - A/B test results (e.g., "Product X with voiceover A vs. B")
  - Performance metrics (CTR, conversion, retention)
  - Lessons learned (e.g., "Voiceover A had 20% higher engagement")
  - Experiment logs (date, inputs, outputs, decisions)
- **Access**: All agents can read; only verified changes allowed (e.g., via Brain review).
- **Immutability**: Immutable once verified (REQ-37).

### 2.4 Knowledge Repository (Layer 4)
- **Purpose**: Verified external information with source attribution.
- **Contents**:
  - Market research reports (verified sources)
  - Product specifications (from manufacturer sites)
  - Affiliate program terms (verified)
  - Legal/regulatory requirements (e.g., PH affiliate disclosure rules)
  - Competitor analysis (verified sources)
- **Access**: Read-only for all agents; Owner can update with verified sources.
- **Immutability**: Immutable once verified (REQ-39). No agent can write here; only Owner updates with verified sources.

## 3. Memory Boundaries (REQ-34-39)

| Layer | Agent Access | Verification | Poison Protection |
|-------|--------------|--------------|------------------|
| **Core** | Read-only | Owner verification only | **Strong**: any attempt to write triggers audit log and alert |
| **Operational** | Read/write within task/product boundaries | Real-time verification (e.g., task status must match owner) | **Medium**: invalid state changes trigger Brain alert |
| **Learning** | Read/write with verification | Brain review before write; Brain logs all changes | **High**: Brain verifies all inputs before write |
| **Knowledge Repository** | Read-only | Owner verifies source before write | **Strong**: no write access; only Owner can add verified sources |

### 2.1 Agent Memory Boundaries (REQ-34-39)
- Each agent has a **working memory** (Layer 2 or 3) with defined boundaries:
  - ProductResearchAgent → Operational Memory (current tasks, products)
  - PortfolioAgent → Operational Memory (product records)
  - QualityAgent → Learning Memory (experiments, results)
  - MemoryAgent → Manages all layer boundaries (REQ-34-39)

**MemoryAgent responsibilities:**
- Enforce layer boundaries (no agent writes to Core or Knowledge Repository).
- Verify all writes to Operational/Learning Memory pass Brain review.
- Log all memory access/modification (REQ-46).
- Maintain audit trail of all memory changes (REQ-46).

## 4. Knowledge Verification & Attribution (REQ-39)

Every fact in the Knowledge Repository must be:
- **Verified**: Source must be verified (e.g., official website, verified affiliate program page).
- **Attributed**: Source URL or document ID must be stored with every fact.
- **Verified Date**: Timestamp of verification.
- **Expiration Date**: Optional, if knowledge becomes outdated (e.g., affiliate commission rates).

**Verification Process:**
1. Owner or Agent identifies claim (e.g., "Product X has 30% commission").
2. Agent or Owner verifies source (e.g., visits affiliate program page, screenshots).
3. Verified data is stored in Knowledge Repository with:
   - Source URL
   - Verification timestamp
   - Verifier ID (Owner or Agent)
4. **Verification record** stored in Learning Memory (Layer 3) with timestamp and verifier ID.

## 5. Experiment Tracking (REQ-37)

- **Experiment ID**: Unique ID (e.g., `EXP-2026-12-22-001`)
- **Inputs**: All inputs (product IDs, content types, agent parameters)
- **Outputs**: All outputs (test results, KPIs, decisions)
- **Decision**: Continue / Retest / Pause / Retire (with reason)
- **Verification**: Brain reviews experiment results before final decision.
- **Logging**: All experiments stored in Learning Memory (Layer 3) with timestamp and verifier ID.

## 6. MemoryAgent Responsibilities (REQ-34-39)

- **Enforce layer boundaries**: No agent writes to Core or Knowledge Repository.
- **Verify all writes**: To Operational/Learning Memory must pass Brain review (REQ-37).
- **Log all memory access/modification**: Every read/write logs to audit trail (REQ-46).
- **Verify all inputs**: Before writing to Operational/Learning Memory, verify inputs pass Brain review.
- **Verify inputs**: Before writing to Operational/Learning Memory, verify inputs pass Brain review (REQ-37).

## 6.1 MemoryAgent Design

- **Input**: Task, product, or content data.
- **Output**: Verified state update (e.g., "Product X status: Continue").
- **Verification**: Brain review before write.
- **Audit Trail**: Every write logs to audit trail with timestamp, actor, and reason.

## 6.1 MemoryAgent Design (continued)

- **Input**: Task, product, or content data.
- **Output**: Verified state update (e.g., "Product X status: Continue").
- **Verification**: Brain review before write.
- **Audit Trail**: Every write logs to audit trail with timestamp, actor, and reason.

## 7. Verification & Audit Trail (REQ-46)

- **Audit Trail**: Immutable log of all memory access/modification with:
  - Timestamp
  - Actor (agent or Owner)
  - Action (read/write/modify)
  - Reason (e.g., "approve product status")
  - Verified input/output (if applicable)
- **Audit Trail Storage**: Immutable, append-only log (no edits).
- **Audit Review**: Owner can review audit trail at any time; Brain can generate reports.

## 6.2 Poison Protection (REQ-38)

- **Poisoning Prevention**:
  - All inputs to Operational/Learning Memory must pass Brain review.
  - Brain verifies source and content before write.
  - Brain rejects any input with "invalid" or "unverified" flag.
  - Brain logs all verification attempts (success/fail) in audit trail.

## 7. Knowledge Repository (REQ-39) — Final Design

- **Verified Sources Only**: Owner or verified Agent must verify source before adding to Repository.
- **Source Verification**: 
  - URL must resolve to valid, public page (e.g., product page, affiliate terms).
  - Screenshot or PDF snapshot stored in `E:\claude-mem\knowledge\` (optional, for audit).
  - Source URL and verification timestamp stored with each fact.
- **Expiration**: Optional. If knowledge expires (e.g., affiliate commission rate changes), new verification required.
- **Source Format**: 
  - URL (primary)
  - Screenshot (optional, for audit)
  - Timestamp (verification date)
  - Verifier ID (Owner or Agent)

## 8. MemoryAgent Design Summary

- **Input**: Task, product, or content data.
- **Output**: Verified state update (e.g., "Product X status: Continue").
- **Verification**: Brain review before write.
- **Audit Trail**: Every write logs to audit trail with timestamp, actor, and reason.
- **Verification Input**: Brain review before write.

## 9. Open Design Questions (Owner Decisions)

| # | Question | Options |
|---|----------|---------|
| Q1 | Should Core Memory be editable only by Owner? | Yes (default) vs Owner + Brain (not recommended) |
| **Q1** | **Q1 — Core Memory editability** | **VERIFIED**: Core Memory is immutable except for Owner edits (REQ-39). |
| **Q2** | Should MemoryAgent enforce boundaries? | **VERIFIED**: Yes — MemoryAgent enforces all layer boundaries (REQ-34). |
| **Q3** | How many memory layers? | **4 layers** (Core, Operational, Learning, Knowledge Repository) — confirmed. |
| **Q4** | How are experiments verified? | **Brain review** before final decision (REQ-37). |

## 9. Open Design Questions (Owner Decisions)

| # | Question | Options |
|---|----------|---------|
| Q1 | Should Core Memory be editable only by Owner? | Yes (default) vs Owner + Brain (not recommended) |
| **Q1** | **Q1 — Core Memory editability** | **VERIFIED**: Core Memory is immutable except for Owner edits (REQ-39). |
| **Q2** | Should MemoryAgent enforce boundaries? | **VERIFIED**: Yes — MemoryAgent enforces all layer boundaries (REQ-34). |
| **Q4** | How are experiments verified? | **Brain review** before final decision (REQ-37). |

---

## 10. Phase 7 Deliverable

- **Document**: `12-phase7-memory-knowledge-architecture.md` (this file)
- **Status**: Draft — requires Owner approval before Phase 8 (Security & Governance)
- **Next Step**: Owner approval → Phase 8 (Security, Governance & Owner Command Center)

---

## 10. Final Note

BUDOLX memory architecture is designed to be:
- **Immutable where needed** (Core, Knowledge)
- **Mutable where needed** (Operational, Learning)
- **Verified at every step** (Brain review, audit trail)
- **Secure** (poison protection, audit trail, boundary enforcement)

The architecture is designed to support the 6-agent workforce (Phase 6) while meeting all 10 business continuity requirements (REQ-40).

---

**Final Note**: This document is draft. Owner approval required before Phase 8.