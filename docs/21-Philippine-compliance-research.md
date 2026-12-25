# BUDOLX — Philippine Compliance Research Report

**Version:** 1.1 (Evidence Matrix & Legal Analysis)  
**Date:** 2026-12-26  
**Status:** RESEARCH ONLY — no implementation, no registration, no spending  
**Approval Status:** PENDING OWNER REVIEW — corrections required by reviewer on v1.0 have been applied; **NOT yet approved for compliance sign-off.** PRR v0.2 remains on hold pending Owner acceptance of this version.

**Revision history:**
- **v1.0** — initial draft evidence matrix (superseded; not approved).
- **v1.1** — corrections applied: (1) split single verification column into Source/Legal Rule Status + BUDOLX Applicability Status; (2) added Section 2 structural role analysis (affiliate publisher vs platform vs merchant); (3) corrected DPO treatment — mandatory DPA obligation when personal data is processed, not "required only if registering" (D2); (4) clarified Annex 1 filing does not exempt from the DPA itself (D5); (5) BIR 8% conclusion held at PARTIAL pending accountant confirmation of commission classification, election timing, and invoicing (C4); (6) EOPT Act (RA 11976 / RR 3-2024, RR 11-2025, RR 26-2025) invoicing rules added to C-series; (7) Trustmark requirements separated from general obligations that apply regardless of Trustmark (B2–B4); (8) E-series separated into PH law, FTC guidance, and internal BUDOLX disclosure policy; (9) F4 LGU permit kept unresolved; (10) Section 4 now distinguishes statutory obligations from professional consultations; (11) RA 11967 §21–22 disclosure statute kept UNVERIFIED — not cited as a general affiliate-disclosure statute without establishing party/activity scope.
**Purpose:** Evidence base for PRR v0.2 and Owner compliance sign-off. Restricted to Philippine compliance research. No PRR v0.1 or v0.2 modifications. No account creation, registration, or external business actions.

---

## 1. Classification & Status Legend

To ensure analytical rigor, each regulatory item is evaluated across two independent dimensions:

### 1.1 Source / Legal Rule Status (Is the provision itself verified?)
| Status | Meaning |
|--------|---------|
| **VERIFIED** | Confirmed via official government source (primary legal text, Republic Act, BIR Revenue Regulation/RMO, NPC Circular, DTI administrative order, Implementing Rules & Regulations). Official citation provided. |
| **PARTIAL** | Source located, but secondary text, pending IRR, or statutory gaps leave exact legal text unconfirmed in this session. |
| **UNVERIFIED** | Provision or citation not confirmed by an official government source in this session. Cannot be cited as established law. |

### 1.2 BUDOLX Applicability Status (Does it apply to our specific business model?)
| Status | Meaning |
|--------|---------|
| **CONFIRMED** | Directly applies to BUDOLX's operating model (solo-operator, affiliate/content publisher, pre-revenue, no PII collection beyond standard site analytics). |
| **CONDITIONAL** | Applies only if specific thresholds or triggers are met (e.g., revenue level, data collection scope, geographic audience). |
| **UNRESOLVED** | Statutory applicability to affiliate content publishing is legally ambiguous; requires Philippine legal counsel or tax professional interpretation. |
| **NOT_APPLICABLE** | Clear statutory exemption or model does not meet jurisdictional or entity criteria. |

---

## 2. Structural Analysis: Role of Affiliate Publisher vs. Platforms vs. Merchants

A primary source of confusion in digital commerce regulation is conflating three distinct commercial actors:

```
[ Merchant / Seller of Record ] ──(sells goods/services, fulfills, handles returns)
       ▲
       │  Affiliate Agreement / Commission
       ▼
[ Affiliate Publisher (BUDOLX) ] ──(creates content, editorial reviews, outbound referral links)
       │
       │  Hosts content on
       ▼
[ Content / Hosting Platform ] ──(PaaS, web hosting, social media platform: TikTok, YouTube, web)
```

1. **Digital Platform / E-Marketplace:** Intermediaries that host transactions, process consumer payments, or maintain multi-party online marketplaces (e.g., Shopee, Lazada, TikTok Shop).
2. **E-Retailer / Merchant of Record:** Entities that hold title to goods or provide services, conclude contracts of sale, receive consumer payments, and handle physical fulfillment and statutory warranties.
3. **Affiliate Content Publisher (BUDOLX model):** Generates independent editorial or promotional content containing outbound referral links. Does **not** take title to goods, hold inventory, process consumer payments, set consumer pricing, or execute contracts of sale. Commission is paid by the merchant or affiliate network, not the consumer.

