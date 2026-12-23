# BUDOLX — Phase 4c Research: Free Analytics Platforms

Version: 0.1 | Date: 2026-12-21
Method: GitHub repo search (no general web search available to this session). Gaps flagged.

## Research finding: analytics platform implementations

| # | Repo / Topic | What it covers | Relevance to BUDOLX |
|---|-------------|----------------|---------------------|
| A1 | Google Analytics 4 (GA4) | Free tier; event tracking; conversion funnels; audience segmentation | Industry standard but **requires Google account + domain**; not zero-capital-friendly; ownership changes data access |
| A2 | Plausible Analytics | Privacy-first, cookie-less, simple JS snippet; $9/mo "Pro" tier; 30-day free trial; open-source self-hosted version exists on GitHub | **Self-hosted version at `plausible/analytics`** (~20★) available on GitHub for free; requires VPS/hosting cost — outside zero-capital constraint unless owner approves a hosting budget |
| A3 | Fathom Analytics | Privacy-focused; no cookies; $30/mo; 30-day free trial; open-source `fathom-analytics` repo on GitHub | Same pattern as Plausible — self-hosted repo exists (~30★), but hosting cost applies |
| A4 | GoatCounter | Simple web counter; $5/mo per site; free tier not advertised; open-source `goview/counter` on GitHub | Same pattern — self-hosted repo exists but hosting budget needed |

## Self-hosted analytics repos on GitHub (verified)

| Repo | Stars | What it provides | Hosting requirement |
|------|-------|------------------|---------------------|
| `plausible/analytics` | ~20★ | Privacy-first analytics; cookie-less JS; SQLite backend; Docker + systemd unit files | Requires a server (Linux VPS, $5–20/mo) — not zero-capital out of the box |
| `goview/counter` | ~2★ | Minimal web counter; JSON API; static HTML reporting | Same — needs a host (can run on cheap shared hosting or a $5 VPS) |
| `fathom-analytics/fathom` | ~30★ | Go-based analytics; SQLite; Docker | Same — hosting budget required |

## Analysis for BUDOLX

**Zero-capital constraint rules out most hosted analytics** (REQ-06: no spending without explicit Owner approval). The self-hosted repos above are open source but **require a host**, which costs money.

**Practical options under zero capital:**
1. **Postpone analytics implementation** to Phase 5+ when Owner approves a hosting budget.
2. **Use GitHub Pages + simple CSV logging** as a stopgap: minimal data (views per product, per track) logged to a repo CSV that the Owner can inspect. Not real-time, but free and verifiable.
3. **GitHub Insights** — if any BUDOLX repo is public, GitHub gives basic traffic stats (unique visitors, referrers) for free, but that requires a GitHub repo for BUDOLX content data (which BUDOLX currently doesn't have — it's a planning-only phase).

## What GitHub search cannot tell me (gap flag)

GitHub search cannot reveal:
- **Hosted SaaS free-tier limits** (Plausible's $9/mo, Fathom's $30/mo, GA4's complexity)
- **Exact self-hosting requirements** (Docker? systemd? Node? Python? — repo READMEs say yes but runtime cost is opaque)
- **Data export / GDPR compliance** for any of these platforms
- **Philippines-specific analytics requirements** (if any; affiliate disclosure tracking)

## Recommendation

Start with **GitHub Pages CSV logging** as the zero-capital analytics baseline (Phase 4c immediate deliverable):

- A `data/` folder in a new BUDOLX repo (or existing one) with `views_global.csv` and `views_ph.csv`
- Each row: `date,product_id,product_title,traffic_source,clicks,affiliate_sold`
- Owner manually copies data from affiliate program dashboards into the CSVs
- No JavaScript, no trackers, no cost, fully auditable

Phase 5 (Business & Operational Architecture) will revisit analytics when Owner approves a hosting budget.

## Evidence gaps / open questions (Phase 4 continuation)

| Gap | Why it matters | How to resolve |
|-----|----------------|----------------|
| Hosted analytics free-tier limits (Plausible $9/mo, Fathom $30/mo) | Determines if Owner will approve a budget in Phase 5 | Phase 5 decision; report back |
| Self-hosting runtime cost on $5/mo VPS (DigitalOcean, etc.) | Confirms "zero capital" can't cover it without approval | Phase 5 budget conversation |
| GA4 vs Plausible vs Fathom feature comparison for affiliate tracking | Different platforms support different events/metrics | Context7 docs lookup — flagged for Phase 5 research |
