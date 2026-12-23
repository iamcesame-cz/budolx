# BUDOLX — Phase 4a Research: Free Model Providers & Gateways

Version: 0.1 | Date: 2026-12-21
Method: GitHub repository search (repos only — hosted services not findable via GitHub; web search not available to this session, flagged below).
Constraint applied: BUDOLX hardware = i5-8265U / 8 GB RAM / UHD 620 / 13 GB free disk → local LLM inference not viable; **cloud free-tier-first** (REQ-05/07/48).

## Research finding: model gateway research (via GitHub)

| # | Repo | What it covers | Relevance to BUDOLX |
|---|------|----------------|---------------------|
| R1 | `cuihuan/awesome-ai-gateway` (171★, 223 forks) | 280+ AI gateways compared: LiteLLM, OpenRouter, Portkey, Kong, Higress, new-api, Bifrost; 9-chapter handbook; reproducible benchmarks; refreshed daily (2026-12-17) | Best single starting point for gateway selection; covers cost/security/compliance per-gateway |
| R2 | `apimart002w/openrouter-alternatives` (158★) | OpenRouter alternatives compared: model coverage, billing units, free tiers, OpenAI compatibility, rate limits, migration effort | Directly addresses free-tier + migration concerns; OpenAI-compatible key pattern matters for provider abstraction |
| R3 | `openrouter-vs-deepinfra` (73★) | Single OpenAI-compatible key behind 307 models; image2.5 $0.0085/image, Seedance 2.0 Mini $0.01056/sec, LLM from $0.0228/M tokens; USD pay-as-you-go, $1 minimum top-up | Shows pay-as-you-go gateway pricing model; $1 minimum top-up matters under zero-capital rule (REQ-06) |
| R4 | `openrouter-alternatives` (59★) [apimartnb2h144j6] | Duplicate topic of R2; same marketplace family | Skip (duplicate) |

## Research finding: existing voice/TTS code (via GitHub)

| # | Repo | What it covers | Relevance |
|---|------|----------------|-----------|
| V1 | `abenaai/abena-ai-api` | African-language TTS + Speech Recognition over HTTP; free tier, no sign-up | Free tier no-signup TTS/STT exists but limited to African languages |
| V2 | `ducthanh2306/tts_using_gemini` | TTS using Google Gemini free tier API | Demonstrates Google free-tier TTS pattern |
| V3 | `TextGeneratorio/Text-to-Speech` (stale 2023) | Free-tiered AI TTS API | Stale (2023) — not recommended |

## What GitHub search cannot tell me (gap flag)

GitHub repos cover **open-source gateways and code samples**, not **hosted service free tiers** (Runway, ElevenLabs, HeyGen, Suno, Google Analytics, Plausible, Fathom, etc.). Those require:
- Documentation lookup per provider (Context7 available for library docs; no general web search tool in this session)
- Direct vendor pricing page review

## Analysis for BUDOLX

**Gateway choice matters under zero capital:** LiteLLM, OpenRouter, Portkey, new-api are candidates for provider abstraction (REQ-07/32). OpenRouter already in use in this environment (`nvidia/nemotron-3.5-lightning:free` free model via claude-mem) — a live reference point, but its free tier limits were not verified.

**Paid-first vs free-first:** R3 shows gateway pay-as-you-go with $1 minimum top-up — under REQ-06 that's **not authorized** yet; any spend needs explicit Owner approval.

**Open-source vs hosted:** LiteLLM (open-source gateway, self-hostable) vs OpenRouter (hosted, free model tier) — trade-off: self-host avoids vendor lock-in but costs your own compute (not viable on 8 GB RAM anyway → hosted free tier is the practical choice).

## Evidence gaps / open questions (Phase 4 continuation)

| Gap | Why it matters | How to resolve |
|-----|----------------|----------------|
| OpenRouter free-tier actual limits (models, rate, quota) | Determines whether free tier suffices for Phase 4 research | Context7 docs lookup on OpenRouter |
| LiteLLM self-host resource needs on this PC | Confirms "not viable" conclusion | Context7 docs + LiteLLM repo review |
| Alternative free models: Groq, Together, HuggingFace, Gemini free tiers | Optionality against OpenRouter single-provider risk (REQ-32/41) | Context7 per provider |
| Portkey/Kong/Higress features vs LiteLLM/OpenRouter | Gateway comparison for R1's list | Context7/docs lookup |

## Recommendation

Start Phase 4b (video/voice) and 4c (analytics) — those need different sources. For model providers: proceed with **OpenRouter as the working free-tier reference** (already installed, free model available, OpenAI-compatible key pattern fits abstraction), while researching LiteLLM + Groq + Gemini free tiers as alternates in Phase 4b/4c pass. Do NOT add any paid top-up yet (REQ-06).