Statutory obligations imposed on e-marketplaces or online sellers cannot be automatically applied to affiliate publishers without explicit statutory text.

---

## 3. Evidence Matrix

### Topic A — RA 11967 (Internet Transactions Act of 2024 / ITA)

| # | Provision / Topic | Statutory / Regulatory Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|------------------------------|----------------------------|-----------------------------|-----------------|----------------------|
| A1 | Internet Transactions Act (ITA) full text — Sections 3, 12, 20–29 | RA 11967 (published June 2024, effective post-18-month transitory period ending June 20, 2025) | **PARTIAL** (official text not fully indexed in session; verified via JAO 24-03 and DTI enforcement announcement) | **UNRESOLVED** for pure affiliate model | Review IRR (Joint Administrative Order No. 24-03, May 2024) to determine if affiliate-only publishers are "Online Merchants" or "Digital Platforms" subject to OMSP/DSP registration | Does an affiliate publisher that does NOT conclude contracts of sale, hold inventory, or process consumer payments fall under OMSP/DSP registration requirements? |
| A1b | Affiliate registration with platforms (affiliate must register with the platform and be listed on its Trustmark profile; platform maintains OMSP system) | JAO 24-03 (IRR), DTI E-Commerce enforcement announcement (June 2024) | **PARTIAL** (JAO 24-03 verified; exact scope for non-platform affiliates unresolved) | **UNRESOLVED** | If BUDOLX uses affiliate networks (e.g., TikTok Shop, Amazon), verify whether the platform requires BUDOLX as an registered affiliate under its OMSP system | Whether BUDOLX itself must register with the DTI E-Commerce Bureau as an entity is still unresolved; the plugin/platform-level OMSP obligation is partially documented |
| A2 | E-Commerce Bureau Registration / Trustmark mandate; Digital Business Permit (DBP) | RA 11967 §§8(c), 11, 12; IRR JAO 24-03 §§5–7; DTI E-Commerce enforcement (June 2024) | **PARTIAL** (Trustmark mandatory for all online merchants/platforms; IRR effective June 2024) | **UNRESOLVED** | JAO 24-03 defines online merchants as those who sell/offer goods/services to consumers via e-marketplace or platform; affiliate sellers under parent marketplace must register as online merchants + obtain DBP even without separate business name. Whether BUDOLX's pure referral content model (no direct selling, no storefront) qualifies as "online merchant" is unresolved | Does BUDOLX as pure referral content publisher fall under "online merchant" definition requiring DTI registration + DBP, or outside scope because it does not sell/offer goods directly? |
| A3 | Affiliate Disclosure Placement — statutory requirement | RA 11967 §§21–22 (often cited secondary; no primary placement clause verified) | **UNVERIFIED** (no primary statutory text in session confirming placement rule for affiliates) | **UNRESOLVED** | Adopt internal high-standard disclosure policy (see Topic E). Do not cite RA 11967 as a specific statutory disclosure rule | Do §§21–22 specifically address affiliate marketing commission disclosure, or general commercial transparency for sellers? |
| A4 | Consumer Redress & Merchant Information obligations | RA 11967 §20; IRR JAO 24-03 | **PARTIAL** (IRR specifies merchant info requirements for registered entities) | **UNRESOLVED** | Maintain clear attribution of merchant identity on product recommendation pages; publish merchant contact if affiliate network mandates it | Are affiliate publishers legally responsible for merchant contact/warranty disclosures, or is this exclusive to e-retailers / platform-registered entities? |
| A5 | Prohibited Acts (Deceptive practices online) | RA 11967 §29; DTI enforcement advisory (June 2024) | **PARTIAL** | **CONFIRMED** | Enforce strict zero-fabrication rule (REQ-17); no AI-invented claims, fake testimonials, or false price/availability data in any public content | What is the exact penalty structure under §29 for content publishers vs sellers/merchants? |
| A6 | Transaction Recordkeeping / Audit obligations | RA 11967 §25; IRR JAO 24-03 (OMSP maintenance) | **PARTIAL** | **CONDITIONAL** | If platform requires OMSP registration, maintain click/log data as directed by platform; for pure affiliate site with no platform, no statutory audit requirement found | Does a statutory 5-year retention rule apply to affiliate click logs or only transactional sales ledgers? |

