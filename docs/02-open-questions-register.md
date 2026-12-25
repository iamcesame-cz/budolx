# BUDOLX — Open Questions Register

Version: 0.1 (Phase 1 draft) | Date: 2026-12-21
Status key: **OWNER DECISION NEEDED** = blocks a later phase · **RESEARCH** = answerable by investigation · **DEFERRED** = answerable at a named later phase.

## Resolved (this session, 2026-12-21)

| # | Question | Answer |
|---|----------|--------|
| R1 | THE MODERN INDEX ↔ BUDOLX relationship? | **Fully separate.** Owner decided to stick with BUDOLX; TMI set aside. |
| R2 | Hardware specs of the development PC? | i5-8265U / 8 GB RAM / Intel UHD 620 / ~13 GB free on C: → local LLMs not viable; cloud free-tier-first. |
| R3 | O6 — approve Phase 1 deliverables? | **Approved by Owner, 2026-12-21.** Phase 1 complete; Phase 2 started. |
| R4 | Phase 5 business architecture approval? | **Approved by Owner, 2026-12-21.** Phase 5 complete; Phase 6 (AI Workforce Architecture) started. |
| R5 | O2 — Where does BUDOLX live? | **Owner decision 2026-12-22: `F:\Projects\BUDOLX\`** — a separate project directory, outside AI Developer Agent V1's tree (docs migration executed 2026-12-22; the V1 placeholder folder was removed). **Relocated 2026-12-25 to `F:\Development\BUDOLX\` as canonical** (C: space pressure; old copy deleted after subset verification). **Remote backup live:** private `github.com/iamcesame-cz/budolx` on `master`. |
| R6 | D2 — final agent count/boundaries | **Resolved in Phase 6; APPROVED by Owner 2026-12-22:** nine logical agent roles, doc 11 (with 3 safeguards). M0 nine-agent gate closed. |
| R7 | D3 — Claude Mem role in production memory | **Resolved in Phases 3/7:** dev-memory candidate ONLY; avoid for BUDOLX production memory (doc 01 F4, doc 07 recommendation). |
| R8 | D4 — technical stack | **Resolved in Phase 9 (approved 2026-12-22):** Python 3.12, FastAPI + Pydantic, LangGraph, SQLite→PostgreSQL, React + TS + Vite PWA, provider-agnostic model routing. |
| R9 | D5 — security architecture + Command Center | **Resolved in Phase 8 (approved 2026-12-22):** doc 13. |
| R10 | D6 — milestone split | **Resolved in Phase 11 (approved 2026-12-22):** M0–M8, doc 16. |

## Owner decisions needed

| # | Question | Why it matters | Needed by |
|---|----------|----------------|-----------|
| O1 | Which track (Global or PH) publishes TikTok first? | Shapes first production workflow, affiliate program selection, and first 30-day validation batch | Phase 5 (Business & Operational Architecture) |
| ~~O2~~ | ~~Where does BUDOLX live?~~ — **RESOLVED 2026-12-22 (R5): local location = `F:\Projects\BUDOLX\`** (later relocated to `F:\Development\BUDOLX\` canonical on 2026-12-25, old copy deleted). Remote backup live on `github.com/iamcesame-cz/budolx`. | — | — |
| O3 | Confirm/revise the ~28 posts/week volume target, or set a lower launch target | Prevents quality/compliance pressure (C3 is a proposal only) | Phase 5 |
| O4 | Confirm domain strategy: proceed to availability/trademark checks for budolx.com/.ph/.co, or defer entirely | Zero-capital rule: checks are free, purchases are not | Phase 5–9 |
| O5 | Confirm Owner name to replace the "Project Owner" placeholder | Decision log + approval records need a real identity | Any time; trivial |
| ~~O6~~ | ~~Approve Phase 1 deliverables~~ — **RESOLVED 2026-12-21: Owner approved Phase 1 complete.** Phase 2 (environment audit) now open. | — | — |

## Research items (answerable by investigation, no owner input)

| # | Question | Notes | Needed by | Status |
|---|----------|-------|-----------|--------|
| Q1 | What free model/API access is actually available under the zero-capital constraint? (free tiers, rate limits, caps) | Drives model routing design; handoff §7 lists candidates only | Phase 4 | Research (gaps open) |
| Q2 | Which free/cheap video production, voice generation, and analytics tools fit Windows 11 + this PC? | Rendering must be cloud-side or phone-side per I5 | Phase 4 | **RESOLVED in Phase 4b (doc 08b): Google Cloud TTS + Azure TTS are only free commercial-safe voice with Filipino; no free AI video generator allows commercial use; CapCut/Clipchamp for editing; Pixabay/300 SFX for audio** |
| Q3 | What are PH affiliate disclosure / legal requirements (and equivalent Global ones)? | Compliance before first publish | Phase 4–5 | **RESOLVED in Phase 4b (doc 08b): No verified dedicated PH affiliate-disclosure statute; DTI cites RA 11967 §§21-22 for material connection (contradicted by secondary sources); RA 7394 deceptive ads is the hard exposure; FTC 16 CFR Part 255 is the Global benchmark** |
| Q4 | Which international + Philippine affiliate programs fit the target product categories? | Commission rates, policies, payout terms | Phase 4–5 | **RESOLVED in Phase 4b (doc 08b): Global shortlist: Amazon Associates, Awin, TikTok Shop Intl; PH shortlist: Lazada PH, TikTok Shop PH, SHOPLINE; most commission rates and AI/TikTok policies UNVERIFIED** |
| Q5 | What are the actual limits of free tiers (e.g., GitHub, Supabase, model providers, hosting)? | Affects cost plan + continuity alternatives | Phase 4 | Research (gaps open) |
| Q6 | Is Claude Mem safe enough for continued use (Phase 3 audit) while BUDOLX planning proceeds? | Decides keep/avoid for dev memory | Phase 2–3 | Complete (dev-only, avoid for production per doc 07) |

## Deferred to named phases (don't decide now)

| # | Question | Phase |
|---|----------|-------|
| D1 | Final content style (hybrid cinematic/engaging) | Creative strategy (within Phase 5/6) |
| D2 | Final agent count and boundaries (15 areas → N agents) | Phase 6 |
| D3 | Claude Mem role in production memory | Phase 7 |
| D4 | Technical stack selection | Phase 9 (only after Phases 5–8 approval) |
| D5 | Full security architecture, command center UI | Phase 8 |
| D6 | Milestone split | Phase 11 |
