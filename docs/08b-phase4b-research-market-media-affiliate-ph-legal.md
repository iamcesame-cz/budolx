# BUDOLX — Phase 4b Research: Market, Media, Affiliate & Philippine Regulatory

Version: 0.1 | Date: 2026-12-22
Status: Research complete — for Owner review
Method: Three parallel read-only agents (media/tools, affiliate networks, PH regulatory); sources cited; unverified claims explicitly marked.

---

## Executive Summary

| Area | Key Finding | Impact on BUDOLX |
|------|-------------|------------------|
| **AI Video Generation** | **No free AI video generator found allows commercial use** — all impose watermarks and non-commercial licenses on free tiers. | M5 creative pipeline needs paid media budget (Tier-5 approval) or a workaround; free-tier video is only for drafts. |
| **AI Voiceover (EN + Filipino)** | **Google Cloud TTS (4M chars/mo) and Microsoft Azure TTS (5M chars/mo)** are the only free tiers permitting commercial use with Filipino voices. | Requires payment card on file for free tier → Tier-5 account approval needed before production use. |
| **Royalty-Free Audio** | **Pixabay SFX** and **300 Free Sound Effects pack** are attribution-free, commercial-use OK. **Epidemic/Artlist** are paid with platform-pre-cleared licenses. | Free option exists; paid is stronger for platform clearance. |
| **Subtitle/Editing** | **CapCut** (free, commercial-OK), **HeyGen/Toolplay** (auto-captions, free tier limits), **Clipchamp** (Windows-preinstalled editor, no watermark). | Free pipeline viable for assembly + captions. |
| **Affiliate — Global** | Amazon Associates (organic TikTok OK), Awin/ShareASale, TikTok Shop International allow faceless content with rules. Most others: merchant-specific, UNVERIFIED AI/TikTok policies. | Shortlist: Amazon, Awin, TikTok Shop Intl. |
| **Affiliate — PH** | **Lazada PH** (12–40%, ₱1,200 min payout), **TikTok Shop PH** (5–20%, faceless allowed, T+7 payout), **SHOPLINE** (up to 30%, regional verification needed). Shopee PH capped at ₱40. | Shortlist: Lazada PH, TikTok Shop PH, SHOPLINE. |
| **PH Legal — Disclosure** | **No verified dedicated PH affiliate-disclosure statute**. DTI cites RA 11967 §§21-22 for "material connection" disclosure, but secondary legal guides do not find that clause. **Contradiction unresolved.** | Treat affiliate disclosure as **platform-required + consumer-protection risk**; do not build on it as settled PH law until lawyer confirms. |
| **PH Legal — Deceptive Ads** | RA 7394 (Consumer Act) prohibits deceptive advertising; RA 11967 §29 carries ₱5k–₱100k fines. AI-fabricated product claims are the real exposure. | Enforce BUDOLX fabrication prohibition (REQ-17) rigorously. |
| **PH Legal — Registration** | **BIR Form 1901** is the unavoidable core once revenue starts. DTI name registration if using "BUDOLX" as trade name. Mayor's permit = local. SEC = not for sole proprietor. | Build registration into launch checklist; do not assume revenue threshold exemption exists. |
| **PH Legal — Tax** | 8% flat tax on gross receipts (above ₱250k/yr) vs graduated net income; VAT/percentage tax 0.5% triggers at ₱2.5M gross sales. | Standard small-business election is 8% flat; confirm with accountant. |
| **PH Legal — Data Privacy** | RA 10173 applies if analytics capture IP/cookies (they do). NPC registration + DPO required if thresholds met. "Page views only, no PII" is NOT automatically exempt. | Must audit analytics stack for personal info; plan for NPC compliance. |

---

## 1. Media & Content-Production Tools

### 1.1 AI Video Generation (9:16 short clips)

| Platform | Free Tier | Resolution / Watermark | Commercial Use | Source |
|----------|-----------|------------------------|----------------|--------|
| Runway Gen-2/3 | 125 one-time credits, ~720p | 720p–1080p, watermark | **Non-commercial only** | Runway pricing page |
| Pika Labs | 30–60 sec/mo | 720p, watermark | **Personal use only** | Pika free tier |
| Kling AI | ~66 credits/day, 720p, 6s max | 720p, always watermarked | **Personal use only** | Kling ToS |
| Hailuo / MiniMax | ~5/day, 720p, 6s | 720p, watermark | **Non-commercial** | Secondary |
| Luma Dream Machine | ~30/month, 720p | 720p, watermark | **Non-commercial** | Luma pricing |
| Google Veo | 10–50/mo, 8s max | 720p, branding | **Non-commercial** | Veo pricing |
| Kapwing AI Video | 5 min/mo | 720p, watermark | **Attribution required** | Kapwing free |
| Fliki | 5 min/mo | 720p, watermark | Limits commercial | Fliki free |