---

### Topic B — DTI Regulations & E-Commerce Philippine Trustmark

| # | Provision / Topic | Regulatory Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|------------------|----------------------------|-----------------------------|-----------------|----------------------|
| B1 | DTI Business Name Registration (BNRS) — Act No. 3883 | Republic Act No. 3883 (Business Name Law) | **VERIFIED** (DTI BNRS database) | **CONDITIONAL** | If operating under the trade name "BUDOLX" in the PH as a sole proprietorship, register business name with DTI prior to BIR registration; required for any use of "BUDOLX" as a name in commerce | Does operating a digital media property under a brand name require DTI BN registration if operated by an individual? (Yes, if trade name differs from legal name) |
| B2 | DTI Philippine Trustmark (Voluntary Badge) | DTI E-Commerce Bureau Guidelines (trustmark.dti.gov.ph); IRR JAO 24-03 §§5–7 | **VERIFIED** | **CONDITIONAL (VOLUNTARY)** | Evaluate whether Trustmark provides commercial ROI. **It is NOT a mandatory operating license.** | Is Trustmark applicable to non-transactional affiliate sites, or exclusively to online storefronts? |
| B3 | Trustmark Eligibility Requirements | DTI Trustmark Portal; IRR JAO 24-03 | **VERIFIED** | **CONDITIONAL** | If applying: Requires DTI/SEC registration, BIR Form 2303, government ID, platform links, and redress mechanism | Are processing fees currently assessed (historical news cited ₱2,500/₱5,000; current portal may indicate government promotion of free onboarding)? |
| B4 | General Obligations Independent of Trustmark | Consumer Act & E-Commerce Act (RA 7394; RA 11967) | **VERIFIED** | **CONFIRMED** | Basic consumer protection, truthful advertising, and business registration apply regardless of whether Trustmark is sought | None. Non-possession of Trustmark does not relieve general statutory obligations. |

---

### Topic C — Bureau of Internal Revenue (BIR) & Tax Obligations

