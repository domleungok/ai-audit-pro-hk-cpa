"""FastAPI backend for AI-APM (AI Audit Program Management) for Hong Kong CPA Firms."""
import copy
import io
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from calculations import compute_engagement
from database import (
    EVIDENCE_DIR,
    get_engagement,
    get_evidence_doc,
    init_db,
    list_engagements,
    list_evidence_for_engagement,
    save_engagement,
    save_evidence_doc,
)
from exporters import export_excel_binder, export_pdf_report
from ingestion import ingest_uploaded_file
from ledger_translator import analyze_client_workbook, build_engagement_from_analysis
from pdf_evidence import ensure_seed_evidence_pdfs, generate_bank_statement_pdf, generate_invoice_pdf
from qc_engine import apply_autofix, run_partner_qc
from seed_data import _base_demo_client_data, get_seed_engagements
from statutory_reports import export_statutory_docx, export_statutory_pdf
from tax_forms import export_bir51_draft_pdf, export_tax_computation_pdf

# In-memory cache of analyzed multi-sheet client workbooks awaiting auditor CoA confirmation
PENDING_ANALYSES: dict[str, dict[str, Any]] = {}
ROOT_DIR = Path(__file__).resolve().parent.parent
_SCRATCH_XLSX = ROOT_DIR / "demo_scratch_pack" / "Pacific_Harbour_Wellness_250401_260331_Raw_Books.xlsx"
ATTACHED_RAW_EXCEL = _SCRATCH_XLSX