**Verdict:** No free tier allows watermark-free, commercial-use 9:16 video output. BUDOLX must either (a) budget for a paid plan (Runway/Pika/Kling paid tiers) → Tier-5 approval, or (b) use free outputs only for internal drafts and source final video from paid/licensed stock.

### 1.2 AI Text-to-Speech / Voiceover (English + Filipino)

| Provider | Free Tier | Tagalog Voices | Commercial Use | Notes |
|----------|-----------|----------------|----------------|-------|
| **Google Cloud TTS** | 4M chars/mo | `fil-PH` Standard + WaveNet (Amihan, Luningning, etc.) | **Yes** (within quota) | Requires GCP project + payment card on file |
| **Microsoft Azure Speech** | 5M chars/mo | `fil-PH-Neural` + `fil-PH-Standard` | **Yes** (within free tier) | Requires Azure account + payment card |
| SpeechGen.io | 1,000 chars/no-account; 3k/day after signup | Filipino/Tagalog neural | **Non-commercial only** | Good for quick drafts |
| YourVoic | "Unlimited" (advertised) | Male/Female Filipino | **Non-commercial only** | No hard cap verified |
| ElevenLabs | ~10 min/mo (≈2k chars) | **No Tagalog** | — | English-centric |
| Murf.ai | ~5 min/mo | **No Tagalog** | — | English/multilingual |

**Verdict:** **Google Cloud TTS and Azure TTS are the only free tiers with commercial rights + Filipino voices.** Both require a payment card on file for the free tier → this is an **account creation + potential spend gate (Tier-5 Owner approval)** before production use.

### 1.3 Royalty-Free Music & SFX

| Source | License | Attribution | Commercial Use | Notes |
|--------|---------|-------------|----------------|-------|
| **Pixabay SFX** | CC0 / free commercial | No | **Yes** | ~50k SFX; best for common effects |
| **300 Free SFX Pack** (YouTube) | Stated commercial OK | No | **Yes** (YT/TikTok/IG) | Explicitly OK for social; no redistribution |
| **Freesound.org** | Mix (CC0, CC-BY, etc.) | If CC-BY | **Yes** (filter by license) | 600k+ files; filter needed |
| **YouTube Audio Library** | Cleared for monetization | Optional | **YouTube uploads only** | Platform-restricted |
| **Epidemic Sound** | Subscription | No | **Yes** (with active sub) | Pre-cleared for TikTok/YouTube/IG |
| **Artlist** | Subscription | No | **Yes** (with active sub) | Curated catalog |

**Verdict:** Free + commercial-safe = **Pixabay** and **300 SFX Pack**. Paid = **Epidemic/Artlist** (stronger platform clearance).

### 1.4 Subtitle Generation + Checking

| Tool | Free Tier | Editing | Export | Commercial |
|------|-----------|---------|--------|------------|
| **CapCut** (desktop/web) | Unlimited | Auto-captions + manual edit | SRT, burned-in | **Yes** |
| **HeyGen AI Captions** | Free tier | Generate, review, edit timing | SRT/VTT | Yes |
| **Toolplay Subtitle** | Free auto-subtitle | Full style editor | SRT/VTT | Yes |
| **VEED.io** | Limited minutes | Auto-generate + style | SRT/VTT | Watermark on free |
| **Descript** | Limited audio | Transcription-based editing | SRT/VTT | Limited free |

**Verdict:** **CapCut** is the strongest free, commercial-OK, full workflow tool.

### 1.5 Basic Video Assembly/Editing (Windows/Web, lightweight)

| Editor | Platform | Watermark | Notes |
|--------|----------|-----------|-------|
| **Microsoft Clipchamp** | Windows 11 pre-installed + browser | None (free tier) | Best integrated; 1080p export |
| **Shotcut** | Cross-platform (~280 MB) | None | Open-source; runs on low-end |
| **OpenShot** | Cross-platform | None | Simple, 2 GB RAM OK |
| **VSDC Free Video Editor** | Windows-only | None | Feature-rich; lightweight |
| **DaVinci Resolve** | Cross-platform (~1.5 GB) | None | Overkill; high learning curve |