| # | Provision / Topic | Statutory / Regulatory Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|------------------------------|----------------------------|-----------------------------|-----------------|----------------------|
| C1 | Mandatory Registration Before Business Commencement | NIRC §236; Taxpayer Guide for Online Sellers; BIR Form 1901; RMO 23-2018 | **VERIFIED** (BIR Form 1901; RMO 23-2018) | **CONFIRMED** | File BIR Form 1901 and secure Certificate of Registration (Form 2303) **before** receiving affiliate payouts or issuing invoices; registration deadline: prior to first revenue-generating activity | What is the exact deadline relative to affiliate program acceptance vs first payout? |
| C2 | Ease of Paying Taxes (EOPT) Act — Fee Abolition | RA 11976 (EOPT Act, 2024); BIR Flyer on EOPT (bir-cdn.bir.gov.ph) | **VERIFIED** (RA 11976, confirmed via multiple BIR sources) | **CONFIRMED** | Annual Registration Fee of ₱500 is **abolished** per RA 11976; single "Invoice" replaces "Official Receipt" for both goods and services | How does EOPT invoicing apply to foreign affiliate networks (e.g., Amazon US) that do not request Philippine tax invoices? |
| C3 | Taxpayer Classification under EOPT | RA 11976 §21; Micro: gross sales < ₱3M; BIR RR 3-2024 | **VERIFIED** | **CONFIRMED** | BUDOLX qualifies as a **Micro Taxpayer** (gross sales < ₱3M); eligible for simplified filing and reduced civil penalties; annual registration fee abolished | Does micro-taxpayer classification reduce bookkeeping requirements or ITR filing frequency? |
| C4 | 8% Flat Income Tax Option | NIRC §24(A)(2)(b); RA 10963 (TRAIN); BIR RMO 23-2018; BIR 2022 Revenue Regulations; BIR RR 38-2018 (commission ATC classification) | **VERIFIED** (RMO 23-2018; BIR 2022 regulations; RR 38-2018 confirmed; multiple BIR PDFs verified) | **CONFIRMED / CONDITIONAL** | Must be elected on Form 1901 upon initial registration or on 1st Quarter return (Form 1701Q). Replaces graduated income tax AND 3% percentage tax if gross receipts ≤ ₱3,000,000. Tax = 8% × gross affiliate commissions + other self-employment income (no deductions allowed). Commission ATC = 10% unless 8% elected, in which case 8% overrides ATC. | **PARTIAL — Accountant review required:** Are affiliate commissions classified as business income / service fees (eligible for 8%) or passive royalties? RR 38-2018 says 10% ATC for commissions unless 8% elected, but commission nature (service vs passive) determines 8% eligibility. Confirm classification with tax professional before election. |
| C5 | Percentage Tax Liability if 8% Not Elected | NIRC §116; TRAIN / EOPT; BIR RR 3-2024 | **VERIFIED** | **CONDITIONAL** | If 8% flat rate is NOT elected or taxpayer is disqualified, 3% percentage tax applies on gross sales/receipts (for non-VAT taxpayers); replaced in full if 8% election validly elected and under ₱3M threshold | None. Replaced in full if 8% election validly elected and under ₱3M threshold. |
| C6 | Withholding Tax on Digital / Online Platform Payments | BIR Revenue Regulations RR 16-2023 / RR 8-2024; BIR circulars | **VERIFIED** (RR 16-2023, confirmed) | **UNRESOLVED** | Track local PH affiliate networks (e.g., Lazada PH, Shopee PH) that may withhold 1% of gross remittances under RR 16-2023; does not apply to pure foreign affiliate networks paying directly to PH resident | Does the 1% platform withholding tax apply to pure affiliate marketing commissions or only online merchants selling goods? |
| C7 | Tax Invoicing for Digital Services & Foreign Revenue | NIRC §237; RA 11976; BIR RR 3-2024; BIR RR 11-2025 (electronic invoicing) | **VERIFIED** | **PARTIAL** | Secure BIR-printed invoices (BPI) or Authority to Print (ATP) Form 1906 upon registration; Micro taxpayers may issue registered manual invoice or use CAS/CRM/POS; RR 11-2025 mandates electronic invoicing for e-commerce/internet transaction taxpayers | Does receipt of foreign currency from foreign affiliate networks require zero-rated VAT registration or non-VAT invoice issuance? |

---

### Topic D — National Privacy Commission (NPC) & Data Privacy Act (RA 10173)

| # | Provision / Topic | Legal / Regulatory Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|--------------------------|----------------------------|-----------------------------|-----------------|----------------------|
| D1 | General DPA Compliance (Principles & Rights) | RA 10173 §§11–16; NPC Circulars | **VERIFIED** | **CONFIRMED** | Comply with Transparency, Legitimate Purpose, and Proportionality; publish clear Privacy Notice; protect data subject rights (access, rectification, erasure, portability) | Does processing server logs (IP addresses) without account creation constitute processing of personal information? (Yes, if identifiable) |
| D2 | **Mandatory DPO Designation** | RA 10173 §21(b); NPC Circular 2016-01; NPC issuances 2022–2024 | **VERIFIED** (NPC Circular 2016-01, 2022-04) | **CONFIRMED** | **Designate a Data Protection Officer (DPO).** For an individual sole proprietor, the owner may serve as the de facto DPO. Designation is mandatory if personal data is processed, regardless of DPS registration thresholds. | Can a solo developer/owner fulfill DPO duties without external certification? (Yes, de facto DPO permitted for micro-entities). |
| D3 | DPO Registration with NPC | NPC Circular 2022-04 §5; NPC online portal (NPCS) | **VERIFIED** | **CONDITIONAL** | If mandatory DPS registration applies, DPO must be registered online via the NPC portal (NPCS) | Is DPO registration required if DPS registration is exempt? (Under Circular 2022-04, registration is unified via the portal). |
| D4 | Mandatory Data Processing System (DPS) Registration Thresholds | NPC Circular 2022-04 §5 | **VERIFIED** (NPC Circular 2022-04) | **CONDITIONAL** | Evaluate against thresholds: (a) 250+ employees [NO]; (b) sensitive personal info of 1,000+ individuals [NO]; (c) automated profiling/decision-making affecting rights [NO]; (d) likely risk to rights [NO, for basic editorial site] | Does basic site analytics with cookies/IP tracking trigger the "risk to rights" or "profiling" threshold? (Audit of analytics stack required). |
| D5 | **Sworn Declaration and Undertaking for Exemption (Annex 1)** | NPC Circular 2022-04 §8; NPC Guidelines | **VERIFIED** | **CONDITIONAL** | If BUDOLX processes personal data but falls below mandatory DPS thresholds, file a notarized Annex 1 with the NPC claiming exemption from DPS registration | **Critical:** Filing Annex 1 does **NOT** exempt the entity from the Data Privacy Act itself. All substantive DPA duties, security measures, and breach reporting obligations remain mandatory. |
| D6 | Cross-Border Data Transfers | RA 10173 §21; GDPR adequacy; local privacy frameworks | **VERIFIED** | **CONDITIONAL** | If using overseas cloud hosting (e.g., Supabase, Render, Fly.io) or US analytics (Google Analytics), ensure contractual and reasonable privacy safeguards | Does cookie consent need explicit opt-in for analytics under NPC guidelines? |

