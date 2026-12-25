# BUDOLX — Production Readiness Review (Draft v0.1)

Version: 0.1 | Date: 2026-12-26
Status: **PLANNING GATE — no deployment, no spend, no production activation yet.**
Scope: Final decision gate before production deployment. Reviews infrastructure, compliance, operations, and business readiness. All findings are research-only; no live services are provisioned, no credentials are generated, and no spending is authorized in this document.

---

## 1. Executive Summary & Go/No-Go Checklist

| Criterion | Current State | Decision | Owner Evidence Required |
|-----------|-------------|----------|------------------------|
| **Staging verified** | 271/271 tests pass; staging gate enforcement (effect_scope + APP_STAGING) verified; full content cycle simulation passes with synthetic data. | ✅ Ready to proceed to production review. | Staging closeout report (M8). |
| **Production infrastructure** | No hosting, database, or deployment configured. SQLite remains dev+staging DB (per M8 instructions: PostgreSQL migration planning only; no psycopg2, no migration, no hosting provisioned). | ❌ Not yet. Infrastructure must be selected and budget-gated. | Hosting cost table + provider selection + Owner approval. |
| **Provider selection** | OpenRouter used as free-tier reference model (`nvidia/nemotron-3.5-lightning:free`) under provider abstraction (REQ-07/32). No other provider installed, no API keys. | ⚠️ In progress. Evaluate paid-tier need vs free-tier sufficiency. | Provider shortlist + cost estimate + Owner approval. |
| **Affiliate program readiness** | Global shortlist: Amazon Associates, Awin/ShareASale, TikTok Shop International. PH shortlist: Lazada PH, TikTok Shop PH, SHOPLINE. PH affiliate disclosure statute **unverified** (contradiction: DTI cites RA 11967 §§21-22, secondary guides do not find the clause). | ⚠️ Not yet. Legal compliance review required. | Legal counsel sign-off or Owner waiver + affiliate program selection. |
| **PH regulatory compliance** | RA 10173 (Data Privacy Act) applies if analytics capture IP/cookies. NPC registration + DPO required if thresholds met — "page views only, no PII" is **not** automatically exempt. BIR registration (Form 1901) required once revenue starts. 8% flat tax on gross receipts (above ₱250k/yr). PH deceptive ad laws (RA 7394, RA 11967 §29) apply; AI-fabricated claims are the real exposure. | ⚠️ Not yet. Compliance audit and registration required. | Legal/DPA compliance audit + BIR registration evidence. |
| **AI content labeling & fabrication prohibition** | REQ-17 enforcement: no fabricated market evidence; synthetic validation time never as actual 30-day evidence. Fabrication ban on provider calls, spending, deployment. | ✅ Enforced in code; confirmed by 271 tests passing. | Code review sign-off. |
| **Monitoring, recovery, and ops** | Backup/restore drill verified (M8.3): snapshot → checksum → isolated restore → integrity check → live DB untouched. Evidence logged in `backup_evidence.log`. Quarterly drill procedure documented. Automated monitoring not yet configured. | ⚠️ Partially ready. Backup drills verified; monitoring not yet configured. | Monitoring config + recovery procedure sign-off. |
| **Budget / spending** | **$0** to date (REQ-06 zero-capital rule strictly observed). No provider top-ups, no hosting, no paid AI services, no affiliate program spend. | ❌ Not authorized. Any spend requires explicit Tier-5 Owner approval. | Owner-authorized spending plan. |

**Go/No-Go Bottom Line:** Proceed to infrastructure selection + legal compliance review → Owner authorization of budget → Production deployment. Do **not** push to production before the Owner explicitly approves the checklist above.

---

## 2. Infrastructure Research

### 2.1 Hosting / Backend Options (Free Tier First, Paid After Owner Approval)

| Provider | Free Tier Offering | PostgreSQL | FastAPI Compatibility | Monthly Cost (after free) | Notes |
|----------|-------------------|------------|----------------------|--------------------------|-------|
| **Render** | Free tier: web service + managed Postgres (10MB DB, 300hrs/mo) | ✅ Managed Postgres (limited) | ✅ Standard Python env (uvicorn) | $0 → $20–140 after free credits expire | Good for prototype; managed Postgres is limited; custom domains on paid |
| **Fly.io** | Free tier: app VM + shared-postgres (3MB, 3-month expiry) | ✅ Shared Postgres (limited) | ✅ Docker + Fly launch | $0 → $25+ after free expiry | Good for dev; shared Postgres is tiny; per-hour billing after free |
| **Railway** | Free trial: $5 credit (30 days), then pay-as-you-go | ❌ No free tier (PaaS) | ✅ Docker + Railway deploy | $0 → variable | Good for short demos; requires card on file. |
| **Supabase** | Free tier: Postgres + edge functions + auth + storage | ✅ Postgres (unlimited within free quotas) | ✅ Go true supabase | $0 → usage-based after free quotas | Best Postgres option; includes auth/storage. |
| **Neon** | Serverless Postgres free tier | ✅ Serverless Postgres | ✅ Connection string compatible | $0 → usage-based | Serverless Postgres; good for low-traffic. |
| **Heroku** | Free tier discontinued (Aug 2022) | ❌ | ❌ | N/A | Not viable. |

