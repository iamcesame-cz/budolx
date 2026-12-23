# BUDOLX — Master Requirements Document

Version: 0.1 (Phase 1 draft) | Date: 2026-12-21
Consolidated from Master Handoff Document v1.0 + Owner answers. Companion docs: 01 (Approved Decisions), 02 (Open Questions), 04 (Risks), 05 (Scope & Exclusions).
Requirement IDs are stable — later phases trace designs back to these.

## 1. Business Purpose
- **REQ-01** BUDOLX is a faceless, AI-powered product-discovery and affiliate media business: discover worthwhile products → research → evaluate value → produce high-quality honest editorial content → distribute across platforms → earn affiliate revenue.
- **REQ-02** Operate via a coordinated AI workforce (Central AI Brain + specialized agents, shared knowledge, controlled workflows, Owner approval gates), not disconnected chatbots.
- **REQ-03** Priorities, in order: product usefulness/value, honest information, audience trust, editorial quality, sustainable affiliate economics, data-driven decisions, operational efficiency, practical automation, long-term scalability.
- **REQ-04** The system must not become a low-quality/misleading content factory.

## 2. Financial Constraint
- **REQ-05** Zero starting capital. Free tools and free tiers wherever practical.
- **REQ-06** No domain, hosting, API, software, account, affiliate program, or paid service without explicit Owner approval.
- **REQ-07** Future paid services allowed only with clear business justification + Owner approval; architecture must allow paid services to be introduced later without rebuilding (provider/channel abstraction).

## 3. Brand
- **REQ-08** Name BUDOLX; tagline "Smart Finds. Better Choices."; unified logo + X identity across tracks.
- **REQ-09** Design system: Midnight Navy / Champagne Gold / Warm Ivory / Burnt Orange; Manrope + Inter; shared layout principles and templates; only market-specific elements differ.
- **REQ-10** Domain preference budolx.com (primary) with .ph/.co secondary — availability/trademark unverified; purchase not authorized.

## 4. Audience Tracks
- **REQ-11** BUDOLX Global: international, English only. BUDOLX PH: Philippines, Taglish only.
- **REQ-12** No language mixing within a single audience-specific post.
- **REQ-13** Separate performance/analytics records per track.
- **REQ-14** Separate affiliate programs per track (international vs PH).

## 5. Content
- **REQ-15** Fully faceless: no human-like AI presenter, no virtual spokesperson, no AI influencer, no Owner face.
- **REQ-16** Premium professional cinematic quality: composition, sound design, pacing, persuasive-but-honest editorial, high-quality voiceover, clean checked subtitles, strong hooks, consistent brand presentation.
- **REQ-17** Fabrication prohibition (hard constraint): never fabricate product demonstrations, personal-use experiences, customer reviews, testimonials, specs, performance claims, comparisons, certifications or guarantees. AI-generated visuals must not misrepresent what a real product looks like or how it works.
- **REQ-18** Initial test format: vertical 9:16, ~20–45 seconds, separate Global/PH versions per topic, AI voiceover, licensed/authorized/properly-generated visuals only.
- **REQ-19** All published claims must be verifiable from documented, sourced product information (ties to memory layer 4).

## 6. Distribution
- **REQ-20** Gradual rollout: TikTok first; expand only after the production + publishing workflow is stable and reliable.
- **REQ-21** Pinterest is a separate international, English, evergreen/discovery channel — not a Taglish PH channel.
- **REQ-22** No simultaneous launch on all platforms.
- **REQ-23** Working volume proposal (1 package/day → ~4 adaptations → ~28 posts/week) is a proposal only; the system must first demonstrate sustained quality, compliance, and consistency.

## 7. Product Research & Validation
- **REQ-24** Structured product evaluation covering: audience demand, market relevance, usefulness, quality, seller credibility, price competitiveness, commission, conversion potential, competition, refund/complaint risk, content potential, availability of reliable information.
- **REQ-25** 30-day maximum initial validation window per product, with NO automatic retirement.
- **REQ-26** At window end (or earlier for serious quality/seller/policy/trust issues), classify on evidence: Continue / Retest / Pause / Retire, and record the reason for the classification.

## 8. AI Workforce
- **REQ-27** Working scope of 15 agent responsibility areas (Orchestrator, Product Research, Market Intelligence, Affiliate Economics, Quality & Risk, Portfolio Management, Content Strategy, Scriptwriting, Creative Production, Brand Trust & Compliance, Audience & Performance, Website & SEO, Customer Support & Trust, Business Ops & Reporting, Business Continuity). Not a finalized list — Phase 6 must resolve overlaps, dependencies, and missing responsibilities.
- **REQ-28** Every agent has: defined responsibilities, explicit permissions, defined I/O formats, approved tools, escalation rules, memory boundaries, logging/audit records, performance evaluation, human handover procedures.
- **REQ-29** The system must prevent agents from exceeding assigned authority (enforced in software, not prompt-only).