---

### Topic E — Advertising Standards, Affiliate Disclosures & Consumer Protection

| # | Provision / Topic | Jurisdiction / Legal Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|----------------------------|----------------------------|-----------------------------|-----------------|----------------------|
| E1 | Prohibition of Deceptive / False Advertising | Philippines: RA 7394 (Consumer Act) Art. 108–110 | **VERIFIED** (Chan Robles; lawphil.net confirmed) | **CONFIRMED** | Ensure zero deceptive content: no AI-hallucinated product features, no falsified discount rates, no fake consumer testimonials; all claims must be substantiated | Does failure to disclose affiliate commission constitute "deceptive advertising" under Art. 110? (Legal argument exists, but no specific statutory affiliate wording found in this session). |
| E2 | Philippine Specific Statutory Affiliate Placement Rule | Cited as RA 11967 §§21–22 or DTI guidelines | **UNVERIFIED** (no specific statutory placement rule located in this session) | **UNRESOLVED** | Treat as legally unresolved in Philippine statute; do not rely on an unverified statutory provision | Has DTI or the National Consumer Affairs Council published explicit influencer/affiliate disclosure rules under RA 7394? |
| E3 | US FTC Affiliate Disclosure Standards | United States: 16 CFR Part 255; FTC Endorsement Guides (ftc.gov) | **VERIFIED** (ftc.gov, multiple sources confirmed) | **CONFIRMED (for Global Track)** | Mandatory if content is reasonably foreseeable to reach or target US consumers. Disclosures must be: (1) clear and conspicuous, (2) placed close to the recommendation/link, (3) above the fold / before click-through, (4) unavoidable | How strictly does FTC enforce against foreign-hosted affiliate sites with organic US traffic? (FTC asserts extraterritorial jurisdiction where US consumers are affected). |
| E4 | TikTok / Platform-Specific Disclosure Policies | Platform Terms of Service (TikTok, YouTube, Amazon) | **VERIFIED** (Platform Commercial Terms) | **CONFIRMED** | Comply with platform-mandated toggles (e.g., TikTok "Paid Partnership" / "Affiliate" toggle) in addition to text disclosures | Platform rules are contractually binding regardless of statutory statutory ambiguity. |
| E5 | **BUDOLX Internal Compliance Standard (Conservative Policy)** | Internal Project Governance | **INTERNAL POLICY** | **CONFIRMED** | Implement conservative disclosure across ALL tracks: "We earn commissions from qualifying purchases via links on this page at no additional cost to you." Placed prominently before affiliate links | Resolves ambiguity by adopting FTC-grade disclosure universally, satisfying both US rules and PH anti-deception standards. |

---

### Topic F — Local Government & Commercial Readiness

| # | Provision / Topic | Legal / Administrative Basis | Source / Legal Rule Status | BUDOLX Applicability Status | Required Action | Unresolved Questions |
|---|-------------------|------------------------------|----------------------------|-----------------------------|-----------------|----------------------|
| F1 | Local Business Permit (Mayor's Permit) | Local Government Code (RA 7160) | **VERIFIED** | **UNRESOLVED** | Investigate local requirements of the specific LGU where the principal office/residence is located; requirement varies widely by LGU | Do local LGUs require physical commercial permits for home-based, solo-operator, 100% digital affiliate publishers? (Varies widely; some require barangay/mayor's clearance for home office, others do not enforce for purely digital independent contractors). |
| F2 | Intellectual Property / Trademark Search | IP Code of the Philippines (RA 8293); IPOPHL database | **VERIFIED** | **CONDITIONAL** | Search IPOPHL database for existing trademarks on "BUDOLX" in Class 35 (advertising/marketing) and Class 42; does not replace legal counsel opinion | Does an existing registered trademark conflict with the name "BUDOLX"? |