**Recommendation:** **Supabase** (free Postgres + edge functions + auth) or **Render** (free tier + managed Postgres). Both are Python-FastAPI-compatible. Decision requires Owner approval (Tier-5 financial gate) before any account creation or credit card on file.

### 2.2 Model Provider / AI Service Options

| Provider | Free Tier | Cost After Free | Notes |
|----------|-----------|----------------|-------|
| **OpenRouter** | `nvidia/nemotron-3.5-lightning:free` available; OpenAI-compatible key pattern; actual limits unverified (gap from Phase 4a research). | Usage-based beyond free quota. | Already-in-use reference point; limits need verification. |
| **Google Cloud TTS** | 4M chars/mo; Filipino voices (`fil-PH`) allowed commercially within quota. | Usage-based beyond 4M chars/mo. | Requires GCP project + payment card on file → **Tier-5 approval for account creation**. |
| **Microsoft Azure Speech** | 5M chars/mo; `fil-PH-Neural` + `fil-PH-Standard` commercially within free tier. | Usage-based beyond 5M chars/mo. | Requires Azure account + payment card → **Tier-5 approval for account creation**. |
| **Google Analytics / Plausible / Fathom** | Free/tiered web analytics. | Usage-based. | Privacy compliance (NPC/DPA) is the real gate, not cost. |
| **Together AI, Groq, Hugging Face Inference** | Varying free tiers; some require card on file. | Usage-based. | Phase 4b gap from research. |

**Recommendation:** **OpenRouter** as the working reference provider (already installed, OpenAI-compatible key, free model tier). **Google Cloud TTS / Azure TTS** as the only free-tier TTS with Filipino voices and commercial rights — but **both require Tier-5 Owner approval before account creation** (payment card on file). Do not create accounts or top up credits without explicit Owner authorization.

### 2.3 Affiliate Program Shortlist (Research Phase Only)

| Region | Program | Commission | Payout Threshold | Faceless Allowed? | Notes |
|--------|---------|-----------|-----------------|-------------------|-------|
| **Global** | Amazon Associates | 1–10% | Varies | Yes (organic TikTok) | Long cookie; application required. |
| | Awin / ShareASale | 5–30% | Varies by merchant | Yes (merchant-specific) | Established networks. |
| | TikTok Shop International | 20–50% (estimates) | Varies | Yes (rules apply) | Policy enforcement TBD. |
| **Philippines** | Lazada PH | 12–40% | ₱1,200 min | Yes (platform-allowed) | 30-day cookie; popular. |
| | TikTok Shop PH | 5–20% | T+7 payout | Yes (faceless allowed) | Emerging; policy evolving. |
| | SHOPLINE | Up to 30% | Varies | Regional verification needed | Newer program. |
| | Shopee PH | Capped at ₱40 | Very low | Yes (platform-allowed) | Low per-sale earnings. |

**Recommendation:** Shortlist as research phase only — no program applied to yet. PH legal compliance (disclosure statute contradiction, BIR registration, tax) must be resolved before any affiliate program engagement. All affiliate engagement requires Owner approval (Tier-5) and a separate business registration gate.

### 2.4 PH Legal & Compliance Quick-Check (Research Only, Not Legal Advice)

| Area | Requirement | Current BUDOLX State | Action Needed |
|------|-------------|---------------------|---------------|
| **Data Privacy (RA 10173 / NPC)** | If analytics capture IP/cookies → NPC registration + DPO may be required. "Page views only, no PII" is **not** automatically exempt. | Analytics stack not yet audited for personal info. | Audit analytics → NPC assessment → registration if thresholds met. |
| **Affiliate Disclosure** | No verified PH-specific affiliate-disclosure statute; contradiction between DTI (RA 11967 §§21-22) and secondary guides. | Disclosure policy exists in code (`fabrication prohibition`) but PH law status unclear. | Legal counsel opinion or Owner waiver; treat as platform-required + consumer-protection risk. |
| **Deceptive Advertising** | RA 7394 (Consumer Act) prohibits deceptive ads; RA 11967 §29 carries ₱5k–₱100k fines. AI-fabricated claims are the real exposure. | REQ-17 fabrication prohibition enforced in code. | Enforce fabrication prohibition rigorously; no AI-fabricated product claims in public content. |
| **BIR Registration** | Form 1901 once revenue starts; 8% flat tax on gross receipts (above ₱250k/yr); VAT/percentage tax 0.5% at ₱2.5M gross sales. | No revenue yet; no BIR registration. | Register with BIR when revenue threshold is approached; confirm 8% flat tax election with accountant. |
| **Trade Name Registration** | DTI name registration if using "BUDOLX" as trade name; Mayor's permit = local. | Business not yet registered. | Register if using BUDOLX as trade name; consult DTI/SEC per business structure. |
| **Financial Claims** | Must not be misleading; BSP regulates financial product promotions. | Code prohibits fabrication; compliance depends on content. | Ensure all financial/product claims are substantiated; no unverified earnings claims. |

---

