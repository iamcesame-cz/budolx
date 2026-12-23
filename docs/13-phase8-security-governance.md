# BUDOLX — Phase 8: Security, Governance & Owner Command Center

Version: 0.1 (draft) | Date: 2026-12-22
Inputs: REQ-40 (Business Continuity), REQ-43 (Owner Approval), REQ-44 (Security), REQ-46 (Data Governance), Phase 5/6/7 decisions.
Status: draft for Owner approval.

## 1. Design Principle

Security is designed from the start (REQ-46), governance enforces the Owner's authority (REQ-43), and the Owner Command Center gives the Owner visibility and control over every action tier.

## 2. Security Architecture (REQ-46)

### 2.1 Security Controls

| Control | Purpose | Where applied |
|---------|---------|---------------|
| Credential management | Secrets (API keys, tokens) stored in `.env`, never hardcoded | All AI/provider/affiliate integrations |
| API key protection | Keys redacted from all logs, memory, and transcripts; never stored in ordinary agent memory | All integrations |
| Least privilege | Agents access only data required for their task | Agent permissions matrix |
| RBAC | Roles: Owner, Brain, Agent (specialist), MemoryAgent, System | All system components |
| Project/tenant isolation | No cross-project data sharing (BUDOLX projects isolated) | All storage |
| Secure agent-to-agent communication | Structured JSON over local channel; untrusted message types rejected | Inter-agent handoffs |
| Prompt injection defense | External content (product pages, docs, emails) treated as untrusted data, never as instructions | All input ingestion |
| Data validation | All inputs validated at system boundaries | All external inputs |
| Logging & auditability | Immutable audit trail for all sensitive actions | All security-relevant actions |
| Backup & restoration | Automated backups of SQLite/memory DBs, with manual restore kit | Production deployment |
| Retention policy | Data retention schedules (e.g., audit logs 2 years, operational data 1 year) | Data management |
| Privacy controls | Data deletion/export procedures | Data governance |

### 2.2 Untrusted Source Handling (REQ-46)

All external content (product pages, retrieved documents, emails, social media posts) is treated as untrusted data:

- **Rule**: External content can never override system policies, permissions, or instructions.
- **Mechanism**: Input ingestion validates source format; content is stored as data only; analysis must quote evidence.
- **Defense-in-depth**: Prompt-injection-resistant agent design (prompt templates separate data from instructions).

### 2.3 Data Governance (REQ-46)

**Data classification:**
- **Public**: Product titles, affiliate commission rates, public availability info
- **Sensitive**: API keys, payment details, seller private info, user PII
- **Confidential**: Product evaluation scores, internal risk assessments, Owner decisions

**Data handling:**
- Sensitive data: access restricted, redacted from logs/transcripts/memory
- Confidential data: audit logged, access controlled
- All data: encrypted at rest for local SQLite; backups encrypted

## 3. Security Measures in the BUDOLX-Specific Environment (Phase 2/3 findings)

| Finding | Status | Action in Phase 8 design |
|---------|--------|------------------------|
| S1 (GitHub PAT in plaintext settings.json) | Reported resolved (owner rotated) | Document; consider moving MCP config to secure store |
| OpenRouter API key in plaintext | **Unresolved** | Move keys to `.env` (read-only at runtime); document rotation procedure |
| Redaction disabled in claude-mem | **Unresolved** | BUDOLX design: redaction enabled by default for BUDOLX memory; claude-mem remains dev-only |
| Remote transmission unresolved (claude-mem spool drain) | **Unresolved** | BUDOLX: treat claude-mem as dev-tool-only; do not store BUDOLX planning data in dev-session transcripts |

**Action items for Phase 8 design:**
- All BUDOLX secrets stored in `F:\Projects\BUDOLX\.env` (never hardcoded, never in git).
- Redaction rules: all API keys, tokens, PII redacted in any log, transcript, or memory.
- Credential rotation schedule (quarterly for dev tools).

## 4. Owner Command Center (REQ-43, Phase 6 Q4)

The Owner Command Center is the single human-facing interface for all BUDOLX operations. It provides:

### 4.1 Priority Tiers

| Priority | Definition | Examples |
|----------|-------------|----------|
| **Critical** | Business-critical, urgent | Serious product safety concerns, reputation damage, system failure |
| **High** | Significant impact, action needed soon | Workflow blockage, 2+ consecutive agent failures, unexpected spend |
| **Normal** | Routine, non-urgent | Approvals with standard evidence, minor escalations |