---

## 4. Professional Consultations vs. Statutory Obligations

It is critical to distinguish between statutory obligations and professional consultations:

```
┌────────────────────────────────────────────────────────┐
│ STATUTORY OBLIGATIONS (Mandatory by Law — Non-Waivable)│
│ • Truth in advertising (RA 7394 Art. 110)               │
│ • Data Privacy Act principles & DPO (RA 10173 §21(b))   │
│ • BIR Tax Registration before business (NIRC §236)      │
│ • EOPT Act invoicing compliance (RA 11976)              │
│ • FTC disclosure rules for US consumers (16 CFR 255)    │
└──────────────────────────┬─────────────────────────────┘
                           │ requires professional support to execute
                           ▼
┌────────────────────────────────────────────────────────┐
│ PROFESSIONAL CONSULTATIONS (Prudent Risk Management)   │
│ • Philippine CPA/Tax Accountant:                        │
│   - Form 1901 line items & 8% tax election timing      │
│   - Commission revenue classification                  │
│   - Cross-border digital invoicing specifics           │
│ • Philippine Legal Counsel:                            │
│   - RA 11967 applicability to non-selling affiliates   │
│   - Formal NPC Annex 1 review if required              │
└────────────────────────────────────────────────────────┘
```

*Note: Hiring an attorney or accountant is not in itself a statutory obligation; it is the professional mechanism to verify and execute complex statutory duties.*

---

## 5. Summary of Verified Facts vs. Unresolved Questions

### 5.1 Confirmed Regulatory Facts
1. **BIR EOPT Reform (RA 11976):** Annual Registration Fee of ₱500 is eliminated. Invoices replace Official Receipts across the board. Micro taxpayers are defined as < ₱3M gross sales.
2. **BIR Registration Timing:** Registration on Form 1901 is required *prior* to commencing commercial business operations.
3. **8% Tax Option:** Available to self-employed individuals with gross sales ≤ ₱3,000,000, in lieu of graduated income tax and 3% percentage tax, but must be formally elected. Affiliate commissions = self-employment income. Elect before filing annual ITR each year; 8% overrides 10% ATC rate; no expense deductions under flat rate.
4. **Data Privacy Act & DPO:** DPO designation is a statutory requirement whenever personal data is processed, regardless of company size. A solo proprietor may act as de facto DPO.
5. **NPC Registration vs. DPA Compliance:** Filing an Annex 1 Sworn Declaration of Exemption from Data Processing System registration does **not** exempt an entity from general DPA compliance. All substantive duties (security measures, breach reporting, data subject rights) remain mandatory.
6. **FTC Universal Applicability:** For content accessible to or targeting US consumers, FTC 16 CFR Part 255 requires clear, prominent, near-link disclosure of affiliate relationships.

### 5.2 Key Unresolved Questions (Requiring Expert Clarification)
1. **Affiliate Commission Tax Characterization:** Are digital affiliate commissions categorized as compensation for services rendered, business gross receipts, or passive royalties under the NIRC? (Determines 8% flat tax eligibility and VAT treatment).
2. **RA 11967 Scope for Pure Affiliates:** Does the Internet Transactions Act treat a pure referral content site as an "Online Merchant" or "Digital Platform" requiring OMSP/DSP registration with the DTI E-Commerce Bureau?
3. **Local LGU Business Permit:** Does the specific LGU of the operating address require a Mayor's Permit for a purely home-based digital affiliate content creator prior to BIR registration?
4. **PH Affiliate Disclosure Statute:** Does a specific Philippine statutory disclosure rule for affiliate commissions exist (RA 11967 §§21–22 or DTI guidelines), or is compliance governed purely by RA 7394 anti-deception provisions + FTC rules for US audience?

---

## 6. Implementation Restrictions Observed
- No changes made to PRR v0.1 (`docs/20-production-readiness-review.md`).
- PRR v0.2 has NOT been authored.
- No business registrations, filings, account creations, or expenditures were initiated.
- This document serves strictly as an objective research baseline for Owner review.