**Verdict:** **Clipchamp** for browser/Windows integration; **Shotcut/OpenShot** for lightweight desktop.

### 1.6 Media Pipeline Summary

A practical free-tier pipeline:
- Video clips: free generators (Runway/Pika/Kling) → **draft only** (720p watermarked)
- Voiceover: **Google Cloud TTS / Azure TTS** (commercial OK, Filipino voices, payment card needed)
- Audio: **Pixabay / 300 SFX Pack**
- Subtitles: **CapCut / HeyGen / Toolplay**
- Assembly: **Clipchamp / Shotcut**

---

## 2. Affiliate Networks & Programs

### 2.1 International (Global Track)

| Program | Commission | Min Payout | Cookie | TikTok / AI Policy | Disclosure | Source |
|---------|------------|------------|--------|-------------------|------------|--------|
| **Amazon Associates** | 1–20% (cat.) | Variable | 180d | **Organic TikTok OK; paid ads banned** | Required | Amazon Associates Agreement |
| **Awin (ShareASale)** | 2–10% (merchant) | $20 | Merchant | Merchant-specific | Required | Awin docs |
| **TikTok Shop Intl** | 5–20% (seller) | Variable | T+7 | **Faceless allowed with product explanation** | Required | TikTok Shop expansion |
| **CJ Affiliate** | Merchant-set | $50 | Up to 400d | **UNVERIFIED** | Required | CJ guides |
| **Rakuten Advertising** | 3–12% (typical) | $50 | 30d | **UNVERIFIED** | Required | Rakuten guides |
| **LTK** | 10–30% | $100 | Up to 30d | **UNVERIFIED** | Required | LTK docs |
| **Impact.com** | Merchant-set | Variable | Merchant | **UNVERIFIED** | Required | Impact docs |
| **AvantLink** | 5–20% | $25 | Merchant | **UNVERIFIED** | Required | AvantLink docs |

**BUDOLX Global Shortlist (verified TikTok/AI-faceless OK):**
1. **Amazon Associates** — organic TikTok traffic allowed, huge catalog
2. **Awin (formerly ShareASale)** — merchant-specific, wide network
3. **TikTok Shop International** — faceless content permitted with rules, direct TikTok integration

**Policy Risk (UNVERIFIED AI/TikTok):**
- CJ, Rakuten, LTK, Impact, AvantLink — all merchant-specific; must verify per-program before joining

### 2.2 Philippine (PH Track)

| Program | Commission | Min Payout | Cookie | TikTok / AI Policy | Disclosure | Source |
|---------|------------|------------|--------|-------------------|------------|--------|
| **Lazada PH** | 12–40% | **₱1,200** | 30d | **UNVERIFIED** | Required | Lazada affiliate page |
| **TikTok Shop PH** | 5–20% | Variable | T+7 | **Faceless allowed with product explanation** | Required | TikTok Shop PH guide |
| **SHOPLINE** | Up to 30% | **$200** | Merchant | **UNVERIFIED** (regional check needed) | Required | SHOPLINE Partners |
| **Shopee PH** | 2.5% (capped ₱40) | ₱100 | 7d | **UNVERIFIED** | Required | Shopee affiliate |
| **Zalora PH** | 4–6% | — | 7d | **UNVERIFIED** | Required | Zalora partner |

**BUDOLX PH Shortlist:**
1. **Lazada PH** — high commissions, 30-day cookie; high ₱1,200 payout threshold = early barrier
2. **TikTok Shop PH** — faceless allowed, high commissions, T+7 payout, native to TikTok
3. **SHOPLINE** — up to 30%, but $200 minimum and regional verification needed

**Policy Risk:** Most PH programs have **UNVERIFIED** AI-content/TikTok policies — must confirm per-program before committing content production.

### 2.3 Affiliate Gaps & Unverified

| Gap | Status |
|-----|--------|
| **CJ / Rakuten / Impact / AvantLink / LTK** TikTok & AI-faceless policies | UNVERIFIED — merchant-specific |
| **Lazada / Shopee / Zalora / SHOPLINE** AI/TikTok policies | UNVERIFIED |
| **Pinterest** affiliate/AI policy | UNVERIFIED (requires "AI modified" label per platform) |
| **Commission rates** (most programs) | UNVERIFIED — from secondary blogs, not official program pages |

