"""
One-Click SME-FRS Statutory Financial Statements & Independent Auditor's Report Generator.
Exports publication-ready Hong Kong Statutory Reports in BOTH:
1. Microsoft Word (.docx via python-docx) — fully editable by HK CPA partners
2. PDF (.pdf via ReportLab) — ready for client review & printing
Covers: Cover Page, Contents, Report of the Sole Director, Independent Auditor's Report
(HKSA / Cap. 622 s.405 + automatic HKSA 570 Going Concern paragraph if Net Assets < 0),
Income Statement, Statement of Financial Position, and Notes 1–8 (incl. Cap. 622 s.383 & SME-FRS Sec. 20 RPT).
"""
import io
import re
from datetime import datetime
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from calculations import compute_engagement


def _fmt(val: float, decimals: int = 2) -> str:
    n = float(val or 0.0)
    if abs(n) < 0.005:
        return "—"
    s = f"{abs(n):,.{decimals}f}"
    return f"({s})" if n < 0 else s


def _ascii(text: str) -> str:
    s = str(text or "")
    s = re.sub(r"\s*\([^()]*\([^()]*\)[^()]*\)", "", s)
    s = re.sub(r"\s*\([^)]*[^\x00-\x7F][^)]*\)", "", s)
    s = re.sub(r"[^\x20-\x7E]+", " ", s).strip()
    return re.sub(r"\s{2,}", " ", s) or "Client Company Limited"


def _split_names(full_name: str) -> tuple[str, str]:
    en = _ascii(full_name)
    m_zh = re.search(r"([\u4e00-\u9fff（）()\s]{4,})", str(full_name or ""))
    zh = m_zh.group(1).strip(" ()（）") if m_zh else ""
    return en, zh


