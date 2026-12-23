# BUDOLX — Initial Risk Register

Version: 0.1 (Phase 1 draft) | Date: 2026-12-21
Living document — update as phases resolve risks. Likelihood (L) / Impact (I): 1–3. Owner = mitigation owner unless noted.

| # | Risk | L | I | Category | Mitigation / Watch item | Status |
|---|------|---|---|----------|-------------------------|--------|
| R01 | Trust breach: fabricated or unverifiable claim gets published | 2 | 3 | Compliance | REQ-17/19 fabrication prohibition; all claims traceable to sourced records; compliance agent review before publish; Owner approval for first publishes | Open |
| R02 | Platform account restriction/ban (TikTok affiliate + AI-content policies) | 2 | 3 | Distribution | Gradual TikTok-first rollout (REQ-20/22); platform policy research in Phase 4; multiple approved alternative channels (REQ-40/41) | Open |
| R03 | Single-provider dependency (one AI provider or tool stops the business) | 2 | 3 | Continuity | Provider abstraction from day one (REQ-07, REQ-32); approved alternative providers per function (REQ-40) | Open |
| R04 | Zero-capital constraint: free tiers change/cap before business proves revenue | 3 | 2 | Financial | Document free-tier limits as they change (Q5); cost plan flags when paid upgrade has business justification (REQ-06/07); don't build on tier assumptions without re-checking | Open |
| R05 | This PC (8 GB RAM, UHD 620, 13 GB disk) can't run local models or render video | 3 | 2 | Environment | Verified fact (REQ-48); architecture assumes cloud free-tier + phone/cloud rendering; recheck hardware before any local-AI plan | Confirmed-constrained |
| R06 | Memory poisoning / AI guess promoted to "approved fact" | 2 | 3 | Data integrity | REQ-34/37/38: verified ingestion, attribution, expiration, audit, no silent promotion | Open |
| R07 | Prompt injection via external product pages/retrieved content | 2 | 3 | Security | REQ-46: all external content untrusted data; untrusted-source handling designed in Phase 8 | Open |
| R08 | Claude Mem (dev tool) leaks BUDOLX planning data or behaves as unaudited (remote spool, telemetry, auto-update) | 2 | 2 | Security | Phase 3 audit (Q6); until audited, keep BUDOLX sensitive data out of dev session context; keep/avoid decision pending | Open |
| R09 | PH affiliate disclosure/legal non-compliance | 2 | 2 | Legal | Research PH (and Global) disclosure requirements before first publish (Q3) | Open |
| R10 | Two-track brand dilution or accidental language mixing | 1 | 2 | Brand | REQ-12 per-post rule; track-scoped content + analytics (REQ-13/14) | Open |
| R11 | Volume target (28/week) pressures quality before workflow is stable | 2 | 2 | Operations | Treat as proposal (REQ-23); set actual launch volume after first stable cycle; Owner decision O3 | Open |
| R12 | BUDOLX docs mixed into V1's `F:\claude project` folder/repo | 2 | 2 | Governance | REQ-49: BUDOLX gets its own repo (O2); current `BUDOLX\docs\` is a placeholder that must not be committed into V1's future git repo | Open |
| R13 | 30-day validation misread as auto-retire, killing promising products | 1 | 2 | Business | REQ-25/26: evidence-based classification only, reason recorded | Mitigated by design |
| R14 | Decision drift: later phases re-litigate approved decisions | 2 | 2 | Governance | Decision register 01 is the single source of truth; changes go through Change & Decision Log (REQ-51) | Mitigated by design |
| R15 | Free video/voice tool output violates licensing (music, imagery, TTS terms) | 2 | 2 | Legal | Only licensed/authorized/generated visuals (REQ-18); tool terms checked during Phase 4 | Open |