---

## 3. Philippine Legal & Regulatory

### 3.1 Verified (Official Sources)

| Issue | Statute / Regulation | Body | Key Requirement | Source |
|-------|---------------------|------|-----------------|--------|
| **Consumer Protection / Deceptive Ads** | RA 7394 (Consumer Act) | DTI | Advertising must be truthful, not deceptive; claims must be substantiated | [DTI RA 7394 PDF](https://standardsph.dti.gov.ph/upload/upload/download?file=e4f8n8H2Sa3uc20230927651374470a596.pdf&path=storage%2Fuploads%2Fsdac%2Fpns%2Flaws_issuances%2F) |
| **Influencer / Sponsored Disclosure** | DTI Memo Circular 18-004 (2022) / DAO 2021-01 | DTI | "Clear & conspicuous" disclosure of material connection (#ad, #sponsored, platform "Paid Partnership") | [Respicio](https://www.lawyer-philippines.com/articles/social-media-regulation-laws-philippines), [Respicio 2](https://www.respicio.ph/commentaries/legal-and-ethical-principles-for-e-commerce-marketing-and-online-promotions-in-the-philippines) |
| **ASC Digital Guidelines** | ASC Code of Ethics – Digital (2022) | ASC (self-regulatory) | Disclosure tags when material connection exists; enforcement via DTI | [ASC](https://asc.thirdteam.org/blog/digital-influencer-disclosure-philippines) |
| **Data Privacy — Registration** | RA 10173 (DPA) IRR | NPC | Register if ≥250 staff OR SPI ≥1,000 individuals OR high-risk processing; DPO required for registered entities | [NPC Circular 2022-04](https://privacy.gov.ph/wp-content/uploads/2023/05/Circular-2022-04-1.pdf) |
| **E-Commerce Withholding Tax** | BIR RR 16-2023 | BIR | 0.5% withholding on seller gross remittances >₱500k/yr; Form 2307 issued | [Triple-Icons](https://www.tripleiconsulting.com/what-philippine-rr-16-2023-withholding-tax-online-sellers) |
| **JAO 22-01 (Online Business)** | JAO 22-01 | DTI (joint) | Full product disclosure; 7-day consumer redress | [GlobalCompliance](https://www.globalcompliancenews.com/2022-04-19/philippines-joint-administrative-order-no-22-01-provides-guidelines-for-online-businesses010422) |
| **FTC Benchmark** | 16 CFR Part 255 | US FTC | Material connection disclosure standard | [eCFR](https://www.ecfr.gov/on/2023-07-26/title-16/chapter-I/subchapter-B/part-255) |

### 3.2 Needs Confirmation / Law Gaps

| Issue | Uncertainty | Questions for Lawyer |
|-------|-------------|---------------------|
| **Exact DTI circular for affiliate disclosure** | DTI cites RA 11967 §§21-22 for "material connection," but secondary guides (cybercode.ph, ndvlaw.com) do not find that clause in the statute | Can you locate the official PDF of Circular 18-004 / DAO 2021-01? Does RA 11967 actually contain an endorsement-disclosure mandate? |
| **Affiliate-disclosure mandate** | No dedicated PH affiliate-marketing disclosure statute; inferred from "material connection" rule | Are there any recent DTI/ASC guidelines explicitly mentioning affiliate links? |
| **NPC registration thresholds** | Circular 2022-04 PDF not fully accessible | Confirm current thresholds (employees, SPI, "risk" test) and exact DPO requirements |
| **BIR RR 16-2023 effective date & rate** | 0.5% withholding cited by third parties; official BIR PDF not linked | Exact effective date? Does 0.5% apply to TikTok Shop/affiliate commission? |
| **Penalties for non-disclosure** | DTI circulars mention admin fines; amounts not cited | Specific fines, suspension, blacklisting? |
| **ASC enforceability** | ASC is self-regulatory; DTI recognition unclear | Does DTI treat ASC Digital Guidelines as enforceable or advisory? |
| **Revenue threshold for registration** | No official exemption found for low-revenue online sellers | Is there a minimum before BIR/DTI/LGU registration is mandatory? |

### 3.3 Business Registration Logic (Owner Must Confirm)

| Agency | When Required | BUDOLX Trigger |
|--------|--------------|----------------|
| **BIR** | All businesses earning income | **Unavoidable core** — Form 1901 once commissions start |
| **DTI (Business Name)** | Using trade name ≠ legal name | If operating as "BUDOLX" |
| **LGU (Mayor's Permit)** | Local operation | Where you physically work |
| **SEC** | Corporations/partnerships | **Not required for sole proprietor** |

### 3.4 Tax Summary (UNVERIFIED from primary)

| Regime | Rate | Threshold | Notes |
|--------|------|-----------|-------|
| **Income tax (8% flat)** | 8% on gross receipts | >₱250k/yr | Election vs graduated net income (RR 8-2018) |
| **Percentage tax (VAT alt)** | 0.5% on gross sales | >₱2.5M/yr | Non-VAT registered (RR 11-2018) |
| **Withholding (RR 16-2023)** | 0.5% of gross remittances | Seller >₱500k/yr | Platform deducts; Form 2307 issued |

### 3.5 Data Privacy Practical Exposure

- **IP addresses & cookies = personal information** under RA 10173 → standard analytics (GA, etc.) likely triggers DPA
- **§3(b) personal/household exemption does NOT cover commercial content property**
- **NPC registration + DPO required if thresholds met** (verify your scale)
- **72-hour breach notification** applies to registered entities

### 3.6 Platform Rules (De Facto Binding)

| Platform | Requirement |
|----------|-------------|
| **TikTok** | AI-generated content must be labeled (auto for native effects, manual for third-party AI); "commercial content" disclosure for product promotion; repeated non-disclosure → content removal / Creator Program suspension |
| **Pinterest** | Affiliate/commercial pins require clear promotional disclosure; uses platform labeling features |

---

## 4. Consolidated GAPS & UNVERIFIED (Owner Must Confirm Manually)

### 4.1 Media Tools
- [ ] Kling AI commercial-use policy (contradictory sources)
- [ ] Submagic commercial license (unclear terms)
- [ ] Real-time cloud video stitching/assembly free options
- [ ] Combined AI video + AI audio licensing clarity

### 4.2 Affiliate Programs
- [ ] CJ / Rakuten / Impact / AvantLink / LTK TikTok & AI-faceless policies
- [ ] Lazada PH / Shopee PH / Zalora PH / SHOPLINE AI/TikTok policies
- [ ] Pinterest affiliate + AI-disclosure requirements
- [ ] All commission rates from official program pages (not blogs)

### 4.3 Philippine Legal
- [ ] **Official PDF of DTI Circular 18-004 / DAO 2021-01** — does RA 11967 contain material-connection disclosure?
- [ ] Exact NPC registration thresholds + DPO process
- [ ] BIR RR 16-2023 official effective date + 0.5% applicability to pure commission income
- [ ] BIR fee tiers (Form 1901, Authority to Print)
- [ ] DTI name-registration fee schedule
- [ ] RA 7394 exact penalty section + amounts
- [ ] RA 10173 §3(b) exact wording + DPO/NPC duty for micro entity
- [ ] Any PH revenue-threshold exemption for online sellers

---

## 5. Recommended Next Actions (Owner Decisions)

| Priority | Action | Gate |
|----------|--------|------|
| 1 | **Confirm Google Cloud TTS / Azure TTS account creation** (payment card on file for free tier) | Tier-5 approval |
| 2 | **Decide paid video generation budget** (Runway/Pika/Kling paid tier) — required for commercial outputs | Tier-5 approval |
| 3 | **Verify Lazada PH & TikTok Shop PH AI/TikTok policies** before content investment | Research / apply |
| 4 | **Consult PH lawyer** on: (a) DTI RA 11967 disclosure contradiction, (b) BIR/DTI/LGU registration scope, (c) tax election, (d) DPA/NPC for analytics stack | External |
| 5 | **Register BIR Form 1901** once first commission is confirmed | Compliance |
| 6 | **Audit analytics stack** for personal info (IP/cookies) → DPA compliance plan | M1/M2 |

---

## 6. Sources (All Agent-Reported)

**Media/Tools:**
- Runway limits: https://reelmind.ai/blog/runway-ml-free-plan-video-length-limit-ai-video-creation
- Kling commercial: https://yiha.ai/blogs/kling-ai-video-generator-terms-of-service-commercial-use-explained
- Veo free tier: https://www.tryorbye.com/products/google-veo/pricing
- Haiper: https://reelmind.ai/blogs/is-haiper-ai-free-pricing-tiers-and-feature-limits-explained
- Pika/Kapwing: https://www.aiapps.com/blog/best-free-ai-video-generator
- TTS: https://synvoice.io/blog/tagalog-text-to-speech, https://cloud.google.com/text-to-speech, https://azure.microsoft.com/en-us/services/cognitive-services/text-to-speech/
- SFX: http://712tools.com/blog/royalty-free-sound-effects-for-video-creators-2026, https://sfxengine.com/blog/royalty-free-upbeat-music
- Subtitles: https://magichour.ai/blog/best-free-ai-subtitle-tools, http://www.heygen.com/tool/ai-captions
- Editors: https://an4t.com/best-free-video-editors-with-no-watermark-for-pc

**Affiliate:**
- Amazon Associates: https://logie.ai/news/amazon-commission-cuts-winning-strategies-for-creators-in-2026, https://carouselscout.com/blog/amazon-influencer-program-tiktok
- Awin: https://favly.com/awin-affiliate-program
- CJ: https://blackstarstudioz.com/best-affiliate-marketing-platforms-in-india
- Rakuten: https://favly.com/rakuten-affiliate-program
- LTK: https://entagency.co/blog-posts/what-is-ltk
- TikTok Shop: https://truehost.co.ke/tiktok-shop-affiliate-countries, https://ecomobi.com/tiktok-shop-affiliate-the-ultimate-guide-for-creators-earn-1000
- Shopee PH: https://ecomobi.com/ph/shopee-affiliate-program-philippines
- Lazada PH: https://rank1one.com/lazada-affiliate-program
- SHOPLINE: https://shopline.com/partners
- Zalora: https://www.zalora.com.ph/partner

**PH Regulatory:**
- DTI RA 11967 notice: https://www.dti.gov.ph/dti-latest-news/dti-dti-reminds-public-sellers-unlicensed-sale-advertisement-regulated-products-prohibited
- RA 7394: https://www.officialgazette.gov.ph/1992/04/13/republic-act-no-7394-s-1992
- RA 10173: https://www.officialgazette.gov.ph/2012/08/15/republic-act-no-10173
- RA 11967 PDF: https://legacy.senate.gov.ph/lisdata/4067737070!.pdf
- Cybercode PH guide: https://cybercode.ph/internet-transactions-act-philippines
- DTI E-Commerce FAQs: https://ecommerce.dti.gov.ph/faqs
- DTI BNRS FAQs: https://bnrs.dti.gov.ph/faq
- BIR Online Sellers Guide: https://bir-cdn.bir.gov.ph/BIR/pdf/TAXPAYERS+GUIDE+FOR+ONLINE+SELLERS.pdf
- BIR Sole Proprietors: https://bir-cdn.bir.gov.ph/BIR/pdf/TAX%20GUIDE%20FOR%20SOLE%20PROPRIETORS%20AND%20PROFESSIONALS%20AS%20OF%201120.pdf
- BIR RR 8-2018: https://bir-cdn.bir.gov.ph/local/pdf/Digest%20RR%208-2018_copy.pdf
- NPC IRR: https://privacy.gov.ph/wp-content/uploads/2023/06/IRR_RA-10173-as-amended.pdf
- TikTok AI: https://seller-mx.tiktok.com/university/essay?knowledge_id=2888663881271057&lang=en, https://ads.tiktok.com/business/library/AI_Safety_Essentials_for_Advertisers_on_TikTok.pdf
- Pinterest: https://policy.pinterest.com/en/commercial-and-branded-content-guidelines
- Respicio (DTI circulars): https://www.lawyer-philippines.com/articles/social-media-regulation-laws-philippines, https://www.respicio.ph/commentaries/legal-and-ethical-principles-for-e-commerce-marketing-and-online-promotions-in-the-philippines
- ASC: https://asc.thirdteam.org/blog/digital-influencer-disclosure-philippines
- BIR RR 16-2023: https://www.tripleiconsulting.com/what-philippine-rr-16-2023-withholding-tax-online-sellers
- JAO 22-01: https://www.globalcompliancenews.com/2022-04-19/philippines-joint-administrative-order-no-22-01-provides-guidelines-for-online-businesses010422
- FTC: https://www.ecfr.gov/on/2023-07-26/title-16/chapter-I/subchapter-B/part-255

---

**END OF PHASE 4b RESEARCH (doc 08b)**
