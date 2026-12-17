# AI-Audit Pro (AI-APM) — Hong Kong CPA Audit Program Management

**Live Public HTTPS Interactive Demo (GitHub Pages):**  
👉 **https://domleungok.github.io/ai-audit-pro-hk-cpa/**

**One-Click Full-Stack Cloud Deploy (FastAPI + React + Live `.docx`/`.xlsx`/`.pdf` Exports):**  
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/domleungok/ai-audit-pro-hk-cpa)

---

## Overview

**AI-Audit Pro** is a full-stack audit workbench engineered for **Hong Kong CPA firms** auditing SMEs under **SME-FRS / HKFRS**, **HKSAs**, **HKSQM 1**, the **Companies Ordinance (Cap. 622)**, the **Inland Revenue Ordinance (Cap. 112)**, and **AMLO (Cap. 615)**.

### Key Capabilities
1. **Bulk Dropzone & Bilingual Client Ledger Translator (`backend/ledger_translator.py`):**
   - Ingests messy 8-sheet Chinese/bilingual client Excel packs (試算平衡表, 資產負債表, 損益表, 購銷明細表, 年結日後找數表, 會計分錄序時簿), recovers opening balances from `記-1 上年結轉`, detects indirect FX quotes (`CNY ÷ 0.9082`), deduplicates customer typos, reclassifies Mainland-to-HK SME-FRS items, and runs **HKSA 240 Journal Entry Testing (JET)**.
2. **25 Dynamically Linked HK CPA Working Papers:**
   - `B1-B4` (AML/KYC/SCR), `C3` (Planning Memo), `C8` (Materiality Calculator with hard `Materiality > PBT` guardrail), `A4` & `A4-1` (Adjusted BS & P&L with bracketed negative Net Liabilities), `A3` & `A3-1` (PAJ & HKSA 450 Unadjusted SUM), `A2` (8.25% / 16.5% Two-Tiered HK Profits Tax + Cap. 112AB), `A2-1` (Cap. 622 `s.359` Monitor + DIPN 21 Offshore Scorer + FSIE), `J2–J4`, `K1`, `L4–L8`, `L7-1` (SURL), `O1`, `P1`, `RA`, `RA-1`, `RA-2` (±15d Cut-Off), `Q1–Q5`, and `RPT`.
3. **Split-Screen PDF Evidence Vouching (`RA-1`, `J2`, `K1`):**
   - Click any row to render the source PDF invoice/bank statement (`pdfjs-dist`) with highlighted extracted fields (`Date`, `Counterparty`, `Currency`, `FX Rate`, `Amount`) and one-click `Yes / Yes / Yes` 3-way vouching.
4. **14-Rule Partner QC Gatekeeper & One-Click Statutory Reports:**
   - Automated scan (`QC-01`–`QC-14`), Partner Sign-Off lock with Practising Certificate No., and one-click exports to **SME-FRS Statutory Financial Statements & Independent Auditor's Report (`.docx` & `.pdf`)** + **Golden Master Working Paper Binder (`.xlsx` with live formulas)**.

---

## Included Client Demo Packs & Documentation
> **Confidentiality & PDPO (Cap. 486) Notice:** All client entity names, IRD file numbers, Companies Registry (CR) / Business Registration (BR) numbers, corporate bank account numbers, director/UBO identities, addresses, and counterparties in this public demonstration have been fully redacted or replaced with synthetic placeholder data.

- **`docs/index.html`** — Zero-install GitHub Pages Live Interactive Demo (preloaded with *Client A [Redacted]* & synthetic *Pacific Harbour Wellness*)
- **`demo_scratch_pack/`** — Independent 4-file synthetic HK SME client pack (*Pacific Harbour Wellness Trading Limited*: 8-tab raw Excel + Corporate Bank Statement PDF + Sales Invoice PDF + NAR1 PDF)
- **`deliverables/AI-Audit-Pro_User_Manual_EN_ZH.docx`** — Complete Bilingual English & Traditional Chinese User Manual (Junior → Senior → Manager/EQCR → Practising Partner)
- **`deliverables/AI-Audit-Pro_Improvement_Report.docx`** — Executive Transformation Report (Original Manual APM → AI-Audit Pro v2.0)

---

## Quick Start (Full-Stack Locally or via Docker)

### Option 1: Docker Compose (Recommended)
```bash
docker compose up --build
# Open http://localhost:8000
```

### Option 2: Native Local Launch (macOS / Linux)
```bash
./start_local.sh
# Open http://localhost:8000
```

### Option 3: Offline Portable HTML
Double-click `deploy/AI-Audit-Pro_Standalone_Demo.html` in Chrome, Edge, or Safari — zero server required.