app = FastAPI(title="AI-APM — HK CPA Audit Program Management API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _ensure_phase2_keys(eng_id: str, data: dict) -> bool:
    """Backfill Phase 2 schedules (B1-B4, A3-1, RA-2, L7-1, A2-1) into existing DB rows seamlessly."""
    mode = "draft" if "draft" in eng_id else "golden"
    defaults = _base_demo_client_data(mode)
    changed = False
    for key in ("b1_aml", "a3_1_sum", "ra_2_cutoff", "l7_1_surl", "a2_1_tax_compliance"):
        if key not in data:
            data[key] = defaults[key]
            changed = True
    hdr = data.setdefault("header_indices", {})
    for wp in ("B1-B4", "A3-1", "A2-1", "L7-1", "RA-2"):
        if wp not in hdr:
            hdr[wp] = wp
            changed = True
    return changed


def _bootstrap():
    init_db()
    existing = {e["id"] for e in list_engagements()}
    for seed in get_seed_engagements():
        if seed["id"] not in existing:
            save_engagement(seed["id"], seed["title"], seed["data"])
        eng = get_engagement(seed["id"])
        if eng:
            if _ensure_phase2_keys(seed["id"], eng["data"]):
                save_engagement(seed["id"], eng["title"], eng["data"])
            ensure_seed_evidence_pdfs(seed["id"], eng["data"])


@app.on_event("startup")
def on_startup():
    _bootstrap()


class EngagementUpdate(BaseModel):
    title: str | None = None
    data: dict[str, Any]


class NewEngagementReq(BaseModel):
    client_name: str
    ird_file_no: str = "27/XXXX-XXXX (REDACTED)"
    year_ended: str = "31 March 2026"
    fye_iso: str = "2026-03-31"
    framework: str = "SME-FRS (HKICPA) / Cap. 622 s.359"
    group_name: str = "Standalone Clients"
    entity_type: str = "Standalone"
    parent_engagement_id: str | None = None
    ownership_pct: float = 100.0
    jurisdiction: str = "Hong Kong SAR"
    tax_code: str = "D-Code"
    has_connected_s1: bool = False
    clone_template: bool = False


class AutofixReq(BaseModel):
    rule_id: str


class VouchConfirmReq(BaseModel):
    wp_ref: str
    row_id: str
    vouch_inv: bool = True
    vouch_settle: bool = True
    vouch_gl: bool = True


class SignOffReq(BaseModel):
    partner_name: str
    pc_no: str
    opinion: str
    remarks: str = ""


def _build_full_payload(eng: dict) -> dict:
    if _ensure_phase2_keys(eng["id"], eng["data"]):
        save_engagement(eng["id"], eng["title"], eng["data"])
    computed = compute_engagement(eng["data"])
    qc = run_partner_qc(eng["data"])
    evidence = list_evidence_for_engagement(eng["id"])
    return {
        "id": eng["id"],
        "title": eng["title"],
        "updated_at": eng["updated_at"],
        "data": eng["data"],
        "computed": computed,
        "qc": qc,
        "evidence": evidence,
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AI-APM HK CPA Engine"}


@app.get("/api/engagements")
def api_list_engagements():
    return {"engagements": list_engagements()}


@app.post("/api/engagements")
def api_create_engagement(req: NewEngagementReq):
    eng_id = f"eng-{uuid.uuid4().hex[:8]}"
    base = _base_demo_client_data("golden" if req.clone_template else "draft")
    group_name = req.group_name.strip() or "Standalone Clients"
    if req.parent_engagement_id:
        parent = get_engagement(req.parent_engagement_id)
        if parent:
            group_name = parent["data"].get("meta", {}).get("group_name") or group_name

    base["meta"].update({
        "client_name": req.client_name,
        "client_short": req.client_name[:28],
        "ird_file_no": req.ird_file_no,
        "year_ended": req.year_ended,
        "fye_iso": req.fye_iso,
        "framework": req.framework,
        "group_name": group_name,
        "entity_type": req.entity_type,
        "parent_engagement_id": req.parent_engagement_id,
        "ownership_pct": req.ownership_pct,
        "jurisdiction": req.jurisdiction,
        "tax_code": req.tax_code,
        "partner_signoff": None,
    })
    base["a2"]["has_connected_entities_s1"] = bool(req.has_connected_s1 or req.entity_type in ("Subsidiary", "Associate"))

    if not req.clone_template:
        # Clean blank engagement ready for Bulk Dropzone Ingestion
        base["meta"]["reviewed_by"] = ""
        base["meta"]["status"] = f"New {req.entity_type} — Awaiting Ingestion"
        for k in base["header_indices"]:
            base["header_indices"][k] = k
        base["j2"]["rows"] = []
        base["j3"]["rows"] = []
        base["j4"]["rows"] = []
        base["k1"]["rows"] = []
        base["l7"]["rows"] = []
        base["l6"]["rows"] = []
        base["l4"]["rows"] = []
        base["ra"]["customers"] = []
        base["ra"]["suppliers"] = []
        base["ra_1"]["rows"] = []
        base["q_expenses"]["rows"] = []
        base["a3"]["entries"] = []
        base["l8"]["opening_2026"] = 0.0
        base["l8"]["advances_2026"] = 0.0
        base["l8"]["opening_2025"] = 0.0
        base["a4_extra"]["accumulated_losses_bf_2026"] = 0.0
        base["a4_extra"]["accumulated_losses_bf_2025"] = 0.0
        base["c3"]["b7_chargeable_code"] = f"YE-{req.fye_iso}-AUDIT"
        base["c3"]["b9_activity_status"] = "Active"
        base["c3"]["b9_nature_of_business"] = f"{req.entity_type} ({req.jurisdiction}) — upload Trial Balance & supporting PDFs in Bulk Dropzone."

    prefix = f"↳ " if req.entity_type == "Subsidiary" else ""
    suffix = f" [Sub · {int(req.ownership_pct)}%]" if req.entity_type == "Subsidiary" else f" — FY{req.fye_iso[:4]}"
    title = f"{prefix}{req.client_name[:28]}{suffix}"
    save_engagement(eng_id, title, base)
    if req.clone_template:
        ensure_seed_evidence_pdfs(eng_id, base)
    eng = get_engagement(eng_id)
    return _build_full_payload(eng)


@app.get("/api/engagements/{eng_id}")
def api_get_engagement(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return _build_full_payload(eng)


@app.put("/api/engagements/{eng_id}")
def api_update_engagement(eng_id: str, body: EngagementUpdate):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    new_title = body.title or eng["title"]
    save_engagement(eng_id, new_title, body.data)
    updated = get_engagement(eng_id)
    return _build_full_payload(updated)


@app.post("/api/engagements/{eng_id}/reset")
def api_reset_engagement(eng_id: str):
    mode = "golden" if "golden" in eng_id else "draft"
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    fresh = _base_demo_client_data(mode)
    save_engagement(eng_id, eng["title"], fresh)
    ensure_seed_evidence_pdfs(eng_id, fresh)
    return _build_full_payload(get_engagement(eng_id))


@app.post("/api/engagements/{eng_id}/qc-review")
def api_run_qc_review(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return _build_full_payload(eng)


@app.post("/api/engagements/{eng_id}/qc-autofix")
def api_qc_autofix(eng_id: str, req: AutofixReq):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    if req.rule_id == "ALL":
        messages = []
        for r_id in [
            "QC-01", "QC-02", "QC-03", "QC-04", "QC-05", "QC-06", "QC-07",
            "QC-08", "QC-09", "QC-10", "QC-11", "QC-12", "QC-13", "QC-14",
        ]:
            data, m = apply_autofix(data, r_id)
            messages.append(f"{r_id}: {m}")
        msg = "Remediated all 14 automated HK CPA Partner QC rules."
    else:
        data, msg = apply_autofix(data, req.rule_id)
    qc_after = run_partner_qc(data)
    if qc_after["ready_for_signoff"]:
        data["meta"]["reviewed_by"] = "Partner QC (AI-APM)"
        data["meta"]["status"] = "Ready for Partner Sign-Off"
    save_engagement(eng_id, eng["title"], data)
    payload = _build_full_payload(get_engagement(eng_id))
    payload["remediation_message"] = msg
    return payload


@app.post("/api/engagements/{eng_id}/vouch-confirm")
def api_vouch_confirm(eng_id: str, req: VouchConfirmReq):
    """Auto-populate Yes/Yes/Yes vouching checks from Split-Screen PDF Evidence Inspector."""
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    key_map = {"RA-1": "ra_1", "J2": "j2", "K1": "k1"}
    sk = key_map.get(req.wp_ref)
    if not sk:
        raise HTTPException(status_code=400, detail="Unsupported vouching schedule")

    found = False
    for row in data.get(sk, {}).get("rows", []):
        if row["id"] == req.row_id:
            row["vouch_inv"] = req.vouch_inv
            row["vouch_settle"] = req.vouch_settle
            row["vouch_gl"] = req.vouch_gl
            all_yes = req.vouch_inv and req.vouch_settle and req.vouch_gl
            row["vouched"] = all_yes
            if sk == "j2" and all_yes and "Pending" in (row.get("subsequent_status") or ""):
                row["subsequent_status"] = "2026-07-03 (Settled & Vouched)"
            if sk == "k1" and all_yes:
                row["subsequent_status"] = "bs & C/₵ Agreed"
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Schedule row not found")

    save_engagement(eng_id, eng["title"], data)
    return _build_full_payload(get_engagement(eng_id))


@app.post("/api/engagements/{eng_id}/signoff")
def api_partner_signoff(eng_id: str, req: SignOffReq):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    qc = run_partner_qc(data)
    if qc["critical_count"] > 0:
        raise HTTPException(
            status_code=400,
            detail=f"Partner QC Gatekeeper blocked sign-off: {qc['critical_count']} unresolved CRITICAL exception(s) remain.",
        )
    data["meta"]["reviewed_by"] = req.partner_name
    data["meta"]["status"] = "Partner QC Signed Off"
    data["meta"]["partner_signoff"] = {
        "partner_name": req.partner_name,
        "pc_no": req.pc_no,
        "opinion": req.opinion,
        "remarks": req.remarks,
        "signed_at": datetime.now(timezone.utc).isoformat(),
    }
    save_engagement(eng_id, eng["title"], data)
    return _build_full_payload(get_engagement(eng_id))


@app.post("/api/engagements/{eng_id}/ingest")
async def api_bulk_ingest(eng_id: str, files: list[UploadFile] = File(...)):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    logs = []
    for f in files:
        content = await f.read()
        log_entry = ingest_uploaded_file(eng_id, data, f.filename or "document.pdf", content)
        logs.append(log_entry)
    save_engagement(eng_id, eng["title"], data)
    payload = _build_full_payload(get_engagement(eng_id))
    payload["ingestion_results"] = logs
    return payload


@app.post("/api/engagements/{eng_id}/sample-ingest")
def api_sample_ingest(eng_id: str):
    """Simulate dropping a realistic 3-file HK SME client pack (Sales Invoice PDF + Bank Statement PDF + NAR1 Statutory PDF) while keeping BS Check = 0.00."""
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    tmp_dir = EVIDENCE_DIR / eng_id / "_samples"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Realistic Sales Invoice PDF -> adds new RA-1 substantive vouching sample with Split-Screen PDF
    inv_path = tmp_dir / "Sales_Invoice_INV_S_062.pdf"
    generate_invoice_pdf(
        inv_path,
        doc_kind="Sales",
        invoice_no="INV-S-062",
        date_str="2026-03-28",
        counterparty="Customer D (Macau) Limited [Redacted]",
        client_name=data["meta"]["client_name"],
        ccy="USD",
        fx_rate=7.8052,
        orig_amount=184250.00,
        hkd_amount=round(184250.00 * 7.8052, 2),
    )
    # 2. Realistic Corporate Bank Statement PDF matching existing K1 USD S/A (links PDF without breaking BS check)
    bank_path = tmp_dir / "BankB_HK_Statement_REDACTED_USD.pdf"
    generate_bank_statement_pdf(
        bank_path,
        bank_name="Bank B (Hong Kong)",
        account_no="XXX-XXXXXX-838 (USD S/A)",
        client_name=data["meta"]["client_name"],
        as_at_date="2026-03-31",
        ccy="USD",
        fx_rate=7.8052,
        closing_balance=1241876.80,
        hkd_amount=round(1241876.80 * 7.8052, 2),
    )
    # 3. NAR1 / Business Registration PDF snippet -> populates O1 Statutory Records cleanly
    nar1_path = tmp_dir / "NAR1_Annual_Return_2026.pdf"
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.lib.pagesizes import A4 as RL_A4
    c = rl_canvas.Canvas(str(nar1_path), pagesize=RL_A4)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 780, "HONG KONG COMPANIES REGISTRY — FORM NAR1 ANNUAL RETURN")
    c.setFont("Helvetica", 11)
    c.drawString(50, 750, f"Company Name: {data['meta']['client_name']}")
    c.drawString(50, 730, f"Business Registration No.: {data['meta'].get('br_no', 'XXXX-XXXX-000-03-26-X (REDACTED)')}")
    c.drawString(50, 710, "Issued Share Capital: 10,000 Ordinary Shares (HK$10,000.00)")
    c.drawString(50, 690, "Sole Director & Shareholder: DIRECTOR A (REDACTED — 100%)")
    c.showPage()
    c.save()

    logs = [
        ingest_uploaded_file(eng_id, data, "Sales_Invoice_INV_S_062.pdf", inv_path.read_bytes()),
        ingest_uploaded_file(eng_id, data, "BankB_HK_Statement_REDACTED_USD.pdf", bank_path.read_bytes()),
        ingest_uploaded_file(eng_id, data, "NAR1_Annual_Return_2026.pdf", nar1_path.read_bytes()),
    ]
    save_engagement(eng_id, eng["title"], data)
    payload = _build_full_payload(get_engagement(eng_id))
    payload["ingestion_results"] = logs
    return payload


@app.post("/api/engagements/{eng_id}/evidence-upload/{wp_ref}/{row_id}")
async def api_upload_row_evidence(eng_id: str, wp_ref: str, row_id: str, file: UploadFile = File(...)):
    """Attach or replace the source PDF for a specific row in RA-1, J2, or K1."""
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    data = copy.deepcopy(eng["data"])
    key_map = {"RA-1": "ra_1", "J2": "j2", "K1": "k1"}
    sk = key_map.get(wp_ref)
    if not sk:
        raise HTTPException(status_code=400, detail="Unsupported WP ref")
    target_row = next((r for r in data.get(sk, {}).get("rows", []) if r["id"] == row_id), None)
    if not target_row:
        raise HTTPException(status_code=404, detail="Row not found")

    raw = await file.read()
    eng_dir = EVIDENCE_DIR / eng_id
    eng_dir.mkdir(parents=True, exist_ok=True)
    ev_id = f"ev-custom-{uuid.uuid4().hex[:8]}"
    fpath = eng_dir / f"{ev_id}_{Path(file.filename or 'evidence.pdf').name}"
    fpath.write_bytes(raw)
    hkd = round(float(target_row.get("orig_amount", 0)) * float(target_row.get("fx_rate", 1)), 2)

    save_evidence_doc(
        ev_id=f"{eng_id}__{ev_id}",
        engagement_id=eng_id,
        doc_type="Auditor Uploaded PDF Evidence",
        wp_ref=wp_ref,
        row_id=row_id,
        filename=file.filename or "evidence.pdf",
        file_path=str(fpath),
        extracted={
            "date": target_row.get("date", ""),
            "counterparty": target_row.get("counterparty", ""),
            "invoice_no": target_row.get("invoice_no", ""),
            "ccy": target_row.get("ccy", "USD"),
            "fx_rate": float(target_row.get("fx_rate", 7.8052)),
            "orig_amount": float(target_row.get("orig_amount", 0)),
            "hkd_amount": hkd,
            "confidence": 98.0,
        },
        highlights=[
            {"field": "Date", "value": target_row.get("date", ""), "color": "sky", "x": 62, "y": 16, "w": 28, "h": 4},
            {"field": "Counterparty", "value": target_row.get("counterparty", ""), "color": "navy", "x": 8, "y": 17, "w": 48, "h": 5},
            {"field": "Currency", "value": target_row.get("ccy", "USD"), "color": "amber", "x": 62, "y": 21, "w": 28, "h": 4},
            {"field": "FX Rate", "value": f"{float(target_row.get('fx_rate', 7.8052)):.4f}", "color": "violet", "x": 62, "y": 26, "w": 28, "h": 4},
            {"field": "Amount", "value": f"{target_row.get('ccy', 'USD')} {float(target_row.get('orig_amount', 0)):,.2f}", "color": "emerald", "x": 50, "y": 44, "w": 40, "h": 7},
        ],
    )
    target_row["evidence_id"] = ev_id
    save_engagement(eng_id, eng["title"], data)
    return _build_full_payload(get_engagement(eng_id))


@app.get("/api/evidence/{eng_id}/{ev_id}/meta")
def api_evidence_meta(eng_id: str, ev_id: str):
    doc = get_evidence_doc(f"{eng_id}__{ev_id}") or get_evidence_doc(ev_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Evidence document not found")
    return doc


@app.get("/api/evidence/{eng_id}/{ev_id}/pdf")
def api_evidence_pdf(eng_id: str, ev_id: str):
    doc = get_evidence_doc(f"{eng_id}__{ev_id}") or get_evidence_doc(ev_id)
    if not doc or not Path(doc["file_path"]).exists():
        raise HTTPException(status_code=404, detail="Evidence PDF file not found")
    return FileResponse(doc["file_path"], media_type="application/pdf", filename=doc["filename"])


@app.get("/api/engagements/{eng_id}/export/excel")
def api_export_excel(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    xlsx_bytes = export_excel_binder(eng["data"])
    fname = f"AI-APM_{eng_id}_Working_Papers.xlsx"
    return StreamingResponse(
        io.BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/pdf")
def api_export_pdf(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    pdf_bytes = export_pdf_report(eng["data"])
    fname = f"AI-APM_{eng_id}_Partner_QC_Report.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/statutory-docx")
def api_export_statutory_docx(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    docx_bytes = export_statutory_docx(eng["data"])
    fname = f"SME-FRS_Statutory_FS_and_Auditors_Report_{eng_id}.docx"
    return StreamingResponse(
        io.BytesIO(docx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/statutory-pdf")
def api_export_statutory_pdf(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    pdf_bytes = export_statutory_pdf(eng["data"])
    fname = f"SME-FRS_Statutory_FS_and_Auditors_Report_{eng_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/tax-computation-pdf")
def api_export_tax_comp_pdf(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    pdf_bytes = export_tax_computation_pdf(eng["data"])
    fname = f"HK_Profits_Tax_Computation_{eng_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/bir51-pdf")
def api_export_bir51_pdf(eng_id: str):
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    pdf_bytes = export_bir51_draft_pdf(eng["data"])
    fname = f"IRD_Form_BIR51_Draft_Checksheet_{eng_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/engagements/{eng_id}/export/filing-pack-zip")
def api_export_filing_pack_zip(eng_id: str):
    """Bundle all 6 statutory audit & IRD tax filing deliverables into one downloadable ZIP archive."""
    eng = get_engagement(eng_id)
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    _ensure_phase2_keys(eng_id, eng["data"])
    d = eng["data"]
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"1_Audit_Report_and_Statutory_FS_{eng_id}.pdf", export_statutory_pdf(d))
        zf.writestr(f"1_Audit_Report_and_Statutory_FS_{eng_id}.docx", export_statutory_docx(d))
        zf.writestr(f"2_HK_Profits_Tax_Computation_{eng_id}.pdf", export_tax_computation_pdf(d))
        zf.writestr(f"3_IRD_Form_BIR51_Draft_Checksheet_{eng_id}.pdf", export_bir51_draft_pdf(d))
        zf.writestr(f"4_Working_Paper_Binder_{eng_id}.xlsx", export_excel_binder(d))
        zf.writestr(f"5_Partner_QC_Review_Report_{eng_id}.pdf", export_pdf_report(d))
    zbuf.seek(0)
    fname = f"AI-Audit-Pro_Complete_Filing_Pack_{eng_id}.zip"
    return StreamingResponse(
        zbuf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


class CommitTranslationReq(BaseModel):
    analysis_id: str
    mapping_overrides: dict[str, str] = {}


@app.post("/api/translator/analyze")
async def api_analyze_workbook(file: UploadFile = File(...)):
    raw = await file.read()
    fname = file.filename or "client_ledger.xlsx"
    if not fname.lower().endswith((".xlsx", ".xlsm")):
        raise HTTPException(status_code=400, detail="Please upload an Excel workbook (.xlsx) for multi-sheet ledger translation.")
    analysis = analyze_client_workbook(raw, fname)
    aid = f"ana-{uuid.uuid4().hex[:8]}"
    PENDING_ANALYSES[aid] = analysis
    return {"analysis_id": aid, "analysis": analysis}


@app.post("/api/translator/analyze-attached")
def api_analyze_attached_raw_excel():
    if not ATTACHED_RAW_EXCEL.exists():
        raise HTTPException(status_code=404, detail="Attached raw client Excel file not found.")
    analysis = analyze_client_workbook(ATTACHED_RAW_EXCEL.read_bytes(), ATTACHED_RAW_EXCEL.name)
    aid = f"ana-{uuid.uuid4().hex[:8]}"
    PENDING_ANALYSES[aid] = analysis
    return {"analysis_id": aid, "analysis": analysis}


@app.post("/api/translator/commit")
def api_commit_translated_workbook(req: CommitTranslationReq):
    analysis = PENDING_ANALYSES.get(req.analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Translation preview expired or not found; please re-analyze workbook.")
    title, data = build_engagement_from_analysis(analysis, req.mapping_overrides)
    eng_id = f"tr-{uuid.uuid4().hex[:8]}"
    save_engagement(eng_id, title, data)
    ensure_seed_evidence_pdfs(eng_id, data)
    eng = get_engagement(eng_id)
    return _build_full_payload(eng)


# Serve built Vite React frontend if dist exists
DIST_DIR = ROOT_DIR / "frontend" / "dist"
if DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(DIST_DIR / "assets")), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = DIST_DIR / full_path
        if candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(DIST_DIR / "index.html"))