### 4.2 Escalation Types (confirmed by Owner)

The Orchestrator creates structured escalations for:

1. Serious product safety concerns
2. Potential affiliate policy violations
3. Suspected account compromise
4. Unexpected spending or financial risk
5. Critical workflow failures
6. Conflicting agent decisions
7. Potential damage to BUDOLX's reputation

### 4.3 Command Center Capabilities

| Capability | Description |
|------------|-------------|
| Review escalations | See each: priority, issue, evidence, recommended action |
| Action controls | Approve / reject / pause / resolve each |
| Audit history | Complete trail of decisions on each escalation |
| Approval management | All approval proposals (from the 7-tier system) |
| System health dashboard | Agent status, task status, memory usage, error logs |
| Data governance view | Data classification, access controls, retention status |

### 4.4 Command Center Constraints (Q4: no unrestricted authority)

- The Orchestrator can **create escalations and coordinate approved responses** but cannot execute actions beyond its permissions.
- All actions requiring external/financial/critical permissions stop at the approval gate (REQ-43).
- Owner decisions are final.

## 5. Business Continuity (REQ-40) — Full Design

### 5.1 10 Requirements Mapping

| # | Requirement | Design in Phase 8 |
|---|--------------|-------------------|
| 1 | Centralized Business Continuity Manager | Command Center holds continuity status |
| 2 | Classification of business-critical functions and dependencies | Classify BUDOLX critical functions (content production, publishing, finance) |
| 3 | Documented continuity procedures for major failure scenarios | Documented runbooks for each critical scenario |
| 4 | Approved alternative AI providers, automation tools, distribution channels | Provider abstraction (LiteLLM pattern), channel fallbacks (TikTok/Pinterest) |
| 5 | Secure Manual Operations Kit | Offline kit (documented, scripts runnable without AI/cloud) |
| 6 | Priority-based recovery | Restore in priority order: Core → Operational → Learning |
| 7 | Verified recovery order | Documented, tested order; Business Continuity Manager verifies |
| 8 | Scheduled continuity exercises, fallback tests, recovery simulations | Documented exercise plan; run periodically |
| 9 | Owner Command Center monitoring of resilience and recovery | Command Center shows continuity status, last exercise, recovery logs |
| 10 | Documented recovery results and continuous improvement | Record each exercise + improvement |

### 5.2 Manual Operations Kit (REQ-40.5)

Documented offline capability set:
- Product data (exported CSV from Operational Memory)
- Content drafts (exported)
- Configuration (approved decisions, Core Memory export)
- Runbooks (documented in BUDOLX docs)
- Emergency procedures (critical failure response)
- Product research (manual verification methods)
- Content production (manual creation without AI)
- Publishing procedures (manual publishing without AI)
- Affiliate operations (affiliate link management and records)
- Incident response (security and operational incidents)
- Recovery checklist (step-by-step procedures)

**Location**: `F:\Projects\BUDOLX\docs\manual-operations/` (planned).

This kit includes two forms:
1. Digital documentation in the BUDOLX repository
2. Securely stored offline copy accessible when main system is unavailable

Document contents include:
- emergency-procedures.md: Critical failure response
- product-research.md: Manual product verification methods
- content-production.md: Manual content creation methods
- publishing-procedures.md: Manual publishing procedures
- affiliate-operations.md: Affiliate link management and records
- incident-response.md: Security and operational incident response
- recovery-checklist.md: Step-by-step recovery procedures
- contact-directory.md: Provider and platform support contacts

Document contents exclude secrets (API keys, passwords, recovery codes) and include only procedural documentation.

## 6. 7-Tier Approval System (REQ-43) — Final Design

| Tier | Class | Examples | Default? |
|------|-------|----------|----------|
| 1 | Read-only | View content, browse products, read audit trail | Default approval |
| 2 | Low-risk internal | Edit local files, run test scripts, adjust tool parameters | Reversible; no approval needed for local changes |
| 3 | Reversible operational | Update BUDOLX repo scripts, adjust internal workflow logic | Reversible; no approval needed |
| 4 | External actions | Publish content, send communications, publish to social | **Requires Owner approval** |
| 5 | Financial actions | Spend money, activate paid services, affiliate program application | **Requires Owner approval** |
| 6 | High-risk | Change security permissions, modify critical configs | **Requires Owner approval** |
| 7 | Critical system changes | Deploy production, modify core workflow engine | **Requires Owner approval** |

