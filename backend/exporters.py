"""Export complete AI-APM Working Paper Binder to Excel (.xlsx with live formulas) and Partner QC PDF."""
import io
from datetime import datetime
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from calculations import compute_engagement
from qc_engine import run_partner_qc

NAVY = "0F2537"
SLATE_HDR = "1E3A5F"
LIGHT_BG = "F1F5F9"
ACCENT_BG = "ECFDF5"
RED_BG = "FFF1F2"
NUM_FMT = '#,##0.00;(#,##0.00);"-"'
INT_FMT = '#,##0;(#,##0);"-"'
PCT_FMT = "0.00%"


def _style_header(ws, meta: dict, wp_index: str, subject: str, max_col: int = 8):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws["A1"] = f"{meta.get('firm_name_en', 'DEMO PRACTISING CPA LIMITED')}  |  {meta.get('firm_name_zh', '示範執業會計師行有限公司')}"
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 24

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    ws["A2"] = meta.get("firm_subtitle", "Certified Public Accountants (Practising), Hong Kong — AI-APM Working Paper")
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="E2E8F0")
    ws["A2"].fill = PatternFill("solid", fgColor=SLATE_HDR)
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 18

    right_lbl = max(4, max_col - 2)
    right_val = right_lbl + 1
    rows_meta = [
        ("Client Name:", meta.get("client_name", ""), "WP Index:", wp_index),
        ("IRD File No.:", meta.get("ird_file_no", ""), "Prepared by:", f"{meta.get('prepared_by', '')} ({meta.get('prepared_date', '')})"),
        ("Year Ended:", meta.get("year_ended", ""), "Reviewed by:", meta.get("reviewed_by", "") or "Pending"),
        ("Subject:", subject, "Status:", meta.get("status", "")),
    ]
    for idx, (l1, v1, l2, v2) in enumerate(rows_meta, start=4):
        ws.cell(idx, 1, l1).font = Font(bold=True, size=9.5, color="334155")
        ws.cell(idx, 2, v1).font = Font(bold=(idx == 4), size=9.5, color="0F172A")
        ws.cell(idx, right_lbl, l2).font = Font(bold=True, size=9.5, color="334155")
        ws.cell(idx, right_val, v2).font = Font(bold=True, size=9.5, color="0F766E" if "Verified" in str(v2) else "0F2537")


