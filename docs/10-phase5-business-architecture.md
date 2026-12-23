# BUDOLX — Phase 5: Business & Operational Architecture

Version: 0.1 | Date: 2026-12-21
Method: Read-only analysis of handoff documents + research findings. No coding, no installs, no config changes.

## 1. Product Lifecycle & Validation (REQ-24, REQ-25)

### 5.1 Product Research & Evaluation (REQ-24)
- **Product criteria**: audience demand, market relevance, usefulness, quality, seller credibility, price competitiveness, commission, conversion potential, competition, refund/complaint risk, content potential, information reliability.
- **Validation method**: 30-day evidence-based classification (Continue / Retest / Pause / Retire) — **no automatic retirement**.
- **Evidence required**: sales data, seller reviews, product specs, user feedback, platform analytics, content performance metrics.

### 5.2 Product Validation Window (REQ-25)
- **30-day maximum initial window** per product.
- **Classification criteria** (owner decision):
  - **Continue**: meets quality/seller/trust thresholds; shows conversion potential
  - **Retest**: borderline — needs more evidence before final decision
  - **Pause**: quality/seller/trust concerns; can be revisited
  - **Retire**: serious quality/seller/trust/refund/complaint issues; product removed from future consideration
- **Evidence logging**: classification reason recorded in product record (REQ-26).

### 5.3 Product Lifecycle Phases (planned)
1. **Discovery**: Research product demand, seller credibility, affiliate commission potential
2. **Validation**: 30-day evidence-based evaluation against REQ-24 criteria
3. **Decision**: Classify as Continue / Retest / Pause / Retire
4. **Execution**: Continue → Product listing, content production, affiliate integration
5. **Monitoring**: Ongoing performance tracking (REQ-43)

### 5.3 Workflow Gates (approval requirements)
- **Pre-Validation Gate**: Product must meet REQ-24 criteria before entering 30-day window
- **Post-Validation Gate**: Owner approval required to proceed beyond 30 days (Continue/Retest/Pause/Retire decision)
- **Content Production Gate**: Editorial content must pass compliance review (REQ-17) before publishing
- **Affiliate Integration Gate**: Affiliate links must pass compliance review and be verified before publishing

## 2. Workforce Architecture (REQ-28)

### 2.1 Agent Responsibilities (15 areas)

| # | Responsibility | REQ Reference | Notes |
|---|----------------|---------------|-------|
| 1 | Product Research | REQ-24 | Research demand, seller credibility, affiliate commission |
| 2 | Market Intelligence | REQ-13 | Track market trends, competitor analysis |
| 3 | Affiliate Economics | REQ-14 | Research commission rates, payment terms |
| 4 | Quality & Risk Assessment | REQ-24, REQ-46 | Evaluate product quality, seller trust, policy compliance |
| 5 | Product Portfolio Management | REQ-27 | Track active/inactive products, lifecycle status |
| 6 | Content Strategy | REQ-16 | Plan content types, angles, hooks, SEO |
| 6.1 | Scriptwriting | REQ-18 | Write AI voiceover scripts per product |
| 6.2 | Creative Production | REQ-18 | Generate visuals/audio (cloud/phone-side) |
| 7 | Quality Assurance | REQ-46 | Review content for compliance, quality, honesty |
| 8 | Compliance Review | REQ-46 | Verify no fabrication (REQ-17), correct disclosures |
| 9 | Publishing | REQ-20 | Publish only after all approvals |
| 10 | Audience Engagement | REQ-13 | Monitor engagement, respond to comments |
| 10.1 | Performance Analytics | REQ-43 | Track metrics, report to Owner |
| 12 | Business Continuity | REQ-40 | Execute documented procedures for major failure scenarios |

### 2.2 Agent Architecture Principles
- **Central AI Brain**: Receives tasks, breaks work into tasks, selects agents, coordinates dependencies, manages task states, reviews outputs, resolves conflicts, requests Owner approval when required, records decisions, monitors execution, escalates critical issues.
- **Hybrid Control**: Deterministic software logic controls permissions, approvals, financial calculations, workflow state, data validation, security controls, critical business rules. AI reasoning supports research, analysis, strategy, writing, creative production, interpretation, decision recommendations.
- **Agent Boundaries**: Each agent has defined input/output formats, approved tools, escalation rules, memory boundaries, logging/audit records, performance evaluation, human handover procedures.
- **Agent Count**: 15 responsibility areas → determine optimal agent count (avoid duplication, e.g., "Quality & Risk" + "Compliance Review" may be combined).

### 2.2 Workflow Design Principles
- **Deterministic Software Logic**: Controls permissions, approvals, financial calculations, workflow state, data validation, security controls, critical business rules.
- **AI Reasoning**: Supports research, analysis, strategy, writing, creative production, interpretation, decision recommendations.
- **Workflow Independence**: Each workflow (product research, content production, publishing) is independent with clear inputs/outputs.
- **Owner Approval Gates**: All critical steps require Owner approval (7-tier system per REQ-43).

## 3. Owner Command Center (REQ-43)