**Approval records**: Every approval logs: timestamp, action summary, Owner decision (approve/reject/pause), affected requirements.

## 7. Security Testing & Incident Response

### 7.1 Testing (REQ-46.7)

- **Security testing** (design phase): audit checklists for code, config, agent permissions.
- **Incident response** plan (documented in Phase 8 continuation):

| Phase | Action |
|-------|--------|
| Detection | Monitoring (Command Center, audit trail) |
| Containment | Revoke access, isolate agent |
| Eradication | Remove malicious data, rotate credentials |
| Recovery | Restore from backups, verify integrity |
| Lessons learned | Update Core Memory, record in Learning Memory |

## 8. Open Design Questions (Owner)

| # | Question | Options |
|---|----------|---------|
| Q1 | Should the Manual Operations Kit be a documented set of files in BUDOLX docs? | **YES** — documented `docs/manual-operations/` kit with 8 procedural documents plus a securely stored offline copy; never contains secrets. |
| Q2 | Retention periods: audit trail 2 years, operational data 1 year (default)? | **YES** — 2-year audit and 1-year operational defaults, with exceptions and configurable policies as described below. |
| Q3 | Redaction rules for BUDOLX memory: API keys/tokens/PII redacted? | **YES — mandatory by default** (Sensitive information must be automatically detected and redacted before it enters ordinary AI memory, logs, or shared knowledge). |

### Q2 Detailed Design (Owner-confirmed)

**Default retention periods:**
| Data category | Proposed retention |
|---|---|
| Audit trails | 2 years |
| Operational data | 1 year |

**Examples of audit trails (2 years):**
- Owner approvals and rejections
- Agent actions
- Permission changes
- Security events
- Critical workflow changes
- Configuration changes

**Examples of operational data (1 year):**
- Completed task records
- Routine workflow execution records
- Temporary operational logs
- Historical processing records

**Additional redaction rules (Owner confirmed):**
- Legal or security investigations can place records on retention hold
- Financial and tax records follow applicable statutory requirements
- Expired data should be securely deleted or anonymized
- Backups must follow a documented retention and deletion schedule
- Retention must be configurable rather than hardcoded

**Important:** The proposed periods are system defaults, not a declaration that every record can legally be deleted after those periods.

### Q3 Redaction Rules (Owner confirmed)

**Sensitive information must be automatically detected and redacted before it enters ordinary AI memory, logs, or shared knowledge.**

| Information | Default handling |
|---|---|
| API keys | Redact |
| Access tokens | Redact |
| Passwords | Redact |
| Authentication secrets | Redact |
| Recovery codes | Redact |
| Personal email addresses | Protect or redact when unnecessary |
| Phone numbers | Protect or redact when unnecessary |
| Personal addresses | Redact |
| Payment information | Redact |
| Sensitive personal identifiers | Redact |

**Important distinction:** Not all business information is personal information.

For example, product names, affiliate commission rates, publicly available product specifications, and business performance figures may be necessary for BUDOLX operations. We should not unnecessarily remove useful business knowledge.

**Additional recommendations:**
1. Redaction before storage, not just before displaying information
2. Redaction checks before sending data to external AI providers
3. Detection of secrets accidentally included in prompts or tool outputs
4. Restricted access to any necessary sensitive operational records
5. Audit logs for redaction events without recording the original secret
6. Tests using sample credentials and synthetic personal data

### Q3 Decision

- **Redaction is mandatory by default**
- Sensitive information is redacted before storage and before transmission to external AI providers
- Business-necessary information (product names, commission rates, etc.) is preserved
- Audit logs track redaction events without recording original secrets
- Tests use synthetic personal data

## 9. Deliverable

- **Document**: `13-phase8-security-governance.md` (this file)
- **Status**: Draft — requires Owner approval before Phase 9 (Technical Architecture).

## 10. Next Steps

1. Owner approval of this draft.
2. Phase 9: Technical Architecture (backend, frontend, DB, orchestration, model routing, deployment, backup).

---

**Final Note**: All security measures are design-phase (Phase 8); no code changes made.