def _style_table_header(ws, row_idx: int, headers: list[str]):
    thin = Side(border_style="thin", color="CBD5E1")
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row_idx, c_idx, h)
        cell.font = Font(bold=True, size=9.5, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=SLATE_HDR)
        cell.alignment = Alignment(horizontal="center" if c_idx > 1 else "left", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    ws.row_dimensions[row_idx].height = 22


def _autofit(ws):
    for col in ws.columns:
        max_len = 10
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row in (1, 2):
                continue
            v = str(cell.value or "")
            if v.startswith("="):
                v = "12,345,678.90"
            max_len = max(max_len, min(len(v) + 3, 48))
        ws.column_dimensions[col_letter].width = max_len


def export_excel_binder(data: dict) -> bytes:
    """Build a multi-sheet Golden Master Excel workbook with live formulas and accounting formatting."""
    comp = compute_engagement(data)
    qc = run_partner_qc(data)
    meta = data.get("meta", {})
    hdr_map = data.get("header_indices", {})

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    thin = Side(border_style="thin", color="CBD5E1")
    double_b = Side(border_style="double", color="0F2537")
    box_border = Border(top=thin, bottom=thin, left=thin, right=thin)
    total_border = Border(top=thin, bottom=double_b, left=thin, right=thin)

    # 1. Partner_QC_Index
    ws_idx = wb.create_sheet("Partner_QC_Index")
    _style_header(ws_idx, meta, "INDEX & QC", "Audit Program Management (APM) Index & Partner QC Gatekeeper", 6)
    _style_table_header(ws_idx, 9, ["Index", "Schedule Title", "FY2026 Key Balance (HK$)", "Audit Workdone Summary", "Preparer", "Partner QC"])
    index_rows = [
        ("C3", "Audit Planning Memorandum", f"Budget: HK${data['c3']['b7_budget_hkd']:,.2f}", data["c3"]["b9_nature_of_business"][:70]),
        ("C8", "Audit Materiality Assessment", comp["c8"]["overall_materiality"], f"{data['c8']['turnover_pct']}% Primary Benchmark"),
        ("A4", "Adjusted Balance Sheet (Lead)", comp["a4"]["net_assets_final_2026"], "Assets - Liabilities = Equity verified"),
        ("A4-1", "Adjusted Profit & Loss (Lead)", comp["a4_1"]["pat_final_2026"], f"GP Margin {comp['a4_1']['gp_margin_2026']:.2f}%"),
        ("A3", "Audit Adjustments Journal", comp["a3"]["total_debit"], f"{len(comp['a3']['entries'])} PAJ entry(ies)"),
        ("A2", "HK Profits Tax Computation", comp["a2"]["final_tax_ya"], "8.25% two-tiered logic + Cap.112AB exemption"),
        ("J2", "Trade Receivables", comp["j2"]["total_2026"], data["j2"]["workdone"][:70]),
        ("J3", "Trade Deposits Paid", comp["j3"]["total_2026"], data["j3"]["workdone"][:70]),
        ("J4", "Other Receivables & Deposits", comp["j4"]["total_2026"], data["j4"]["workdone"][:70]),
        ("K1", "Cash & Bank Balances", comp["k1"]["total_2026"], data["k1"]["workdone"][:70]),
        ("L7", "Trade Payables", comp["l7"]["total_2026"], data["l7"]["workdone"][:70]),
        ("L6", "Trade Deposits Received", comp["l6"]["total_2026"], data["l6"]["workdone"][:70]),
        ("L8", "Amount Due to a Director & Going Concern", comp["l8"]["closing_2026"], "Director confirmation & HKSA 570 Going Concern"),
        ("L4", "Accrued Expenses", comp["l4"]["total_2026"], data["l4"]["workdone"][:70]),
        ("P1", "Profits Tax Payable", comp["p1"]["cf_2026"], "B/F + Provision - IRD Tax Paid"),
        ("O1", "Share Capital & Statutory Records", comp["a4"]["share_capital_2026"], "Verified against NAR1 & BR"),
        ("RA", "Revenue & Purchases Concentration", comp["ra"]["total_turnover"], f"{len(comp['ra']['customers'])} customers / {len(comp['ra']['suppliers'])} suppliers"),
        ("RA-1", "3-Way Substantive Vouching Table", comp["ra_1"]["sales_sample_total"], f"Sales {comp['ra_1']['sales_coverage_pct']}% / Purch {comp['ra_1']['purch_coverage_pct']}%"),
        ("Q1-Q5", "Operating Expenses & FX/Interest", comp["q_expenses"]["opex_total_2026"], "Freight, professional fees, exempt bank interest"),
        ("RPT", "Related Party Transactions", len(data["rpt"]["rows"]), data["rpt"]["statutory_exemption_section"]),
    ]
    for r_i, (code, title, metric, desc) in enumerate(index_rows, start=10):
        st = "EXCEPTION" if code in qc["schedule_status"] else "PASSED"
        ws_idx.cell(r_i, 1, code).font = Font(bold=True)
        ws_idx.cell(r_i, 2, title)
        c3 = ws_idx.cell(r_i, 3, metric)
        if isinstance(metric, (int, float)):
            c3.number_format = NUM_FMT
        ws_idx.cell(r_i, 4, desc)
        ws_idx.cell(r_i, 5, meta.get("prepared_by", ""))
        c6 = ws_idx.cell(r_i, 6, st)
        c6.font = Font(bold=True, color="0F766E" if st == "PASSED" else "BE123C")
        for col_i in range(1, 7):
            ws_idx.cell(r_i, col_i).border = box_border

    # Partner QC Checks table on Index
    qc_start = 32
    ws_idx.cell(qc_start, 1, "PARTNER QC GATEKEEPER SCAN RESULTS").font = Font(bold=True, size=11, color=NAVY)
    _style_table_header(ws_idx, qc_start + 1, ["Rule ID", "Affected WPs", "Severity", "Status", "Finding / Verification", "Guardrail Policy"])
    for idx_q, chk in enumerate(qc["checks"], start=qc_start + 2):
        ws_idx.cell(idx_q, 1, chk["id"]).font = Font(bold=True)
        ws_idx.cell(idx_q, 2, ", ".join(chk["affected_wps"]))
        ws_idx.cell(idx_q, 3, chk["severity"])
        cs = ws_idx.cell(idx_q, 4, chk["status"])
        cs.font = Font(bold=True, color="0F766E" if chk["status"] == "PASSED" else "BE123C")
        ws_idx.cell(idx_q, 5, chk["message"])
        ws_idx.cell(idx_q, 6, chk["guardrail"])
        for col_i in range(1, 7):
            ws_idx.cell(idx_q, col_i).border = box_border
    _autofit(ws_idx)

    # 2. C3 Planning Memo
    ws_c3 = wb.create_sheet("C3")
    _style_header(ws_c3, meta, hdr_map.get("C3", "C3"), "Audit Planning Memorandum (HKSA 300)", 5)
    _style_table_header(ws_c3, 9, ["Section", "Planning Item", "Audit Documentation"])
    c3 = data["c3"]
    c3_items = [
        ("A1", "First Things To Do", c3["a1_first_things"]),
        ("A2", "Client Assistance", c3["a2_client_assistance"]),
        ("A3", "Client Management", c3["a3_client_management"]),
        ("A4", "Acceptance & Independence", c3["a4_independence"]),
        ("B1", "Laws & Regulations", c3["b1_laws"]),
        ("B2", "Audit Scope", c3["b2_scope"]),
        ("B3", "Audit Opinion", c3["b3_opinion"]),
        ("B4", "Accounting Framework", c3["b4_framework"]),
        ("B5", "Services Required", c3["b5_services"]),
        ("B6", "Audit Timetable", c3["b6_timetable"]),
        ("B7", "Budget & Chargeable Code", f"{c3['b7_chargeable_code']} | Budget HK${c3['b7_budget_hkd']:,.2f}"),
        ("B8", "Key Audit Focus Areas", c3["b8_focus_areas"]),
        ("B9", "Nature of Business", f"[{c3['b9_activity_status']}] {c3['b9_nature_of_business']}"),
    ]
    for r_i, (sec, lbl, txt) in enumerate(c3_items, start=10):
        ws_c3.cell(r_i, 1, sec).font = Font(bold=True)
        ws_c3.cell(r_i, 2, lbl).font = Font(bold=True)
        ws_c3.cell(r_i, 3, txt).alignment = Alignment(wrap_text=True)
    _autofit(ws_c3)

    # 3. C8 Materiality
    ws_c8 = wb.create_sheet("C8")
    _style_header(ws_c8, meta, hdr_map.get("C8", "C8"), "Audit Materiality Calculator (HKSA 320)", 6)
    _style_table_header(ws_c8, 9, ["Benchmark Basis", "Selected %", "FY2026 Base (HK$)", "Computed Materiality (HK$)", "Guardrail Check"])
    c8_rows = [
        ("Turnover (Primary)", data["c8"]["turnover_pct"] / 100.0, comp["a4_1"]["turnover_2026"], "=ROUND(B10*C10,-2)"),
        ("Gross Assets", data["c8"]["gross_assets_pct"] / 100.0, comp["a4"]["gross_assets_2026"], "=ROUND(B11*C11,-2)"),
        ("Adjusted Profit Before Taxation", data["c8"]["pbt_pct"] / 100.0, comp["a4_1"]["pbt_final_2026"], "=ROUND(B12*C12,-2)"),
    ]
    for r_i, (lbl, pct, base, form) in enumerate(c8_rows, start=10):
        ws_c8.cell(r_i, 1, lbl)
        cp = ws_c8.cell(r_i, 2, pct)
        cp.number_format = PCT_FMT
        cb = ws_c8.cell(r_i, 3, base)
        cb.number_format = NUM_FMT
        cm = ws_c8.cell(r_i, 4, form)
        cm.number_format = INT_FMT
        ws_c8.cell(r_i, 5, "EXCEEDS PBT" if comp["c8"]["mat_exceeds_pbt"] and r_i == 10 else "OK")
    ws_c8.cell(14, 1, "Overall Audit Materiality").font = Font(bold=True)
    ws_c8.cell(14, 4, comp["c8"]["overall_materiality"]).number_format = INT_FMT
    ws_c8.cell(15, 1, "Performance Materiality (75%)").font = Font(bold=True)
    ws_c8.cell(15, 4, "=ROUND(D14*0.75,-2)").number_format = INT_FMT
    ws_c8.cell(16, 1, "Clearly Trivial Threshold (5%)").font = Font(bold=True)
    ws_c8.cell(16, 4, "=ROUND(D14*0.05,-2)").number_format = INT_FMT
    _autofit(ws_c8)

    # 4. A4 Adjusted Balance Sheet
    ws_a4 = wb.create_sheet("A4")
    _style_header(ws_a4, meta, hdr_map.get("A4", "A4"), "Adjusted Balance Sheet as at " + meta.get("year_ended", ""), 8)
    _style_table_header(ws_a4, 9, ["Balance Sheet Line Item", "WP Ref", "Unadjusted T/B", "Adj Ref", "Adjustments", "Final 2026 (HK$)", "Comparative 2025", "YoY Change"])
    a4 = comp["a4"]
    adj = comp["a3"]["bs_adj_by_line"]
    bs_lines = [
        ("Plant and equipment", "", a4["ppe_2026"], "", 0, a4["ppe_2025"]),
        ("Trade receivables", "J2", comp["j2"]["total_2026"], "", adj["trade_receivables"], comp["j2"]["total_2025"]),
        ("Trade deposits paid", "J3", comp["j3"]["total_2026"], "", adj["trade_deposits_paid"], comp["j3"]["total_2025"]),
        ("Other receivables", "J4", comp["j4"]["total_2026"], "", adj["other_receivables"], comp["j4"]["total_2025"]),
        ("Cash at banks and in hand", "K1", comp["k1"]["total_2026"], "", adj["cash"], comp["k1"]["total_2025"]),
    ]
    for idx_r, (lbl, ref, u, aref, ad, c25) in enumerate(bs_lines, start=10):
        ws_a4.cell(idx_r, 1, lbl)
        ws_a4.cell(idx_r, 2, ref)
        ws_a4.cell(idx_r, 3, u).number_format = NUM_FMT
        ws_a4.cell(idx_r, 4, aref)
        ws_a4.cell(idx_r, 5, ad).number_format = NUM_FMT
        ws_a4.cell(idx_r, 6, f"=C{idx_r}+E{idx_r}").number_format = NUM_FMT
        ws_a4.cell(idx_r, 7, c25).number_format = NUM_FMT
        ws_a4.cell(idx_r, 8, f"=F{idx_r}-G{idx_r}").number_format = NUM_FMT
    ws_a4.cell(15, 1, "Total Current Assets").font = Font(bold=True)
    for col_i, col_l in [(3, "C"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws_a4.cell(15, col_i, f"=SUM({col_l}11:{col_l}14)")
        c.number_format = NUM_FMT
        c.font = Font(bold=True)
    ws_a4.cell(15, 8, "=F15-G15").number_format = NUM_FMT

    cl_lines = [
        ("Trade payables", "L7", comp["l7"]["total_2026"], "", adj["trade_payables"], comp["l7"]["total_2025"]),
        ("Trade deposits received", "L6", comp["l6"]["total_2026"], "", adj["trade_deposits_received"], comp["l6"]["total_2025"]),
        ("Amount due to a director", "L8", comp["l8"]["closing_2026"], "", adj["director_account"], comp["l8"]["closing_2025"]),
        ("Accrued expenses", "L4", comp["l4"]["total_2026"], "", adj["accrued_expenses"], comp["l4"]["total_2025"]),
        ("Tax payable / (recoverable)", "P1", comp["p1"]["unadj_2026"], "PAJ-01", adj["tax_payable"], comp["p1"]["cf_2025"]),
    ]
    for idx_r, (lbl, ref, u, aref, ad, c25) in enumerate(cl_lines, start=17):
        ws_a4.cell(idx_r, 1, lbl)
        ws_a4.cell(idx_r, 2, ref)
        ws_a4.cell(idx_r, 3, u).number_format = NUM_FMT
        ws_a4.cell(idx_r, 4, aref)
        ws_a4.cell(idx_r, 5, ad).number_format = NUM_FMT
        ws_a4.cell(idx_r, 6, f"=C{idx_r}+E{idx_r}").number_format = NUM_FMT
        ws_a4.cell(idx_r, 7, c25).number_format = NUM_FMT
        ws_a4.cell(idx_r, 8, f"=F{idx_r}-G{idx_r}").number_format = NUM_FMT
    ws_a4.cell(22, 1, "Total Current Liabilities").font = Font(bold=True)
    for col_i, col_l in [(3, "C"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws_a4.cell(22, col_i, f"=SUM({col_l}17:{col_l}21)")
        c.number_format = NUM_FMT
        c.font = Font(bold=True)
    ws_a4.cell(22, 8, "=F22-G22").number_format = NUM_FMT

    ws_a4.cell(23, 1, "NET CURRENT LIABILITIES" if a4["is_net_liability"] else "NET CURRENT ASSETS").font = Font(bold=True, color="BE123C" if a4["is_net_liability"] else NAVY)
    for col_i, col_l in [(3, "C"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws_a4.cell(23, col_i, f"={col_l}15-{col_l}22")
        c.number_format = NUM_FMT
        c.font = Font(bold=True, color="BE123C" if a4["is_net_liability"] else NAVY)
    ws_a4.cell(23, 8, "=F23-G23").number_format = NUM_FMT

    ws_a4.cell(24, 1, "TOTAL NET LIABILITIES" if a4["is_net_liability"] else "TOTAL NET ASSETS").font = Font(bold=True, color="BE123C" if a4["is_net_liability"] else NAVY)
    for col_i, col_l in [(3, "C"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws_a4.cell(24, col_i, f"={col_l}10+{col_l}23")
        c.number_format = NUM_FMT
        c.font = Font(bold=True)
        c.border = total_border
    ws_a4.cell(24, 8, "=F24-G24").number_format = NUM_FMT

    eq_lines = [
        ("Share capital", "O1", a4["share_capital_2026"], "", 0, a4["share_capital_2025"]),
        ("Accumulated losses b/f", "", a4["accum_bf_2026"], "", 0, a4["accum_bf_2025"]),
        ("Profit for the year", "A4-1", comp["a4_1"]["pat_unadj_2026"], "PAJ-01", comp["a4_1"]["pat_adj_2026"], comp["a4_1"]["pat_2025"]),
    ]
    for idx_r, (lbl, ref, u, aref, ad, c25) in enumerate(eq_lines, start=26):
        ws_a4.cell(idx_r, 1, lbl)
        ws_a4.cell(idx_r, 2, ref)
        ws_a4.cell(idx_r, 3, u).number_format = NUM_FMT
        ws_a4.cell(idx_r, 4, aref)
        ws_a4.cell(idx_r, 5, ad).number_format = NUM_FMT
        ws_a4.cell(idx_r, 6, f"=C{idx_r}+E{idx_r}").number_format = NUM_FMT
        ws_a4.cell(idx_r, 7, c25).number_format = NUM_FMT
        ws_a4.cell(idx_r, 8, f"=F{idx_r}-G{idx_r}").number_format = NUM_FMT
    ws_a4.cell(29, 1, "TOTAL SHAREHOLDERS' DEFICIT" if a4["is_net_liability"] else "TOTAL SHAREHOLDERS' EQUITY").font = Font(bold=True)
    for col_i, col_l in [(3, "C"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws_a4.cell(29, col_i, f"=SUM({col_l}26:{col_l}28)")
        c.number_format = NUM_FMT
        c.font = Font(bold=True)
        c.border = total_border
    ws_a4.cell(30, 1, "Balance Sheet Check (Must = 0.00)").font = Font(bold=True, color="0F766E")
    ws_a4.cell(30, 6, "=F24-F29").number_format = NUM_FMT
    _autofit(ws_a4)

    # 5. A4-1 Adjusted P&L
    ws_pl = wb.create_sheet("A4-1")
    _style_header(ws_pl, meta, hdr_map.get("A4-1", "A4-1"), "Adjusted Statement of Profit or Loss", 8)
    _style_table_header(ws_pl, 9, ["P&L Line Item", "WP Ref", "Unadjusted T/B", "Adj Ref", "Adjustments", "Final 2026 (HK$)", "Comparative 2025", "YoY Change"])
    pl = comp["a4_1"]
    pl_rows = [
        ("Turnover", "RA", pl["turnover_2026"], "", 0, pl["turnover_2025"]),
        ("Cost of sales — Purchases", "RA", pl["purchases_2026"], "", 0, pl["purchases_2025"]),
        ("GROSS PROFIT", "", "=C10+C11", "", "=E10+E11", "=G10+G11"),
        ("Bank interest income", "Q5", pl["bank_interest_2026"], "", 0, 0),
        ("Exchange gain, net", "Q5", pl["fx_gain_2026"], "", 0, 0),
        ("Administrative & operating expenses", "Q1-Q5", pl["opex_total_2026"], "", pl["pbt_adj_2026"], pl["opex_total_2025"]),
        ("PROFIT BEFORE TAXATION", "", "=C12+C13+C14+C15", "", "=E12+E13+E14+E15", "=G12+G13+G14+G15"),
        ("Taxation — Hong Kong Profits Tax", "A2 / A3", 0, "PAJ-01", pl["taxation_2026"], pl["taxation_2025"]),
        ("PROFIT FOR THE YEAR", "", "=C16+C17", "", "=E16+E17", "=G16+G17"),
    ]
    for idx_r, (lbl, ref, u, aref, ad, c25) in enumerate(pl_rows, start=10):
        is_tot = lbl.isupper()
        ws_pl.cell(idx_r, 1, lbl).font = Font(bold=is_tot)
        ws_pl.cell(idx_r, 2, ref)
        ws_pl.cell(idx_r, 3, u).number_format = NUM_FMT
        ws_pl.cell(idx_r, 4, aref)
        ws_pl.cell(idx_r, 5, ad).number_format = NUM_FMT
        cf = ws_pl.cell(idx_r, 6, f"=C{idx_r}+E{idx_r}")
        cf.number_format = NUM_FMT
        cf.font = Font(bold=is_tot)
        ws_pl.cell(idx_r, 7, c25).number_format = NUM_FMT
        ws_pl.cell(idx_r, 8, f"=F{idx_r}-G{idx_r}").number_format = NUM_FMT
    _autofit(ws_pl)

    # 6. A2 HK Profits Tax Computation
    ws_a2 = wb.create_sheet("A2")
    _style_header(ws_a2, meta, hdr_map.get("A2", "A2"), f"HK Profits Tax Computation — YA {data['a2']['year_of_assessment']}", 5)
    _style_table_header(ws_a2, 9, ["Tax Computation Item", "Ref", "Basis / Rate", "Sub-Amount (HK$)", "Tax / Profit (HK$)"])
    a2 = comp["a2"]
    a2_lines = [
        ("Profit before taxation per audited accounts", "A4-1", data["a2"]["basis_period"], None, a2["pbt"]),
        ("Less: Exempt bank interest income (Cap. 112AB)", "Q5", "Exemption Order", None, -a2["exempt_interest_ded"]),
        ("Assessable Profit for Year of Assessment", "", "Adjusted", None, "=ROUND(E10,0)+E11"),
        ("Tier 1: First HK$2,000,000 @ 8.25%", "IRO s.14", "8.25%", a2["tier1_base"], "=ROUND(D13*0.0825,0)"),
        ("Tier 2: Remainder above HK$2,000,000 @ 16.5%", "IRO s.14", "16.5%", a2["tier2_base"], "=ROUND(D14*0.165,0)"),
        ("Less: One-off Budget Profits Tax Reduction", "Budget", f"100% cap HK${data['a2']['one_off_reduction_cap']:,.0f}", None, -a2["one_off_reduction"]),
        ("Final Profits Tax Payable for YA", "PAJ-01", "Posted to A3 & P1", None, "=E13+E14+E15"),
        ("Less: Provisional Profits Tax Paid", "P1", data["a2"].get("provisional_paid_date", ""), None, -a2["provisional_tax_paid"]),
        ("Balance of Final Profits Tax Payable", "", "Net Final Due", None, "=E16+E17"),
        (f"Provisional Profits Tax ({data['a2']['next_ya_label']})", "", "Two-tiered rate", a2["assessable_profit"], a2["next_provisional_tax"]),
        ("TOTAL IRD DEMAND NOTE PAYABLE", "", "Final + Provisional", None, "=E18+E19"),
    ]
    for idx_r, (lbl, ref, basis, sub, val) in enumerate(a2_lines, start=10):
        ws_a2.cell(idx_r, 1, lbl).font = Font(bold=(idx_r in (12, 16, 20)))
        ws_a2.cell(idx_r, 2, ref)
        ws_a2.cell(idx_r, 3, basis)
        if sub is not None:
            ws_a2.cell(idx_r, 4, sub).number_format = INT_FMT
        ws_a2.cell(idx_r, 5, val).number_format = INT_FMT
    _autofit(ws_a2)

    # 7. Supporting schedules J2, J3, J4, K1, L7, L6, L4, RA-1
    sched_meta = [
        ("J2", "Trade Receivables & Subsequent Settlement", comp["j2"]["rows"]),
        ("J3", "Trade Deposits Paid", comp["j3"]["rows"]),
        ("J4", "Other Receivables & Security Deposits", comp["j4"]["rows"]),
        ("K1", "Cash and Bank Balances", comp["k1"]["rows"]),
        ("L7", "Trade Payables", comp["l7"]["rows"]),
        ("L6", "Trade Deposits Received", comp["l6"]["rows"]),
        ("L4", "Accrued Expenses", comp["l4"]["rows"]),
    ]
    for code, title, rows in sched_meta:
        ws = wb.create_sheet(code)
        _style_header(ws, meta, hdr_map.get(code, code), title, 8)
        _style_table_header(ws, 9, ["Date", "Counterparty / Account", "Ref", "CCY", "FX Rate", "Orig. Amount", "2026 (HK$)", "2025 (HK$)"])
        for idx_r, r in enumerate(rows, start=10):
            ws.cell(idx_r, 1, r["date"])
            ws.cell(idx_r, 2, r["counterparty"])
            ws.cell(idx_r, 3, r.get("invoice_no", ""))
            ws.cell(idx_r, 4, r["ccy"])
            ws.cell(idx_r, 5, r["fx_rate"])
            ws.cell(idx_r, 6, r["orig_amount"]).number_format = NUM_FMT
            ws.cell(idx_r, 7, f"=ROUND(E{idx_r}*F{idx_r},2)").number_format = NUM_FMT
            ws.cell(idx_r, 8, r["fy2025_hkd"]).number_format = NUM_FMT
        tot_r = 10 + len(rows)
        ws.cell(tot_r, 1, "Total Balance <A4>").font = Font(bold=True)
        if rows:
            ws.cell(tot_r, 7, f"=SUM(G10:G{tot_r-1})").number_format = NUM_FMT
            ws.cell(tot_r, 8, f"=SUM(H10:H{tot_r-1})").number_format = NUM_FMT
        _autofit(ws)

    # 8. L8, P1, O1, RA, RA-1, Q1-Q5, RPT
    ws_ra1 = wb.create_sheet("RA-1")
    _style_header(ws_ra1, meta, hdr_map.get("RA-1", "RA-1"), "Sales & Purchases 3-Way Vouching Table", 9)
    _style_table_header(ws_ra1, 9, ["Type", "Date", "Counterparty", "Invoice No.", "CCY", "Orig. Amount", "FX Rate", "HKD Amount", "3-Way Match (Inv/Settle/GL)"])
    for idx_r, r in enumerate(comp["ra_1"]["rows"], start=10):
        ws_ra1.cell(idx_r, 1, r["test_type"])
        ws_ra1.cell(idx_r, 2, r["date"])
        ws_ra1.cell(idx_r, 3, r["counterparty"])
        ws_ra1.cell(idx_r, 4, r["invoice_no"])
        ws_ra1.cell(idx_r, 5, r["ccy"])
        ws_ra1.cell(idx_r, 6, r["orig_amount"]).number_format = NUM_FMT
        ws_ra1.cell(idx_r, 7, r["fx_rate"])
        ws_ra1.cell(idx_r, 8, f"=ROUND(F{idx_r}*G{idx_r},2)").number_format = NUM_FMT
        v_str = f"{'Yes' if r['vouch_inv'] else 'No'} / {'Yes' if r['vouch_settle'] else 'No'} / {'Yes' if r['vouch_gl'] else 'No'}"
        ws_ra1.cell(idx_r, 9, v_str)
    _autofit(ws_ra1)

    ws_rpt = wb.create_sheet("RPT")
    _style_header(ws_rpt, meta, hdr_map.get("RPT", "RPT"), "Related Party Transactions & Balances (SME-FRS Sec. 20)", 6)
    _style_table_header(ws_rpt, 9, ["Related Party", "Relationship", "Nature", "2026 (HK$)", "2025 (HK$)", "Audit Action"])
    for idx_r, r in enumerate(data["rpt"]["rows"], start=10):
        ws_rpt.cell(idx_r, 1, r["party_name"])
        ws_rpt.cell(idx_r, 2, r["relationship"])
        ws_rpt.cell(idx_r, 3, r["nature"])
        v26 = comp["l8"]["closing_2026"] if r.get("linked_l8") else r.get("fy2026_hkd")
        v25 = comp["l8"]["closing_2025"] if r.get("linked_l8") else r.get("fy2025_hkd")
        ws_rpt.cell(idx_r, 4, v26 if v26 is not None else "BLANK").number_format = NUM_FMT
        ws_rpt.cell(idx_r, 5, v25 if v25 is not None else "BLANK").number_format = NUM_FMT
        ws_rpt.cell(idx_r, 6, r["action_required"])
    _autofit(ws_rpt)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _fmt_hkd(val: float) -> str:
    if val < 0:
        return f"({abs(val):,.2f})"
    return f"{val:,.2f}"


def export_pdf_report(data: dict) -> bytes:
    """Export an executive Partner QC Gatekeeper & Audited Summary Financial Package PDF."""
    comp = compute_engagement(data)
    qc = run_partner_qc(data)
    meta = data.get("meta", {})

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("T", parent=styles["Heading1"], fontSize=15, textColor=colors.HexColor("#0F2537"), spaceAfter=4)
    sub_st = ParagraphStyle("S", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#475569"), spaceAfter=10)
    h2_st = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, textColor=colors.HexColor("#0F2537"), spaceBefore=12, spaceAfter=6)
    body_st = ParagraphStyle("B", parent=styles["Normal"], fontSize=8.5, leading=12)

    story: list[Any] = [
        Paragraph(f"{meta.get('firm_name_en', 'DEMO PRACTISING CPA LIMITED')} — AI-APM Partner QC & Audit Binder", title_st),
        Paragraph(
            f"<b>Client:</b> {meta.get('client_name', '')} &nbsp;|&nbsp; <b>IRD File No.:</b> {meta.get('ird_file_no', '')} &nbsp;|&nbsp; "
            f"<b>Year Ended:</b> {meta.get('year_ended', '')} &nbsp;|&nbsp; <b>Framework:</b> {meta.get('framework', '')}",
            sub_st,
        ),
    ]

    # Executive KPI Table
    a4 = comp["a4"]
    pl = comp["a4_1"]
    kpi_data = [
        ["Turnover (RA)", "Profit Before Tax (A4-1)", "Profits Tax 8.25% (A2)", "Net Assets / (Liabilities) (A4)", "Overall Materiality (C8)"],
        [
            f"HK$ {_fmt_hkd(pl['turnover_2026'])}",
            f"HK$ {_fmt_hkd(pl['pbt_final_2026'])}",
            f"HK$ {_fmt_hkd(comp['a2']['final_tax_ya'])}",
            f"HK$ {_fmt_hkd(a4['net_assets_final_2026'])}",
            f"HK$ {comp['c8']['overall_materiality']:,.0f}",
        ],
    ]
    t_kpi = Table(kpi_data, colWidths=[104, 104, 104, 114, 96])
    t_kpi.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2537")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F8FAFC")),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 10))

    # Partner QC Gatekeeper Results
    story.append(Paragraph(f"1. Partner QC Gatekeeper Summary ({qc['passed_count']}/{qc['total_checks']} Passed — {qc['failed_count']} Exceptions)", h2_st))
    qc_rows = [["Rule", "WP", "Severity", "Status", "Assessment"]]
    for c in qc["checks"]:
        qc_rows.append([c["id"], c["primary_wp"], c["severity"], c["status"], Paragraph(c["message"], body_st)])
    t_qc = Table(qc_rows, colWidths=[44, 38, 52, 48, 340])
    t_qc.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_qc)

    # Partner Sign-Off Block
    story.append(Paragraph("2. Engagement Partner Sign-Off & Statutory Audit Clearance", h2_st))
    signoff = meta.get("partner_signoff")
    if signoff:
        story.append(Paragraph(
            f"<b>Signed Off By:</b> {signoff.get('partner_name')} (PC No.: {signoff.get('pc_no')})<br/>"
            f"<b>Audit Opinion:</b> {signoff.get('opinion')}<br/>"
            f"<b>Timestamp:</b> {signoff.get('signed_at')}<br/>"
            f"<b>Remarks:</b> {signoff.get('remarks', '')}",
            body_st,
        ))
    else:
        story.append(Paragraph(
            "<b>Status:</b> PENDING PARTNER SIGN-OFF — Resolve outstanding Critical/High QC exceptions before final issuance.",
            body_st,
        ))

    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Generated by AI-APM on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} HKT", sub_st))
    doc.build(story)
    return buf.getvalue()