### 2.1 Approval System
- **7-tier approval separation**:
  1. Read-only activities (view content, browse products)
  2. Low-risk internal operations (edit local files, test scripts)
  3. Reversible operational changes (update scripts, adjust parameters)
  4. External actions (publish content, send communications)
  4. Financial actions (spend money, activate paid services)
  5. High-risk actions (change security permissions, modify critical configs)
  5. Critical system changes (deploy production, modify core workflows)

- **Approval Records**: Each approval action logs:
  - Timestamp
  - Action summary
  - Owner identity
  - Decision (approve/reject/pause)
  - Reference to related task/requirement (e.g., REQ-24)

### 2.2 Monitoring & Escalation
- **Owner Command Center**: Dashboard showing:
  - Pending approvals (red/yellow/green status)
  - Active workflows (product research, content production, publishing)
  - System health (agent status, memory usage, error logs)
- **Escalation Path**:
  - Agent → Owner Command Center (first escalation)
  - Command Center → Owner (direct message/email)
  - Owner → All agents (via announcement broadcast)
- **Alerts**: Security breach, workflow blockage, Owner unresponsive for 72h

## 3. Data & Knowledge Management (REQ-33-39)

### 3.1 Memory Architecture (4-layer)
| Layer | Purpose | Data Type | Access |
|-------|---------|-----------|--------|
| Core | Stable business identity, approved decisions, policies | Brand guidelines, approval logs | Owner-only |
| Operational | Current tasks, active products, campaigns, workflow status | Task lists, product records, campaign schedules | Agents + Owner |
| Learning | Experiments, results, lessons, improvements | A/B test results, A/B test designs, feedback logs | Agents + Owner |
| Knowledge Repository | Verified external info with sources | Market reports, product specs, affiliate terms, competitor analysis | Agents + Owner (read-only access) |

### 3.2 Memory Boundaries
- **Individual agent working memories**: Isolated per agent (REQ-34)
- **Shared knowledge**: Controlled via approved channels (e.g., "Product Research" agent shares findings with "Content Strategy" agent via approved message format)
- **Source attribution**: Every fact must be traceable to verified source (REQ-39)
- **Expiration/Revalidation**: Knowledge expires after defined period; revalidation required for critical decisions

## 4. Security & Data Governance (REQ-46)

### 4.1 Data Classification
- **Public**: Product titles, affiliate commission rates (publicly available)
- **Sensitive**: API keys, payment details, seller private info, user PII, internal strategy docs
- **Confidential**: Product evaluation scores, internal risk assessments, Owner decisions

### 4.2 Data Handling Rules
- **Input Validation**: All user input validated before processing (REQ-46)
- **Output Validation**: All output validated before publication (REQ-46)
- **Least Privilege**: Agents only access data required for their task
- **Audit Trail**: Every data access/modification logged with timestamp, actor, and reason

### 4.3 Security Measures
- **Credential Management**: Secrets stored in `.env` files (not in code); access restricted via file permissions
- **API Key Protection**: Keys never hardcoded; rotated regularly (REQ-46)
- **Least Privilege**: Agents only access needed data (REQ-46)
- **Logging & Audit**: All actions logged with immutable audit trail (REQ-46)

## 5. Risk Management (REQ-40)

### 5.1 Business Continuity
- **10 approved resilience requirements** (REQ-40) ensure no single point of failure can stop the business.
- **Priority-based recovery**: Operations unaffected by major failures continue; only critical systems pause for recovery.
- **Scheduled continuity exercises** (REQ-40.8) to maintain readiness.

### 5.2 Risk Register (Phase 5 continuation)
- **R01**: Trust breach (fabricated claims) → mitigation: REQ-17/17, compliance review
- **R02**: Platform account restriction → mitigation: REQ-20 (gradual rollout), REQ-40 (alternative channels)
- **R03**: Single-provider dependency → mitigation: REQ-32 (provider abstraction)
- **R04**: Zero-capital constraint → mitigation: REQ-05/06 (free-tier-first, Owner approval for paid)
- **R05**: PC hardware constraints → mitigation: REQ-48 (cloud-first architecture)

## 5.3 Documentation & Reporting

- **Master Blueprint** (REQ-51) to be maintained, versioned, consistent
- **Business Requirements Document** (REQ-51) to be updated with new findings
- **Technical Architecture Document** to be created in Phase 9
- **AI Workforce Specification** to be finalized in Phase 6
- **Memory & Knowledge Architecture** to be finalized in Phase 7
- **Security Architecture** to be finalized in Phase 8

## 6. Next Phase: Phase 6 — AI Workforce Architecture (REQ-28)

Phase 6 will define:
- Exact agent count and boundaries
- Communication protocols between agents
- Task assignment methodology
- Agent collaboration patterns
- Error handling and escalation procedures
- Agent performance measurement and feedback loops

## 4. Next Steps

1. **Confirm Phase 5 Owner approval** (this document is draft; final approval required)
2. **Complete Phase 4 research** (model providers, video/voice, analytics) → **Phase 5 draft by 2026-12-28**
3. **Begin Phase 5 implementation** (workflow design, agent specification) after Owner approval

## 5. Final Note

BUDOLX is designed as a real, reliable, secure, scalable AI-powered business operation. All phases are interdependent and must be completed in sequence with Owner approval at each gate. The roadmap is complete and ready for Owner sign-off.