## 3. Operational Readiness

### 3.1 Backup & Recovery (Verified M8.3)
- ✅ Snapshot + SHA-256 manifest → isolated restore (never live DB overwrite).
- ✅ Pre/post checksum verification; `PRAGMA integrity_check`; table/row counts.
- ✅ Real drill executed on `budolx.db`; evidence in `backup_evidence.log`.
- ⚠️ **Gap:** Automated scheduled backups not yet configured; retention cleanup script not implemented.
- ⚠️ **Gap:** Off-site backup storage not yet configured (current snapshots on same disk as live DB — known limitation documented in M8.5 plan).

### 3.2 Monitoring & Observability (Not Yet Configured)
- ❌ No alerting, health checks, or logging aggregation configured.
- ❌ No error-rate thresholds or uptime SLOs.
- ⚠️ **Next step:** Configure structured FastAPI logging + health endpoint + basic metrics (request count, error count, latency p95). Owner approval for any third-party monitoring service cost.

### 3.3 Disaster Recovery Procedure
- ✅ Documented in `docs/18-M8-backup-recovery.md` + `backup_evidence.log`.
- ⚠️ **Gap:** Quarterly drill not yet scheduled; ad-hoc recovery procedure not tested with real traffic.
- ⚠️ **Owner action:** Schedule first quarterly drill after production launch; sign off on recovery evidence.

### 3.4 Team & Responsibilities
| Role | Responsibility | Status |
|------|----------------|--------|
| **Owner (Sam)** | Approves hosting budget, provider selection, affiliate engagement, legal compliance waivers, spending. | ✅ Decision pending; no actions taken yet. |
| **Platform / Orchestration** | Executes snapshots, drills, monitoring config; never performs in-place restore without explicit Owner authorization. | ✅ Capability exists (BackupService). |
| **Reviewer (QA)** | Independent verification of drill evidence; compliance sign-off on disclosure and ad laws. | ⚠️ Not yet scheduled. |
| **Legal / DPA** | NPC assessment, affiliate disclosure opinion, tax guidance. | ⚠️ Not yet engaged. |

---

## 4. Go/No-Go Decision Flow

```
Start → Review checklist above → 
  │
  ├─ If ALL items green → Proceed to Infrastructure Selection
  │     (Owner approves hosting + provider + budget)
  │
  └─ If ANY item red → Fix gap → Re-review
        │
        └─ If gap is legal/compliance → Engage legal counsel → Owner waiver or program delay
        │
        └─ If gap is budget → Pause; no spend until Owner approval
```

---

## 5. Immediate Next Steps (Owner-Actionable)

| # | Action | Approx. Effort | Owner Decision |
|---|--------|----------------|----------------|
| 1 | **Select hosting provider** (Render vs Supabase vs Fly) + confirm PostgreSQL needs. | 1 day research + 1 day setup. | **Owner approves** hosting choice + estimated monthly cost after free tier. |
| 2 | **Audit analytics stack** for personal data (IP, cookies) → NPC/DPA assessment. | 2–3 days. | **Owner decides** on NPC registration / DPO / privacy policy update. |
| 3 | **Obtain legal opinion** on PH affiliate disclosure status + deceptive ad risk. | 1–2 weeks (legal counsel). | **Owner decides** on disclosure policy + affiliate program engagement. |
| 4 | **Configure monitoring** (logging, health checks, basic metrics). | 1 day. | **Owner approves** monitoring setup (in-house vs third-party). |
| 5 | **Schedule first quarterly backup-restore drill** + record in evidence log. | 1 hour. | **Owner signs off** on drill procedure. |
| 6 | **If TTS voice needed**: Decide Google Cloud TTS vs Azure TTS → create account → **Owner explicitly approves** payment card on file (Tier-5). | 2–3 days. | **Owner approves** account creation + any associated cost estimate. |

**No step above involves actual production deployment, live AI calls, or spending.** All are planning, research, or configuration in a dev/staging context only.

---

## 5. Decision: Production Readiness

| Status | Recommendation |
|--------|----------------|
| **Staging verified** ✅ | Proceed to infrastructure + compliance review. |
| **Infrastructure** ❌ | Not selected; no accounts created; no spend authorized. |
| **Legal/compliance** ❌ | PH affiliate disclosure statute unclear; NPC/DPA assessment pending; BIR registration not yet needed. |
| **Budget** ❌ | $0 spent (per zero-capital rule); no spend authorized. |
| **Monitoring/recovery** ⚠️ | Backup drills verified; monitoring not yet configured. |

**Overall Recommendation: DO NOT DEPLOY TO PRODUCTION YET.** The production readiness review has identified several gates that must be cleared before production deployment: infrastructure selection (with Owner budget approval), PH legal compliance (affiliate disclosure, data privacy), and budget authorization. These are planning gates — no production code changes, no live provider activation, no spending will occur until the Owner explicitly approves each item.

**Next Milestone: Production Readiness Review completion + Owner authorization of infrastructure + legal compliance sign-off.** After all gates are cleared, production deployment can be scheduled as a separate, explicitly approved step.

---

**END PRODUCTION READINESS REVIEW v0.1**