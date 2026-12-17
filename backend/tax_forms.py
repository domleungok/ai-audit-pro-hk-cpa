"""Standalone HK Profits Tax Computation PDF, Draft IRD BIR51 Tax Return PDF, and Complete Filing Pack ZIP exporter."""
import io
import re
import zipfile
from datetime import datetime
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from calculations import compute_engagement

NAVY = colors.HexColor("#0F2537")
SLATE = colors.HexColor("#1E3A5F")
SUB_BG = colors.HexColor("#F1F5F9")
ZEBRA = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FFFBEB")
WARN_TXT = colors.HexColor("#92400E")
OK_BG = colors.HexColor("#ECFDF5")
OK_TXT = colors.HexColor("#065F46")
IRD_GREEN = colors.HexColor("#14532D")


def _ascii(text: str) -> str:
    s = str(text or "")
    s = re.sub(r"\s*\([^()]*\([^()]*\)[^()]*\)", "", s)
    s = re.sub(r"\s*\([^)]*[^\x00-\x7F][^)]*\)", "", s)
    s = re.sub(r"[^\x20-\x7E]+", " ", s).strip()
    return re.sub(r"\s{2,}", " ", s) or "Client Entity Limited"


def _fmt(v: float, dec: int = 2) -> str:
    n = float(v or 0.0)
    if abs(n) < 0.005:
        return "-"
    s = f"{abs(n):,.{dec}f}"
    return f"({s})" if n < 0 else s