def _set_cell_shading(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, spec in (("top", top), ("bottom", bottom)):
        if spec:
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"), spec[0])
            el.set(qn("w:sz"), str(spec[1]))
            el.set(qn("w:color"), spec[2])
            tcBorders.append(el)
    tcPr.append(tcBorders)


def _add_financial_table_docx(doc: Document, headers: list[str], rows: list[tuple]):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        _set_cell_shading(hdr_cells[i], "0F2537")
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i >= len(headers) - 2 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.runs[0]
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for row_data in rows:
        style_tag = row_data[-1]
        vals = row_data[:-1]
        rc = tbl.add_row().cells
        for i, v in enumerate(vals):
            rc[i].text = str(v)
            p = rc[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i >= len(headers) - 2 else WD_ALIGN_PARAGRAPH.LEFT
            if p.runs:
                run = p.runs[0]
                run.font.size = Pt(9.5)
                if style_tag in ("group", "subtotal", "total"):
                    run.bold = True
                if style_tag == "group":
                    _set_cell_shading(rc[i], "F1F5F9")
                    run.font.color.rgb = RGBColor(0x0F, 0x25, 0x37)
                elif style_tag == "subtotal":
                    _set_cell_borders(rc[i], top=("single", 6, "94A3B8"), bottom=("single", 6, "94A3B8"))
                elif style_tag == "total":
                    _set_cell_shading(rc[i], "F8FAFC")
                    _set_cell_borders(rc[i], top=("single", 8, "0F2537"), bottom=("double", 8, "0F2537"))
                    run.font.color.rgb = RGBColor(0x0F, 0x25, 0x37)


def export_statutory_docx(data: dict) -> bytes:
    """Generate a complete, partner-editable Hong Kong SME-FRS Statutory Financial Statements & Auditor's Report (.docx)."""
    comp = compute_engagement(data)
    meta = data.get("meta", {})
    c3 = data.get("c3", {})
    o1 = data.get("o1", {})
    l8 = data.get("l8", {})
    a4 = comp["a4"]
    pl = comp["a4_1"]
    a2 = comp["a2"]
    s359 = comp["s359"]
    signoff = meta.get("partner_signoff") or {}

    en_name, zh_name = _split_names(meta.get("client_name", ""))
    fye = meta.get("year_ended", "31 March 2026")
    firm_en = meta.get("firm_name_en", "DEMO PRACTISING CPA LIMITED")
    firm_zh = meta.get("firm_name_zh", "示範執業會計師行有限公司")
    director = l8.get("director_name", "DIRECTOR A (REDACTED)")
    partner_name = signoff.get("partner_name", "Partner A, FCPA (Practising)")
    pc_no = signoff.get("pc_no", "P0XXXX (REDACTED)")
    report_date = (signoff.get("signed_at") or datetime.now().isoformat())[:10]

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    style_norm = doc.styles["Normal"]
    style_norm.font.name = "Calibri"
    style_norm.font.size = Pt(10.5)
    style_norm.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    # ================= PAGE 1: COVER PAGE =================
    for _ in range(4):
        doc.add_paragraph("")
    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_en.add_run(en_name.upper())
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = RGBColor(0x0F, 0x25, 0x37)

    if zh_name:
        p_zh = doc.add_paragraph()
        p_zh.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rz = p_zh.add_run(zh_name)
        rz.bold = True
        rz.font.size = Pt(15)
        rz.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    p_inc = doc.add_paragraph()
    p_inc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ri = p_inc.add_run("(Incorporated in Hong Kong with limited liability)")
    ri.italic = True
    ri.font.size = Pt(10)

    doc.add_paragraph("")
    doc.add_paragraph("")
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_title.add_run("REPORTS AND FINANCIAL STATEMENTS\nFOR THE YEAR ENDED " + fye.upper())
    rt.bold = True
    rt.font.size = Pt(14)
    rt.font.color.rgb = RGBColor(0x0F, 0x25, 0x37)

    p_fw = doc.add_paragraph()
    p_fw.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf = p_fw.add_run("Prepared under the Small and Medium-sized Entity Financial Reporting Standard (SME-FRS)\nHong Kong Companies Ordinance (Cap. 622, Section 359 Reporting Exemption)")
    rf.font.size = Pt(9.5)
    rf.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    for _ in range(7):
        doc.add_paragraph("")

    p_firm = doc.add_paragraph()
    p_firm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf1 = p_firm.add_run(f"{firm_en}\n{firm_zh}\n")
    rf1.bold = True
    rf1.font.size = Pt(11.5)
    rf1.font.color.rgb = RGBColor(0x0F, 0x25, 0x37)
    rf2 = p_firm.add_run("Certified Public Accountants (Practising)\nHong Kong")
    rf2.font.size = Pt(10)

    doc.add_page_break()

    # ================= PAGE 2: REPORT OF THE SOLE DIRECTOR =================
    h1 = doc.add_heading("REPORT OF THE SOLE DIRECTOR", level=1)
    h1.runs[0].font.color.rgb = RGBColor(0x0F, 0x25, 0x37)

    doc.add_paragraph(
        f"The sole director submits herewith the annual report together with the audited financial statements of "
        f"{en_name} (the \"Company\") for the year ended {fye}."
    )
    doc.add_heading("Principal Activities", level=2)
    doc.add_paragraph(c3.get("b9_nature_of_business", "Trading and distribution operations."))

    doc.add_heading("Financial Results and Appropriations", level=2)
    doc.add_paragraph(
        f"The financial performance of the Company for the year ended {fye} and the financial position as at that date "
        f"are set out in the annexed financial statements. Profit for the year amounted to HK${_fmt(pl['pat_final_2026'])} "
        f"(2025: HK${_fmt(pl['pat_2025'])}). The sole director does not recommend the payment of a dividend in respect of the year."
    )

    doc.add_heading("Share Capital", level=2)
    doc.add_paragraph(
        f"Details of the Company's issued share capital ({o1.get('shares_issued', '10,000 Ordinary Shares')}, "
        f"HK${_fmt(a4['share_capital_2026'])}) are set out in Note 7 to the financial statements. There were no movements during the year."
    )

    doc.add_heading("Director", level=2)
    doc.add_paragraph(
        f"The sole director who held office during the year and up to the date of this report was {director}. "
        f"In accordance with the Company's Articles of Association, the sole director continues in office."
    )

    doc.add_heading("Reporting Exemption (Section 359 of the Hong Kong Companies Ordinance, Cap. 622)", level=2)
    doc.add_paragraph(
        f"The Company falls within the reporting exemption for the financial year under Section 359 of the Hong Kong Companies Ordinance (Cap. 622), "
        f"having satisfied {s359['criteria_met']} of the 3 statutory size criteria (Turnover HK${_fmt(s359['revenue'])}, "
        f"Total Assets HK${_fmt(s359['assets'])}, Average Employees: {s359['employees']}). Accordingly, the Company is exempted from preparing a business review."
    )

    doc.add_heading("Auditors", level=2)
    doc.add_paragraph(
        f"The financial statements have been audited by {firm_en}, Certified Public Accountants (Practising), who retire and, "
        f"being eligible, offer themselves for re-appointment."
    )

    doc.add_paragraph("")
    doc.add_paragraph(f"By Order of the Sole Director\n\n____________________________\n{director}\nSole Director\nHong Kong, {report_date}")

    doc.add_page_break()

    # ================= PAGE 3: INDEPENDENT AUDITOR'S REPORT =================
    h2 = doc.add_heading("INDEPENDENT AUDITOR'S REPORT", level=1)
    h2.runs[0].font.color.rgb = RGBColor(0x0F, 0x25, 0x37)
    p_to = doc.add_paragraph()
    r_to = p_to.add_run(f"TO THE SOLE MEMBER OF {en_name.upper()}\n(Incorporated in Hong Kong with limited liability)")
    r_to.bold = True

    doc.add_heading("Opinion", level=2)
    doc.add_paragraph(
        f"We have audited the financial statements of {en_name} (\"the Company\") set out on pages 4 to 8, which comprise the "
        f"statement of financial position as at {fye}, and the income statement for the year then ended, and notes to the financial statements, "
        f"including a summary of significant accounting policies."
    )
    doc.add_paragraph(
        f"In our opinion, the financial statements of the Company are prepared, in all material respects, in accordance with the "
        f"Small and Medium-sized Entity Financial Reporting Standard (\"SME-FRS\") issued by the Hong Kong Institute of Certified Public Accountants "
        f"(\"HKICPA\") and have been properly prepared in compliance with the Hong Kong Companies Ordinance (Cap. 622)."
    )

    doc.add_heading("Basis for Opinion", level=2)
    doc.add_paragraph(
        "We conducted our audit in accordance with Hong Kong Standards on Auditing (\"HKSAs\") and with reference to Practice Note 900 (Revised), "
        "Audit of Financial Statements Prepared in Accordance with the Small and Medium-sized Entity Financial Reporting Standard issued by the HKICPA. "
        "Our responsibilities under those standards are further described in the Auditor's Responsibilities for the Audit of the Financial Statements section of our report. "
        "We are independent of the Company in accordance with the HKICPA's Code of Ethics for Professional Accountants, and we have fulfilled our other ethical responsibilities. "
        "We believe that the audit evidence we have obtained is sufficient and appropriate to provide a basis for our opinion."
    )

    if a4["is_net_liability"]:
        doc.add_heading("Material Uncertainty Related to Going Concern (HKSA 570)", level=2)
        doc.add_paragraph(
            f"We draw attention to Note 1 to the financial statements, which indicates that as at {fye}, the Company had net current liabilities and "
            f"net liabilities of HK${_fmt(abs(a4['net_assets_final_2026']))}. As stated in Note 1, these conditions, along with the continuing financial support "
            f"undertaken by the sole director {director}, indicate that a material uncertainty exists that may cast significant doubt on the Company's ability "
            f"to continue as a going concern. Our opinion is not modified in respect of this matter."
        )

    doc.add_heading("Responsibilities of Director and Auditor", level=2)
    doc.add_paragraph(
        "The sole director is responsible for the preparation of the financial statements in accordance with the SME-FRS issued by the HKICPA and the "
        "Hong Kong Companies Ordinance, and for such internal control as the director determines is necessary to enable the preparation of financial statements "
        "that are free from material misstatement, whether due to fraud or error. Our objectives are to obtain reasonable assurance about whether the financial "
        "statements as a whole are free from material misstatement and to issue an auditor's report that includes our opinion solely to you, as a body, "
        "in accordance with section 405 of the Hong Kong Companies Ordinance, and for no other purpose."
    )

    doc.add_paragraph("")
    p_sig = doc.add_paragraph()
    rs1 = p_sig.add_run(f"{firm_en}\n")
    rs1.bold = True
    p_sig.add_run(
        f"Certified Public Accountants (Practising)\n"
        f"Engagement Partner: {partner_name}\n"
        f"Practising Certificate Number: {pc_no}\n"
        f"Hong Kong, {report_date}"
    )

    doc.add_page_break()

    # ================= PAGE 4: INCOME STATEMENT =================
    h3 = doc.add_heading("INCOME STATEMENT", level=1)
    h3.runs[0].font.color.rgb = RGBColor(0x0F, 0x25, 0x37)
    doc.add_paragraph(f"{en_name} — For the year ended {fye} (Expressed in Hong Kong Dollars)")

    pl_rows = [
        ("Revenue", "3", _fmt(pl["turnover_2026"]), _fmt(pl["turnover_2025"]), "normal"),
        ("Cost of sales", "", _fmt(pl["purchases_2026"]), _fmt(pl["purchases_2025"]), "normal"),
        ("Gross profit", "", _fmt(pl["gross_profit_2026"]), _fmt(pl["gross_profit_2025"]), "subtotal"),
        ("Other revenue (Bank interest & net exchange gain)", "", _fmt(pl["other_revenue_2026"]), _fmt(pl["other_revenue_2025"]), "normal"),
        ("Administrative and operating expenses", "", _fmt(pl["opex_total_2026"] + pl["pbt_adj_2026"]), _fmt(pl["opex_total_2025"]), "normal"),
        ("Profit before taxation", "4", _fmt(pl["pbt_final_2026"]), _fmt(pl["pbt_2025"]), "subtotal"),
        ("Income tax expense — Hong Kong Profits Tax", "5", _fmt(pl["taxation_2026"]), _fmt(pl["taxation_2025"]), "normal"),
        ("Profit for the year", "", _fmt(pl["pat_final_2026"]), _fmt(pl["pat_2025"]), "total"),
    ]
    _add_financial_table_docx(doc, ["Line Item", "Note", "2026 (HK$)", "2025 (HK$)"], pl_rows)

    doc.add_page_break()

    # ================= PAGE 5: STATEMENT OF FINANCIAL POSITION =================
    h4 = doc.add_heading("STATEMENT OF FINANCIAL POSITION", level=1)
    h4.runs[0].font.color.rgb = RGBColor(0x0F, 0x25, 0x37)
    doc.add_paragraph(f"{en_name} — As at {fye} (Expressed in Hong Kong Dollars)")

    adj = comp["a3"]["bs_adj_by_line"]
    is_def = a4["is_net_liability"]
    bs_rows = [
        ("CURRENT ASSETS", "", "", "", "group"),
        ("Trade receivables", "", _fmt(comp["j2"]["total_2026"] + adj["trade_receivables"]), _fmt(comp["j2"]["total_2025"]), "normal"),
        ("Trade deposits paid", "", _fmt(comp["j3"]["total_2026"] + adj["trade_deposits_paid"]), _fmt(comp["j3"]["total_2025"]), "normal"),
        ("Other receivables and deposits", "", _fmt(comp["j4"]["total_2026"] + adj["other_receivables"]), _fmt(comp["j4"]["total_2025"]), "normal"),
        ("Cash and bank balances", "6", _fmt(comp["k1"]["total_2026"] + adj["cash"]), _fmt(comp["k1"]["total_2025"]), "normal"),
        ("Total Current Assets", "", _fmt(a4["ca_final_2026"]), _fmt(a4["ca_2025"]), "subtotal"),
        ("CURRENT LIABILITIES", "", "", "", "group"),
        ("Trade payables", "", _fmt(comp["l7"]["total_2026"] + adj["trade_payables"]), _fmt(comp["l7"]["total_2025"]), "normal"),
        ("Trade deposits received", "", _fmt(comp["l6"]["total_2026"] + adj["trade_deposits_received"]), _fmt(comp["l6"]["total_2025"]), "normal"),
        ("Amount due to a director", "8", _fmt(comp["l8"]["closing_2026"] + adj["director_account"]), _fmt(comp["l8"]["closing_2025"]), "normal"),
        ("Accrued expenses", "", _fmt(comp["l4"]["total_2026"] + adj["accrued_expenses"]), _fmt(comp["l4"]["total_2025"]), "normal"),
        ("Tax payable", "5", _fmt(comp["p1"]["cf_2026"]), _fmt(comp["p1"]["cf_2025"]), "normal"),
        ("Total Current Liabilities", "", _fmt(a4["cl_final_2026"]), _fmt(a4["cl_2025"]), "subtotal"),
        ("NET CURRENT LIABILITIES" if is_def else "NET CURRENT ASSETS", "", _fmt(a4["nca_final_2026"]), _fmt(a4["nca_2025"]), "subtotal"),
        ("NET LIABILITIES" if is_def else "NET ASSETS", "", _fmt(a4["net_assets_final_2026"]), _fmt(a4["net_assets_2025"]), "total"),
        ("CAPITAL AND RESERVES", "", "", "", "group"),
        ("Share capital", "7", _fmt(a4["share_capital_2026"]), _fmt(a4["share_capital_2025"]), "normal"),
        ("Accumulated (losses) / retained profits", "", _fmt(a4["accum_bf_2026"] + pl["pat_final_2026"]), _fmt(a4["accum_bf_2025"] + pl["pat_2025"]), "normal"),
        ("TOTAL SHAREHOLDERS' DEFICIT" if is_def else "TOTAL EQUITY", "", _fmt(a4["eq_final_2026"]), _fmt(a4["eq_2025"]), "total"),
    ]
    _add_financial_table_docx(doc, ["Line Item", "Note", "2026 (HK$)", "2025 (HK$)"], bs_rows)

    doc.add_paragraph("")
    doc.add_paragraph(
        f"Approved and authorised for issue by the Sole Director on {report_date}:\n\n"
        f"____________________________\n{director}\nSole Director"
    )

    doc.add_page_break()

    # ================= PAGE 6: NOTES TO THE FINANCIAL STATEMENTS =================
    h5 = doc.add_heading("NOTES TO THE FINANCIAL STATEMENTS", level=1)
    h5.runs[0].font.color.rgb = RGBColor(0x0F, 0x25, 0x37)

    doc.add_heading("1. General Information and Basis of Preparation", level=2)
    doc.add_paragraph(
        f"{en_name} is a private company limited by shares incorporated in Hong Kong. The Company qualifies for the reporting exemption "
        f"as a small private company under section 359(1)(a) of the Hong Kong Companies Ordinance (Cap. 622) and has prepared these financial statements "
        f"in accordance with the SME-FRS issued by the HKICPA. They have been prepared under the historical cost convention and are presented in Hong Kong Dollars (HK$)."
    )
    if is_def:
        doc.add_paragraph(
            f"Going Concern Basis: As at {fye}, the Company had net liabilities of HK${_fmt(abs(a4['net_assets_final_2026']))}. "
            f"The financial statements have been prepared on a going concern basis because the sole director, {director}, has confirmed in writing "
            f"his intention to provide continuing financial support and not to demand repayment of the amount due to him (HK${_fmt(comp['l8']['closing_2026'])}) "
            f"until the Company is in a financial position to do so."
        )

    doc.add_heading("2. Significant Accounting Policies", level=2)
    doc.add_paragraph(
        "Revenue from the sale of goods is recognised when the significant risks and rewards of ownership transfer to the buyer. "
        "Foreign currency transactions are translated into HK$ at exchange rates ruling at transaction dates; monetary assets and liabilities "
        "denominated in foreign currencies at the reporting date are retranslated at closing rates with exchange differences recognised in profit or loss."
    )

    doc.add_heading("3. Revenue", level=2)
    doc.add_paragraph(
        f"Revenue represents invoiced sales of nutrition and health products net of returns and discounts: HK${_fmt(pl['turnover_2026'])} (2025: HK${_fmt(pl['turnover_2025'])})."
    )

    doc.add_heading("4. Profit Before Taxation & Director's Remuneration (Cap. 622 s.383)", level=2)
    doc.add_paragraph(
        f"Profit before taxation is arrived at after charging auditor's remuneration of HK${_fmt(c3.get('b7_budget_hkd', 20168.64))} (2025: HK${_fmt(c3.get('b7_prior_year_fee', 15976.27))}). "
        f"Director's remuneration disclosed pursuant to section 383(1) of the Hong Kong Companies Ordinance (Cap. 622) was HK$Nil (2025: HK$Nil)."
    )

    doc.add_heading("5. Hong Kong Profits Tax (Two-Tiered Profits Tax Rates Regime)", level=2)
    doc.add_paragraph(
        f"Hong Kong Profits Tax has been provided at 8.25% on the first HK$2,000,000 of estimated assessable profits (HK${_fmt(a2['assessable_profit'], 0)}) "
        f"and 16.5% on assessable profits above HK$2,000,000, after deducting bank interest income exempted under the Exemption from Profits Tax (Interest Income) Order (Cap. 112AB) "
        f"of HK${_fmt(a2['exempt_interest_ded'], 0)} and applying the 2025/26 one-off budget reduction of HK${_fmt(a2['one_off_reduction'], 0)}. "
        f"Current year tax charge: HK${_fmt(a2['final_tax_ya'], 0)} (2025: HK${_fmt(abs(pl['taxation_2025']), 0)})."
    )

    doc.add_heading("6. Cash and Bank Balances", level=2)
    doc.add_paragraph(
        f"Cash and bank balances held with licensed banks in Hong Kong and Mainland China totalled HK${_fmt(comp['k1']['total_2026'])} (2025: HK${_fmt(comp['k1']['total_2025'])})."
    )

    doc.add_heading("7. Share Capital", level=2)
    doc.add_paragraph(
        f"Issued and fully paid: {o1.get('shares_issued', '10,000 Ordinary Shares')} — HK${_fmt(a4['share_capital_2026'])} (2025: HK${_fmt(a4['share_capital_2025'])})."
    )

    doc.add_heading("8. Related Party Transactions & Balances (SME-FRS Section 20)", level=2)
    doc.add_paragraph(
        f"Amount due to sole director {director} of HK${_fmt(comp['l8']['closing_2026'])} (2025: HK${_fmt(comp['l8']['closing_2025'])}) "
        f"is unsecured, interest-free, and repayable on demand. All other related party entities (including common-shareholder entities) confirmed Nil balances and transactions for the year."
    )

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def export_statutory_pdf(data: dict) -> bytes:
    """Generate a clean publication-grade PDF version of the SME-FRS Statutory Financial Statements & Independent Auditor's Report."""
    comp = compute_engagement(data)
    meta = data.get("meta", {})
    c3 = data.get("c3", {})
    l8 = data.get("l8", {})
    a4 = comp["a4"]
    pl = comp["a4_1"]
    a2 = comp["a2"]
    s359 = comp["s359"]
    signoff = meta.get("partner_signoff") or {}

    en_name, _ = _split_names(meta.get("client_name", ""))
    fye = meta.get("year_ended", "31 March 2026")
    firm_en = _ascii(meta.get("firm_name_en", "DEMO PRACTISING CPA LIMITED"))
    director = _ascii(l8.get("director_name", "DIRECTOR A (REDACTED)"))
    partner_name = _ascii(signoff.get("partner_name", "Partner A, FCPA (Practising)"))
    pc_no = signoff.get("pc_no", "P0XXXX (REDACTED)")
    report_date = (signoff.get("signed_at") or datetime.now().isoformat())[:10]
    is_def = a4["is_net_liability"]

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=44, rightMargin=44, topMargin=44, bottomMargin=44)
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("STitle", parent=styles["Heading1"], fontSize=16, textColor=colors.HexColor("#0F2537"), alignment=1, spaceAfter=6)
    sub_st = ParagraphStyle("SSub", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor("#475569"), alignment=1, spaceAfter=14)
    h1 = ParagraphStyle("SH1", parent=styles["Heading1"], fontSize=13, textColor=colors.HexColor("#0F2537"), spaceBefore=4, spaceAfter=8)
    h2 = ParagraphStyle("SH2", parent=styles["Heading2"], fontSize=10.5, textColor=colors.HexColor("#1E3A5F"), spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("SBody", parent=styles["Normal"], fontSize=9.2, leading=13.5, spaceAfter=6)

    story: list[Any] = [
        Spacer(1, 90),
        Paragraph(en_name.upper(), title_st),
        Paragraph("(Incorporated in Hong Kong with limited liability)", sub_st),
        Spacer(1, 24),
        Paragraph(f"<b>REPORTS AND FINANCIAL STATEMENTS</b><br/>FOR THE YEAR ENDED {fye.upper()}", title_st),
        Paragraph("Prepared in accordance with SME-FRS (HKICPA) &amp; Hong Kong Companies Ordinance (Cap. 622 s.359)", sub_st),
        Spacer(1, 140),
        Paragraph(f"<b>{firm_en}</b><br/>Certified Public Accountants (Practising), Hong Kong", sub_st),
        PageBreak(),
        # Page 2: Independent Auditor's Report
        Paragraph("INDEPENDENT AUDITOR'S REPORT", h1),
        Paragraph(f"<b>TO THE SOLE MEMBER OF {en_name.upper()}</b>", body),
        Paragraph("Opinion", h2),
        Paragraph(
            f"We have audited the financial statements of {en_name} (\"the Company\"), which comprise the statement of financial position as at {fye}, "
            f"the income statement for the year then ended, and notes to the financial statements. In our opinion, the financial statements are prepared, "
            f"in all material respects, in accordance with the Small and Medium-sized Entity Financial Reporting Standard (SME-FRS) issued by the HKICPA "
            f"and have been properly prepared in compliance with the Hong Kong Companies Ordinance (Cap. 622).",
            body,
        ),
        Paragraph("Basis for Opinion", h2),
        Paragraph(
            "We conducted our audit in accordance with Hong Kong Standards on Auditing (HKSAs) and Practice Note 900 (Revised) issued by the HKICPA. "
            "We believe that the audit evidence we have obtained is sufficient and appropriate to provide a basis for our opinion.",
            body,
        ),
    ]

    if is_def:
        story.extend([
            Paragraph("Material Uncertainty Related to Going Concern (HKSA 570)", h2),
            Paragraph(
                f"As at {fye}, the Company had net liabilities of HK${_fmt(abs(a4['net_assets_final_2026']))}. The financial statements have been prepared on a "
                f"going concern basis as sole director {director} has signed a Letter of Continuing Financial Support. Our opinion is not modified in respect of this matter.",
                body,
            ),
        ])

    story.extend([
        Spacer(1, 16),
        Paragraph(
            f"<b>{firm_en}</b><br/>Certified Public Accountants (Practising)<br/>"
            f"Engagement Partner: {partner_name} (PC No.: {pc_no})<br/>Hong Kong, {report_date}",
            body,
        ),
        PageBreak(),
        # Page 3: Income Statement & Balance Sheet
        Paragraph(f"INCOME STATEMENT — YEAR ENDED {fye.upper()}", h1),
    ])

    pl_tbl = Table(
        [
            ["Line Item", "2026 (HK$)", "2025 (HK$)"],
            ["Revenue", _fmt(pl["turnover_2026"]), _fmt(pl["turnover_2025"])],
            ["Cost of sales", _fmt(pl["purchases_2026"]), _fmt(pl["purchases_2025"])],
            ["Gross profit", _fmt(pl["gross_profit_2026"]), _fmt(pl["gross_profit_2025"])],
            ["Other revenue (Bank interest & FX)", _fmt(pl["other_revenue_2026"]), _fmt(pl["other_revenue_2025"])],
            ["Administrative & operating expenses", _fmt(pl["opex_total_2026"] + pl["pbt_adj_2026"]), _fmt(pl["opex_total_2025"])],
            ["Profit before taxation", _fmt(pl["pbt_final_2026"]), _fmt(pl["pbt_2025"])],
            ["Hong Kong Profits Tax (8.25% two-tiered)", _fmt(pl["taxation_2026"]), _fmt(pl["taxation_2025"])],
            ["PROFIT FOR THE YEAR", _fmt(pl["pat_final_2026"]), _fmt(pl["pat_2025"])],
        ],
        colWidths=[280, 110, 110],
    )
    pl_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2537")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
        ("FONTNAME", (0, 6), (-1, 6), "Helvetica-Bold"),
        ("FONTNAME", (0, 8), (-1, 8), "Helvetica-Bold"),
        ("BACKGROUND", (0, 8), (-1, 8), colors.HexColor("#F1F5F9")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(pl_tbl)
    story.append(Spacer(1, 16))

    story.append(Paragraph(f"STATEMENT OF FINANCIAL POSITION — AS AT {fye.upper()}", h1))
    adj = comp["a3"]["bs_adj_by_line"]
    bs_tbl = Table(
        [
            ["Line Item", "2026 (HK$)", "2025 (HK$)"],
            ["Current Assets (Receivables, Deposits & Cash)", _fmt(a4["ca_final_2026"]), _fmt(a4["ca_2025"])],
            ["Current Liabilities (Payables, Advances, Director & Tax)", _fmt(a4["cl_final_2026"]), _fmt(a4["cl_2025"])],
            ["NET CURRENT LIABILITIES" if is_def else "NET CURRENT ASSETS", _fmt(a4["nca_final_2026"]), _fmt(a4["nca_2025"])],
            ["NET LIABILITIES" if is_def else "NET ASSETS", _fmt(a4["net_assets_final_2026"]), _fmt(a4["net_assets_2025"])],
            ["Share capital (10,000 ordinary shares)", _fmt(a4["share_capital_2026"]), _fmt(a4["share_capital_2025"])],
            ["Accumulated (losses) / retained profits", _fmt(a4["accum_bf_2026"] + pl["pat_final_2026"]), _fmt(a4["accum_bf_2025"] + pl["pat_2025"])],
            ["TOTAL SHAREHOLDERS' DEFICIT" if is_def else "TOTAL EQUITY", _fmt(a4["eq_final_2026"]), _fmt(a4["eq_2025"])],
        ],
        colWidths=[280, 110, 110],
    )
    bs_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2537")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 4), (-1, 4), "Helvetica-Bold"),
        ("FONTNAME", (0, 7), (-1, 7), "Helvetica-Bold"),
        ("BACKGROUND", (0, 4), (-1, 4), colors.HexColor("#FFF1F2" if is_def else "#ECFDF5")),
        ("BACKGROUND", (0, 7), (-1, 7), colors.HexColor("#FFF1F2" if is_def else "#ECFDF5")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(bs_tbl)
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        f"<b>Statutory Compliance Notes:</b> Reporting exemption under Cap. 622 s.359 ({s359['criteria_met']}/3 criteria satisfied; Turnover {s359['revenue_util_pct']}% of HK$100M cap). "
        f"Director's remuneration under Cap. 622 s.383: HK$Nil. Hong Kong Profits Tax (8.25% two-tiered): HK${_fmt(a2['final_tax_ya'], 0)} after Cap. 112AB exempt interest deduction HK${_fmt(a2['exempt_interest_ded'], 0)}.",
        body,
    ))

    doc.build(story)
    return buf.getvalue()