## 9. Central AI Brain
- **REQ-30** Receives tasks, understands business priorities, breaks work into tasks, selects agents, coordinates dependencies, manages task states, reviews outputs, resolves conflicts, requests Owner approval when required, records decisions, monitors execution, escalates critical issues.
- **REQ-31** Hybrid control: deterministic software logic governs permissions, approvals, financial calculations, workflow state, data validation, security controls, critical business rules; AI reasoning supports research, analysis, strategy, writing, creative production, interpretation, decision recommendations.
- **REQ-32** Avoid unnecessary complexity and vendor lock-in; tech candidates (Python/LangGraph/FastAPI/Pydantic/LiteLLM/providers) are unselected until Phases 4–9 complete.

## 10. Memory & Knowledge
- **REQ-33** Four approved layers: Core (stable identity/decisions/policies), Operational (current tasks/products/campaigns/status), Learning (experiments/results/lessons), Knowledge Repository (verified external info with sources).
- **REQ-34** Per-agent working memories with controlled shared access.
- **REQ-35** Verified knowledge ingestion with source attribution, verification dates, expiration, and revalidation. *M3 implementation (2026-12-23, commit daf8f71): KnowledgeRepo provenance fields `source_url`, `source_identifier`, `captured_at`, `verification_status`, `verified_by`, `verified_at`, `expires_at` + `get_knowledge_provenance()`. Known limitation: REST endpoints in `app/api/memory.py` do not route through `MemoryService`, so service-level guards (owner-only writes, audit logging, provenance defaults) apply only via the service layer — REST wiring is deferred.*
- **REQ-36** Evidence-based learning; experiment tracking; AI self-improvement only within Owner-approved boundaries.
- **REQ-37** Protection against malicious/incorrect memory updates; version history; auditable memory changes; complete traceability of important knowledge and decisions.
- **REQ-38** An AI guess must never silently become an approved business fact. Credentials and secrets are never stored in ordinary agent memory.
- **REQ-39** Claude Mem (dev tool) is not BUDOLX production memory unless the Phase 3/7 audit justifies it.

## 11. Business Continuity
- **REQ-40** The 10 approved resilience requirements: central BCM, critical-function classification, documented procedures for major failure scenarios, approved alternative providers/tools/channels, secure manual operations kit, priority-based recovery preserving unaffected operations, verified recovery order, scheduled exercises/fallback tests/simulations, Owner Command Center resilience monitoring, documented results + continuous improvement.
- **REQ-41** No single AI provider, automation platform, or distribution channel may be able to completely stop the business.

## 12. Ownership, Approvals
- **REQ-42** Owner is final authority; an agent recommendation is never an approval.
- **REQ-43** Approval system separates 7 action classes: read-only, low-risk internal, reversible operational, external, financial, high-risk, critical system changes — with approval records, audit logs, timestamps, action summaries, and explicit rejection/cancel paths.
- **REQ-44** Explicit Owner approval required (minimum list): spending, paid service activation, account creation, affiliate program application, publishing/deleting public content, external communications, policy changes, security permission changes, production deploys, critical config changes, financial settings changes.

## 13. Security & Data Governance
- **REQ-45** Security designed from the start: credential management, API key protection, least privilege, RBAC, project/tenant isolation, secure agent-to-agent communication, prompt-injection defense, untrusted-source handling, data validation, logging/auditability, backup/restore, retention, privacy controls, deletion/export, incident response, security testing.
- **REQ-46** All external content (product pages, documents, emails, retrieved content) is untrusted data, never instructions.
- **REQ-47** An installed/available plugin is not assumed safe; capabilities are verified, not assumed.

## 14. Environment & Separation
- **REQ-48** Development PC (verified 2026-12-21): i5-8265U, 8 GB RAM, Intel UHD 620, ~13 GB free on C: → local LLM inference and local video rendering are not viable; assume cloud free-tier-first for models and cloud/phone-side rendering.
- **REQ-49** BUDOLX has its own architecture, project instructions, and repository. Never merged with AI Developer Agent V1, Amansarah, Resort AI Staff, hatod kamo, TIVRO Media, KONEKTAH, or THE MODERN INDEX.
- **REQ-50** THE MODERN INDEX is fully separate (Owner decision 2026-12-21). THE SELECT JOURNAL remains TMI's backup finalist, also separate from BUDOLX.

## 15. Documentation
- **REQ-51** Maintain the 20-document master set (Master Blueprint, BRD, Technical Architecture, AI Workforce Spec, Agent Specs, Memory Spec, DB Schema, Workflow Docs, Security Architecture, Privacy Policy, Approval Policy, Risk Register, BCP, DRP, Testing Strategy, Deployment Guide, Operations Manual, Cost/Resource Plan, Maintenance Plan, Change & Decision Log) — organized, versioned, consistent.

## 16. Working Method
- **REQ-52** Taglish conversation, one phase and one major decision at a time, copy-paste-ready instructions, honest opinions with trade-offs (what it does / why / pros / cons / cost / risks / recommendation), Owner decides.
- **REQ-53** Confirm, don't claim: label confirmed facts vs proposals vs assumptions vs open questions; never claim something is tested/installed/completed without evidence.
- **REQ-54** Implementation (Phase 12) starts only on explicit Owner authorization, with version control, small changes, tests, independent review, documented decisions, approval gates.