def export_tax_computation_pdf(data: dict) -> bytes:
    """Generate a standalone Hong Kong Profits Tax Computation Schedule (YA 2025/26) PDF ready for IRD submission."""
    comp = compute_engagement(data)
    meta = data.get("meta", {})
    a2 = comp["a2"]
    pl = comp["a4_1"]
    p1 = comp["p1"]
    a2_cfg = data.get("a2", {})
    a2_1 = data.get("a2_1_tax_compliance", {})

    client = _ascii(meta.get("client_name", "Client Entity Limited"))
    firm = _ascii(meta.get("firm_name_en", "DEMO PRACTISING CPA LIMITED"))
    ird = _ascii(meta.get("ird_file_no", "27/XXXX-XXXX (REDACTED)"))
    br = _ascii(meta.get("br_no", "XXXX-XXXX-000-03-26-X (REDACTED)"))
    fye = _ascii(meta.get("year_ended", "31 March 2026"))
    fye_iso = meta.get("fye_iso", "2026-03-31")
    yyyy = int(fye_iso[:4])
    ya_label = f"{yyyy-1}/{str(yyyy)[2:]}"
    next_ya = f"{yyyy}/{str(yyyy+1)[2:]}"
    connected = bool(a2_cfg.get("has_connected_entities_s1", False))

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    t_st = ParagraphStyle("TC_T", parent=styles["Heading1"], fontSize=13.5, textColor=colors.white, spaceAfter=2, leading=16)
    sub_st = ParagraphStyle("TC_S", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor("#E2E8F0"))
    h2 = ParagraphStyle("TC_H2", parent=styles["Heading2"], fontSize=10, textColor=NAVY, spaceBefore=12, spaceAfter=4)
    body = ParagraphStyle("TC_B", parent=styles["Normal"], fontSize=8.2, leading=11.5, textColor=colors.HexColor("#334155"))

    banner = Table([[Paragraph(f"{client}<br/><font size='10'>PROPOSED HONG KONG PROFITS TAX COMPUTATION — YEAR OF ASSESSMENT {ya_label}</font>", t_st)],
                    [Paragraph(f"Basis Period: 1 April {yyyy-1} to {fye}  |  Prepared under Inland Revenue Ordinance (Cap. 112)  |  Schedule A2", sub_st)]],
                   colWidths=[174 * mm])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("BACKGROUND", (0, 1), (-1, 1), SLATE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 6),
    ]))

    meta_tbl = Table([
        ["IRD File No.:", ird, "Tax Representative:", firm],
        ["Business Reg. No.:", br, "Filing Code / Group:", f"{_ascii(meta.get('tax_code', 'D-Code'))}  |  {_ascii(meta.get('entity_type', 'Standalone'))}"],
        ["Currency:", "Hong Kong Dollars (HK$)", "Two-Tiered Election:", "NO (Form S1 Connected — 16.5%)" if connected else "YES (First HK$2M @ 8.25%)"],
        ["Filing Position:", _ascii(a2_1.get("tax_filing_position", "Onshore Taxable")), "Date Prepared:", datetime.now().strftime("%d %B %Y")],
    ], colWidths=[32 * mm, 55 * mm, 35 * mm, 52 * mm])
    meta_tbl.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("BACKGROUND", (0, 0), (-1, -1), ZEBRA),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    bank_int = comp["q_expenses"]["bank_interest_2026"]
    exempt_ded = round(bank_int) if a2_cfg.get("exempt_bank_interest_deduct", True) else 0
    rows = [
        ["Description / Statutory Reference", "Base (HK$)", "Rate", "Amount (HK$)"],
        ["Profit before taxation per audited Income Statement (A4-1)", "", "", _fmt(pl["pbt_final_2026"], 2)],
        ["Less: Non-taxable HK bank interest income (Exemption Order Cap. 112AB)", _fmt(bank_int, 2), "Exempt", _fmt(-exempt_ded, 0)],
        ["Add: Disallowable expenses / depreciation (per Q1-Q5 review)", "", "", "-"],
        ["Less: Balancing / depreciation allowances", "", "", "-"],
        ["Less: Approved tax losses brought forward (IRO s.19C)", "", "", "-"],
        [f"ASSESSABLE PROFIT / (ADJUSTED LOSS) FOR YA {ya_label}", "", "", _fmt(a2["assessable_profit"], 0)],
        ["", "", "", ""],
        ["Tier 1: First HK$2,000,000 of assessable profits", _fmt(a2["tier1_base"], 0), "8.25%", _fmt(a2["tier1_tax"], 0)],
        ["Tier 2: Remainder exceeding HK$2,000,000 (or connected entity)", _fmt(a2["tier2_base"], 0), "16.50%", _fmt(a2["tier2_tax"], 0)],
        [f"Gross Profits Tax for YA {ya_label}", "", "", _fmt(a2["gross_tax"], 0)],
        [f"Less: {ya_label} One-off Budget Tax Reduction (100%, cap HK$3,000)", "", "100%", _fmt(-a2["one_off_reduction"], 0)],
        [f"FINAL PROFITS TAX PAYABLE FOR YA {ya_label} (PAJ-01)", "", "", _fmt(a2["final_tax_ya"], 0)],
    ]
    comp_tbl = Table(rows, colWidths=[106 * mm, 24 * mm, 16 * mm, 28 * mm])
    comp_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SLATE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("BACKGROUND", (0, 6), (-1, 6), SUB_BG),
        ("FONTNAME", (0, 6), (-1, 6), "Helvetica-Bold"),
        ("BACKGROUND", (0, 12), (-1, 12), OK_BG),
        ("FONTNAME", (0, 12), (-1, 12), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 12), (-1, 12), OK_TXT),
        ("LINEABOVE", (0, 12), (-1, 12), 1.0, NAVY),
        ("LINEBELOW", (0, 12), (-1, 12), 1.5, NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    prov_rows = [
        [f"Provisional Tax ({next_ya}) & Tax Payable Roll-Forward (P1)", "Amount (HK$)"],
        [f"Final Profits Tax payable for YA {ya_label}", _fmt(a2["final_tax_ya"], 0)],
        [f"Less: Provisional Profits Tax paid for YA {ya_label}", _fmt(-a2["provisional_tax_paid"], 0)],
        [f"NET BALANCE OF YA {ya_label} PROFITS TAX PAYABLE / (REFUNDABLE) (P1)", _fmt(a2["balance_final_tax"], 0)],
        [f"Add: Provisional Profits Tax for YA {next_ya} (before reduction)", _fmt(a2["next_provisional_tax"], 0)],
        ["ESTIMATED TOTAL IRD DEMAND NOTE (75% + 25% Instalments)", _fmt(a2["total_demand_note"], 0)],
    ]
    prov_tbl = Table(prov_rows, colWidths=[146 * mm, 28 * mm])
    prov_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SLATE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("BACKGROUND", (0, 3), (-1, 3), SUB_BG),
        ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
        ("BACKGROUND", (0, 5), (-1, 5), WARN_BG),
        ("FONTNAME", (0, 5), (-1, 5), "Helvetica-Bold"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    story: list[Any] = [
        banner, Spacer(1, 5 * mm), meta_tbl, Spacer(1, 4 * mm),
        Paragraph("1. Profits Tax Computation & Two-Tiered Rates Calculation", h2),
        comp_tbl, Spacer(1, 5 * mm),
        Paragraph("2. Statement of Tax Payable & Provisional Tax Estimate", h2),
        prov_tbl, Spacer(1, 5 * mm),
        Paragraph("3. Supporting Tax Notes & Statutory Declarations", h2),
        Paragraph(
            f"<b>(a) Two-Tiered Profits Tax Rates (Form IR1477 / S1):</b> "
            f"{'The Company is a connected entity where another nominated group entity has elected the two-tiered rates; hence all assessable profits are chargeable at 16.5%.' if connected else 'No other connected entity has been nominated to apply the two-tiered profits tax rates for the year of assessment. The Company elects the two-tiered regime (8.25% on the first HK$2,000,000).'}",
            body,
        ),
        Spacer(1, 2 * mm),
        Paragraph(
            f"<b>(b) Bank Interest Exemption (Cap. 112AB):</b> Bank interest income of HK${_fmt(bank_int, 2)} was derived from deposits placed with authorized institutions in Hong Kong and is exempt from Profits Tax under the Exemption from Profits Tax (Interest Income) Order.",
            body,
        ),
        Spacer(1, 2 * mm),
        Paragraph(
            f"<b>(c) FSIE Regime (IRO s.15H-15T):</b> {_ascii(a2_1.get('fsie_conclusion', 'Not applicable.'))}",
            body,
        ),
        Spacer(1, 10 * mm),
        Paragraph(
            f"<i>Prepared by {firm} using AI-Audit Pro Workbench. Subject to final assessment by the Inland Revenue Department of the HKSAR.</i>",
            ParagraphStyle("F", parent=body, fontSize=7.2, textColor=colors.HexColor("#64748B")),
        ),
    ]
    doc.build(story)
    return buf.getvalue()


def export_bir51_draft_pdf(data: dict) -> bytes:
    """Generate a structured Draft IRD Form BIR51 (Profits Tax Return - Corporations) + Supplementary Form S1 Checksheet PDF."""
    comp = compute_engagement(data)
    meta = data.get("meta", {})
    a2 = comp["a2"]
    pl = comp["a4_1"]
    a4 = comp["a4"]
    s359 = comp["s359"]
    a2_cfg = data.get("a2", {})
    signoff = meta.get("partner_signoff") or {}
    connected = bool(a2_cfg.get("has_connected_entities_s1", False))

    client = _ascii(meta.get("client_name", "Client Entity Limited"))
    firm = _ascii(meta.get("firm_name_en", "DEMO PRACTISING CPA LIMITED"))
    ird = _ascii(meta.get("ird_file_no", "27/XXXX-XXXX (REDACTED)"))
    br = _ascii(meta.get("br_no", "XXXX-XXXX-000-03-26-X (REDACTED)"))
    fye_iso = meta.get("fye_iso", "2026-03-31")
    yyyy = int(fye_iso[:4])
    ya_label = f"{yyyy-1}/{str(yyyy)[2:]}"
    director = _ascii(data.get("l8", {}).get("director_name", "DIRECTOR A (REDACTED)"))
    pc_no = _ascii(signoff.get("pc_no", "P0XXXX (REDACTED)"))
    turnover = pl["turnover_2026"]
    gross_income_le_2m = turnover <= 2000000

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=14 * mm)
    styles = getSampleStyleSheet()
    t_st = ParagraphStyle("B_T", parent=styles["Heading1"], fontSize=12.5, textColor=colors.white, leading=15)
    h2 = ParagraphStyle("B_H2", parent=styles["Heading2"], fontSize=9.8, textColor=IRD_GREEN, spaceBefore=9, spaceAfter=3)
    body = ParagraphStyle("B_B", parent=styles["Normal"], fontSize=7.9, leading=10.8, textColor=colors.HexColor("#1E293B"))

    warn = Table([[Paragraph(
        "<b>DRAFT FILING CHECKSHEET — NOT AN OFFICIAL IRD RETURN.</b> Transcribe verified figures below to the official IRD Form BIR51 / eTAX Portal (B.I.R. 51) before signing and submission.",
        ParagraphStyle("W", parent=body, fontSize=7.6, textColor=WARN_TXT, alignment=1),
    )]], colWidths=[178 * mm])
    warn.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), WARN_BG), ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#D97706")), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))

    hdr = Table([
        [Paragraph(f"INLAND REVENUE DEPARTMENT — HKSAR (DRAFT TRANSCRIPTION COPY)<br/><font size='10.5'>PROFITS TAX RETURN — CORPORATIONS (FORM B.I.R. 51)  |  YA {ya_label}</font>", t_st)],
    ], colWidths=[178 * mm])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), IRD_GREEN), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))

    id_tbl = Table([
        ["Name of Corporation:", client, "IRD File No.:", ird],
        ["Business Registration No.:", br, "Basis Period:", f"01/04/{yyyy-1} to {fye_iso[8:]}/{fye_iso[5:7]}/{yyyy}"],
        ["Principal Business Activity:", "Cross-border trading (SME)", "Tax Code / Group:", f"{_ascii(meta.get('tax_code', 'D-Code'))} | {_ascii(meta.get('entity_type', 'Standalone'))}"],
        ["Small Corporation (<= HK$2M)?", "YES" if gross_income_le_2m else "NO (Attach FS + Tax Comp)", "Accounting Framework:", "SME-FRS (Cap. 622 s.359)"],
    ], colWidths=[38 * mm, 66 * mm, 30 * mm, 44 * mm])
    id_tbl.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 7.6),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("BACKGROUND", (0, 0), (-1, -1), ZEBRA),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))

    def _part_tbl(rows_data, widths):
        t = Table(rows_data, colWidths=widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.8),
            ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
            ("ALIGN", (2, 1), (2, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ]))
        return t

    p1_tbl = _part_tbl([
        ["Box", "Part 1 — Statement of Assessable Profits / Adjusted Loss (HK$)", "Amount (HK$)", "WP Ref"],
        ["1.1", f"Assessable Profits for YA {ya_label} (after Cap. 112AB exempt interest)", _fmt(a2["assessable_profit"], 0), "A2"],
        ["1.2", "Adjusted Loss for the year (if applicable)", "NIL", "A2"],
        ["1.3", "Assessable Profits / (Adjusted Loss) subject to Concessionary Rate", "NIL", "A2"],
        ["1.4", "Are you chargeable at two-tiered profits tax rates (Part 2.1)?", "NO (S1)" if connected else "YES", "S1 / A2"],
    ], [14 * mm, 114 * mm, 32 * mm, 18 * mm])

    p3_tbl = _part_tbl([
        ["Box", "Part 3 — Financial & Tax Data (Extract from Audited FS)", "Amount (HK$)", "WP Ref"],
        ["3.1", "Gross income / Turnover (per Income Statement)", _fmt(turnover, 0), "A4-1"],
        ["3.2", "Cost of goods sold / Cost of sales", _fmt(pl["purchases_2026"], 0), "A4-1"],
        ["3.3", "Gross profit", _fmt(pl["gross_profit_2026"], 0), "A4-1"],
        ["3.4", "Interest income (exempt under Cap. 112AB)", _fmt(comp["q_expenses"]["bank_interest_2026"], 0), "Q5"],
        ["3.5", "Net profit before tax per audited accounts", _fmt(pl["pbt_final_2026"], 0), "A4-1"],
        ["3.6", "Auditor's remuneration", _fmt(next((r["fy2026_hkd"] for r in comp["q_expenses"]["rows"] if "audit" in r["item"].lower()), 0), 0), "Q2"],
        ["3.7", "Total current assets / Total assets", _fmt(a4["ca_final_2026"], 0), "A4"],
        ["3.8", "Total liabilities (after PAJ-01 tax accrual)", _fmt(a4["cl_final_2026"], 0), "A4"],
        ["3.9", "Net assets / (Net liabilities) & Total equity", _fmt(a4["net_assets_final_2026"], 0), "A4"],
    ], [14 * mm, 114 * mm, 32 * mm, 18 * mm])

    p7_tbl = _part_tbl([
        ["Box", "Parts 4–10 — Supplementary Forms, Auditor & Compliance", "Status / Value", "Ref"],
        ["4.1", "Supplementary Form S1 (Two-Tiered Rates — Connected Entities)", "REQUIRED" if connected else "N/A (Tick No)", "B1-B4"],
        ["4.2", "Supplementary Form S15 (FSIE Specified Foreign-Sourced Income)", "N/A (None)", "A2-1"],
        ["4.3", "Supplementary Form S2 (Transfer Pricing / Non-HK Associated)", "Review RPT", "RPT"],
        ["5.1", "Is a company excluded from offshore profits claim?", "Onshore Filed", "A2-1"],
        ["7.1", "Name of Auditor (CPA Practising)", firm, "O1"],
        ["7.2", "Auditor Practising Certificate No.", pc_no, "Sign-Off"],
        ["8.1", "Prepared using HKICPA SME-FRS (Cap. 622 s.359)?", f"YES ({s359['criteria_met']}/3)", "A2-1"],
        ["9.1", "Authorized Signatory (Director / Company Secretary)", director, "O1 / L8"],
    ], [14 * mm, 114 * mm, 32 * mm, 18 * mm])

    attachments = Paragraph(
        "<b>Mandatory Submission Checklist (Gross Income &gt; HK$2,000,000):</b> "
        "[X] Signed BIR51 Return &nbsp;&nbsp; "
        "[X] Certified True Copy of Audited Financial Statements &amp; Auditor's Report &nbsp;&nbsp; "
        "[X] HK Profits Tax Computation (Schedule A2) &amp; Supporting Schedules &nbsp;&nbsp; "
        f"[{'X' if connected else ' '}] Supplementary Form S1 (if connected entity elected two-tiered rate).",
        body,
    )

    sig = Table([
        ["Signed by Director / Principal Officer:", "______________________________", "Date:", "____ / ____ / 2026"],
        ["Name & Capacity:", f"{director} (Director)", "Reviewed by CPA:", firm],
    ], colWidths=[48 * mm, 52 * mm, 26 * mm, 52 * mm])
    sig.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 7.8), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"), ("TOPPADDING", (0, 0), (-1, -1), 6)]))

    story: list[Any] = [
        warn, Spacer(1, 3 * mm), hdr, Spacer(1, 3 * mm), id_tbl,
        Paragraph("PART 1 — STATEMENT OF ASSESSABLE PROFITS / ADJUSTED LOSS", h2), p1_tbl,
        Paragraph("PART 3 — FINANCIAL & TAX DATA (FOR IRD iXBRL / eTAX)", h2), p3_tbl,
        Paragraph("PARTS 4–10 — SUPPLEMENTARY FORMS & AUDITOR PARTICULARS", h2), p7_tbl,
        Spacer(1, 4 * mm), attachments, Spacer(1, 6 * mm), sig,
    ]
    doc.build(story)
    return buf.getvalue()
