"""
Generate a realistic brand-new HK SME Scratch Client Audit Dataset:
  Pacific Harbour Wellness Trading Limited (太平洋海港健康貿易有限公司)
  FYE: 31 March 2026 | Turnover: ~HK$34.2M | PBT: ~HK$2.49M (Tests BOTH 8.25% Tier 1 AND 16.5% Tier 2 HK Profits Tax!)
Includes:
  1. 8-tab messy bilingual bookkeeper Excel workbook (with CNY indirect FX quote, customer name typo,
     merged subsequent settlement rows, L7 sub-ledger variance, opening balances in 记-1, and JET anomalies)
  2. Corporate Bank Statement PDF (Hong Kong)
  3. Sales Invoice PDF
  4. Hong Kong Companies Registry NAR1 Annual Return PDF
Also runs full end-to-end ingestion, translation, QC, sign-off, and export verification tests!
"""
import sys
from pathlib import Path

import openpyxl
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rl_canvas

sys.path.insert(0, "/home/antigravity/ai-apm/backend")

from calculations import compute_engagement
from database import get_engagement, init_db, save_engagement
from exporters import export_excel_binder, export_pdf_report
from ingestion import ingest_uploaded_file
from ledger_translator import analyze_client_workbook, build_engagement_from_analysis
from pdf_evidence import ensure_seed_evidence_pdfs, generate_bank_statement_pdf, generate_invoice_pdf
from qc_engine import apply_autofix, run_partner_qc
from statutory_reports import export_statutory_docx, export_statutory_pdf

PACK_DIR = Path("/home/antigravity/ai-apm/demo_scratch_pack")


def build_scratch_client_pack() -> dict[str, Path]:
    PACK_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_path = PACK_DIR / "Pacific_Harbour_Wellness_250401_260331_Raw_Books.xlsx"
    bank_pdf = PACK_DIR / "BankB_HK_Statement_Pacific_Harbour_20260331.pdf"
    inv_pdf = PACK_DIR / "Sales_Invoice_PHW260318.pdf"
    nar1_pdf = PACK_DIR / "NAR1_Annual_Return_Pacific_Harbour_2026.pdf"

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Exact double-entry balanced figures for Pacific Harbour Wellness Trading Limited (Synthetic Demo Client B)
    # Sales invoices (USD @ 7.8052) -> Turnover = HK$34,240,621.84
    sales_list = [
        ("25.04.18销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW250401", "USD", 7.8052, 420500.00),
        ("25.05.22销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW250502", "USD", 7.8052, 485200.00),
        ("25.06.19销VICTORIA BAY HEALT DISTRIBUTION LTD产品，PHW250603", "USD", 7.8052, 392800.00),  # Intentional typo for fuzzy dedup!
        ("25.07.25销GREATER BAY PHARMACY GROUP (HK) LTD产品，PHW250704", "USD", 7.8052, 510400.00),
        ("25.08.28销GREATER BAY PHARMACY GROUP (HK) LTD产品，PHW250805", "USD", 7.8052, 468900.00),
        ("25.09.30销KOWLOON WELLNESS RETAIL CO., LIMITED产品，PHW250906", "USD", 7.8052, 345000.00),
        ("25.11.14销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW251107", "USD", 7.8052, 560200.00),
        ("26.01.16销GREATER BAY PHARMACY GROUP (HK) LTD产品，PHW260108", "USD", 7.8052, 438500.00),
        ("26.02.20销MACAU VITALITY IMPORTS LIMITED产品，PHW260209", "USD", 7.8052, 312400.00),
        ("26.03.24销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW260310", "USD", 7.8052, 452998.00),
    ]
    sales_rows = [(desc, ccy, str(rate), orig, round(orig * rate, 2)) for desc, ccy, rate, orig in sales_list]
    turnover = round(sum(r[4] for r in sales_rows), 2)

    # Purchase invoices: USD direct multiply + CNY indirect DIVIDE by 0.9082 + EUR direct multiply
    purch_raw = [
        ("25.05.10购NORDIC BIO-NUTRITION LABS INC.产品，NB90101", "USD", 7.8052, 680000.00, "mul"),
        ("25.07.12购NORDIC BIO-NUTRITION LABS INC.产品，NB90245", "USD", 7.8052, 745000.00, "mul"),
        ("25.09.18购NORDIC BIO-NUTRITION LABS INC.产品，NB90388", "USD", 7.8052, 690000.00, "mul"),
        ("25.11.20购NORDIC BIO-NUTRITION LABS INC.产品，NB90512", "USD", 7.8052, 715000.00, "mul"),
        ("26.01.28购NORDIC BIO-NUTRITION LABS INC.产品，NB90690", "USD", 7.8052, 642000.00, "mul"),
        ("26.02.15支付深圳前海冷链物流有限公司服务费", "CNY", 0.9082, 454100.00, "div"),  # Indirect divide! 454100/0.9082 = 500,000.00
        ("26.03.20购SWISS ALPEN PHARMA GMBH产品，SAP8812", "EUR", 9.0480, 145000.00, "mul"),
        ("26.03.31计提应付NORDIC BIO-NUTRITION LABS INC.款项，NB90811", "USD", 7.8052, 128500.00, "mul"),
    ]
    purch_rows = []
    for desc, ccy, rate, orig, mode in purch_raw:
        hkd = round(orig / rate, 2) if mode == "div" else round(orig * rate, 2)
        purch_rows.append((desc, ccy, str(rate), orig, hkd))
    purchases = round(sum(r[4] for r in purch_rows), 2)

    # P&L Other Revenue & Expenses (so PBT > HK$2,000,000 to exercise Tier 1 8.25% + Tier 2 16.5%!)
    bank_interest = 42500.00
    fx_gain = 14200.00  # Stored as negative debit (-14200.00) in Chinese TB 6604!
    freight = 1285000.00
    bank_charges = 28400.00
    acc_fee = 12000.00
    audit_fee = 26000.00
    rent_admin = 192000.00
    salaries = 360000.00
    opex_total = round(freight + bank_charges + acc_fee + audit_fee + rent_admin + salaries, 2)
    pbt = round(turnover - purchases + bank_interest + fx_gain - opex_total, 2)

    # Balance Sheet balances (Assets - Liabilities = Equity)
    k1_bank_usd = 4820412.16   # USD 617,589.83 @ 7.8052
    k1_bank_hkd = 385600.00
    j2_ar = 1482988.00         # USD 190,000 @ 7.8052
    j3_prepay = 142000.00
    j4_deposits = 96000.00
    p1_prepaid = 85000.00
    tot_ca = round(k1_bank_usd + k1_bank_hkd + j2_ar + j3_prepay + j4_deposits + p1_prepaid, 2)

    l7_ap = 1002968.20         # NB90811 USD 128,500 @ 7.8052
    l6_adv = 936624.00         # USD 120,000 @ 7.8052
    l8_dir = 850000.00
    l4_acc = 38000.00          # acc_fee 12k + audit_fee 26k
    tot_cl = round(l7_ap + l6_adv + l8_dir + l4_acc, 2)
    net_assets = round(tot_ca - tot_cl, 2)

    share_cap = 100000.00
    retained_bf = round(net_assets - share_cap - pbt, 2)

    # 1. Sheet: 资产负债表BALANCE SHEET
    ws_bs = wb.create_sheet("资产负债表BALANCE SHEET")
    ws_bs.append(["Pacific Harbour Wellness Trading Limited"])
    ws_bs.append(["太平洋海港健康貿易有限公司"])
    ws_bs.append(["BALANCE SHEET (资产负债表)"])
    ws_bs.append(["AS AT 31-MAR-2026"])
    ws_bs.append([None, "CURRENT ASSETS 流动资产:", "HK$"])
    ws_bs.append([None, "PREPAID TAXES 预缴税", p1_prepaid])
    ws_bs.append([None, "TRADE DEPOSIT PAID 预付帐款", j3_prepay])
    ws_bs.append([None, "OTHER RECEIVABLES 其他应收款", j4_deposits])
    ws_bs.append([None, "ACCOUNTS RECEIVABLES 应收账款", j2_ar])
    ws_bs.append([None, "BANK BALANCES 银行存款", round(k1_bank_usd + k1_bank_hkd, 2)])
    ws_bs.append([None, "TOTAL CURRENT ASSETS 流动资产总值", tot_ca])
    ws_bs.append([None, "TOTAL CURRENT LIABILITIES 流动负债总值", tot_cl])
    ws_bs.append([None, "NET ASSETS 资产净值", net_assets])
    ws_bs.append([None, "SHARE CAPITAL 股本", share_cap])
    ws_bs.append([None, "ACCUMULATED PROFIT/(LOSS) 累积盈亏", round(retained_bf + pbt, 2)])

    # 2. Sheet: 損益表PROFIT & LOSS ACCOUNT
    ws_pl = wb.create_sheet("損益表PROFIT & LOSS ACCOUNT")
    ws_pl.append(["Pacific Harbour Wellness Trading Limited"])
    ws_pl.append(["太平洋海港健康貿易有限公司"])
    ws_pl.append(["PROFIT & LOSS ACCOUNT (损益表)"])
    ws_pl.append(["ACCOUNTING PERIOD: 01 APR 2025 - 31 MAR 2026"])
    ws_pl.append(["TURNOVER 营业额", None, turnover])
    ws_pl.append(["COST OF SALES 销售成本", None, purchases])
    ws_pl.append(["GROSS PROFIT 毛利", None, round(turnover - purchases, 2)])
    ws_pl.append(["INTEREST INCOME 利息收入", None, bank_interest])
    ws_pl.append(["EXCHANGE DIFFERENCE 汇兑损益", None, -fx_gain])
    ws_pl.append(["TOTAL ADMINISTRATIVE EXPENSES 行政开支总额", None, round(opex_total - fx_gain, 2)])
    ws_pl.append(["PROFIT BEFORE TAX 税前利润", None, pbt, None, None, None, "不用打印", "交税 ✅️"])

    # 3. Sheet: 试算平衡表TRIAL BALANCE
    ws_tb = wb.create_sheet("试算平衡表TRIAL BALANCE")
    ws_tb.append(["Pacific Harbour Wellness Trading Limited"])
    ws_tb.append(["太平洋海港健康貿易有限公司"])
    ws_tb.append(["TRIAL BALANCE (试算平衡表)"])
    ws_tb.append(["会计期间： 2025年04月01日-2026年03月31日"])
    ws_tb.append([None, None, None, None, None, "币别：港币"])
    ws_tb.append(["Ref no.", "Subject", "Debit side changes", "Credit side changes", "Debit side closing Balance", "Credit side Closing balance"])
    ws_tb.append(["科目代码", "科目", "本期借方发生额", "本期贷方发生额", "期末借方余额", "期末贷方余额"])

    tb_rows = [
        ("1002", "银行存款-香港银行USD储蓄户", 28400000.00, 23579587.84, k1_bank_usd, None),
        ("1004", "银行存款-香港银行HKD储蓄户", 1250000.00, 864400.00, k1_bank_hkd, None),
        ("1122", "应收账款-VICTORIA BAY HEALTH DISTRIBUTION LTD", 14800000.00, 13317012.00, j2_ar, None),
        ("1124", "预付账款-冷链物流平台", 642000.00, 500000.00, j3_prepay, None),
        ("1131", "预缴税", 110000.00, 25000.00, p1_prepaid, None),
        ("1221", "其他应收款-保税仓押金", 96000.00, 0.0, j4_deposits, None),
        ("2001", "应付董事款", 0.0, l8_dir, None, l8_dir),
        ("2201", "应付账款-NORDIC BIO-NUTRITION LABS INC.", 27200000.00, 28202968.20, None, l7_ap),
        ("2209", "预收账款-GREATER BAY PHARMACY GROUP", 600000.00, 1536624.00, None, l6_adv),
        ("2231", "应付费用", 24000.00, 62000.00, None, l4_acc),
        ("4001", "股本", 0.0, share_cap, None, share_cap),
        ("4103", "累计盈亏", 0.0, retained_bf, None, retained_bf),
        ("6001", "主营业务收入", 0.0, turnover, None, turnover),
        ("6301", "利息收入", 0.0, bank_interest, None, bank_interest),
        ("6401", "主营业务成本", purchases, 0.0, purchases, None),
        ("6601", "工资及强积金", salaries, 0.0, salaries, None),
        ("6602", "租金及行政办公费", rent_admin, 0.0, rent_admin, None),
        ("6604", "汇兑损益", 6800.00, 21000.00, -fx_gain, None),
        ("6605", "银行手续费", bank_charges, 0.0, bank_charges, None),
        ("6607", "运费", freight, 0.0, freight, None),
        ("6615", "代理记账费", acc_fee, 0.0, acc_fee, None),
        ("6616", "审计费", audit_fee, 0.0, audit_fee, None),
    ]
    for r in tb_rows:
        ws_tb.append(list(r))
    tot_dr = round(sum(r[4] or 0.0 for r in tb_rows), 2)
    tot_cr = round(sum(r[5] or 0.0 for r in tb_rows), 2)
    assert abs(tot_dr - tot_cr) < 0.01, f"Scratch TB unbalanced: {tot_dr} vs {tot_cr}"
    ws_tb.append([None, "Total 合计", 0, 0, tot_dr, tot_cr])

    # 4. Sheet: 购货明细表
    ws_p = wb.create_sheet("购货明细表")
    ws_p.append(["Pacific Harbour Wellness Trading Limited"])
    ws_p.append(["太平洋海港健康貿易有限公司"])
    ws_p.append(["FOR THE YEAR ENDED 31 MARCH 2026"])
    ws_p.append(["会计年度 由 2025 年 04 月 01 日 至 2026 年 03 月 31 日止"])
    ws_p.append(["购货单据明细表"])
    ws_p.append(["购货单据日期/供应商/单号", "币别", "汇率", "原币金额", "港币金额HKD"])
    for r in purch_rows:
        ws_p.append(list(r))
    ws_p.append([None, None, None, None, purchases])

    # 5. Sheet: 销货明细表
    ws_s = wb.create_sheet("销货明细表")
    ws_s.append(["Pacific Harbour Wellness Trading Limited"])
    ws_s.append(["太平洋海港健康貿易有限公司"])
    ws_s.append(["FOR THE YEAR ENDED 31 MARCH 2026"])
    ws_s.append(["会计年度 由 2025 年 04 月 01 日 至 2026 年 03 月 31 日止"])
    ws_s.append(["销售单据明细表"])
    ws_s.append(["销货单据日期/客户/单号", "币别", "汇率", "原币金额", "港币金额HKD"])
    for r in sales_rows:
        ws_s.append(list(r))
    ws_s.append([None, None, None, None, turnover])

    # 6. Sheet: 年结日后找数表 (includes intentional USD 2,000 credit-note variance on L7!)
    ws_sub = wb.create_sheet("年结日后找数表")
    ws_sub.append(["Pacific Harbour Wellness Trading Limited"])
    ws_sub.append(["太平洋海港健康貿易有限公司"])
    ws_sub.append(["年结日后找数表"])
    ws_sub.append(["会计期间： 2025年04月01日-2026年03月31日"])
    ws_sub.append(["科目", "摘要", "币别", "汇率", "原币金额", "本位币金额", "找数日期"])
    ws_sub.append(["应收账款-VICTORIA BAY HEALTH DISTRIBUTION LTD", "26.02.28销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW260299", "USD", "7.8052", 90000.00, round(90000.00 * 7.8052, 2), 20260418])
    ws_sub.append([None, "26.03.24销VICTORIA BAY HEALTH DISTRIBUTION LTD产品，PHW260310", "USD", "7.8052", 100000.00, round(100000.00 * 7.8052, 2), "未收"])
    ws_sub.append(["预收账款-GREATER BAY PHARMACY GROUP", "26.03.18预收GREATER BAY PHARMACY GROUP款项，PHWADV01", "USD", "7.8052", 120000.00, l6_adv, "预收"])
    ws_sub.append(["应付账款-NORDIC BIO-NUTRITION LABS INC.", "26.03.31计提应付NORDIC BIO-NUTRITION LABS INC.款项，NB90811", "USD", "7.8052", 130500.00, round(130500.00 * 7.8052, 2), "26.04.20支付USD128,500(扣除USD2,000货损折让)"])

    # 7. Sheet: 會計分錄序時簿（不打印）
    ws_jl = wb.create_sheet("會計分錄序時簿（不打印）")
    ws_jl.append(["太平洋海港健康貿易有限公司"])
    ws_jl.append(["Pacific Harbour Wellness Trading Limited"])
    ws_jl.append(["会计期间： 2025年04月01日-2026年03月31日"])
    ws_jl.append(["会计分录序时簿"])
    ws_jl.append(["期间", "日期", "凭证字号", "摘要", "科目代码", "科目名称", "币别", "汇率", "原币金额", "借方金额", "贷方金额"])
    ws_jl.append(["1", "2025/04/30", "记-1", "25.04.01上年结转", "1002", "银行存款-香港银行USD储蓄户", "USD", "7.7933", 320000.00, 2493856.00, 0])
    ws_jl.append(["1", None, None, "25.04.01上年结转", "1122", "应收账款-VICTORIA BAY HEALTH", "USD", "7.7933", 110000.00, 857263.00, 0])
    ws_jl.append(["1", None, None, "25.04.01上年结转", "2001", "应付董事款", "HKD", None, 800000.00, 0, 800000.00])
    ws_jl.append(["1", None, None, "25.04.01上年结转", "4001", "股本", "HKD", None, share_cap, 0, share_cap])
    ws_jl.append(["1", None, None, "25.04.01上年结转", "4103", "累计盈亏", "HKD", None, retained_bf, 0, retained_bf])
    ws_jl.append(["12", "2026/03/31", "记-8", "26.03.31汇率调整", "1002", "银行存款-香港银行USD储蓄户", "HKD", None, fx_gain, fx_gain, 0])
    ws_jl.append(["12", None, None, "26.03.31汇率调整", "6604", "汇兑损益", "HKD", None, fx_gain, 0, fx_gain])
    ws_jl.append(["12", "2026/03/31", "记-9", "26.03.24大额年末销货PHW260310", "6001", "主营业务收入", "USD", "7.8052", 452998.00, 0, round(452998.00 * 7.8052, 2)])
    ws_jl.append(["12", "2026/03/31", "记-10", "26.03.31计提做账审计费", "6616", "审计费", "HKD", None, audit_fee, audit_fee, 0])
    ws_jl.append(["12", None, None, "26.03.31计提做账审计费", "2231", "应付费用", "HKD", None, audit_fee, 0, audit_fee])

    # 8. Sheet: 會計科目明細帳（不打印）
    ws_gl = wb.create_sheet("會計科目明細帳（不打印）")
    ws_gl.append(["太平洋海港健康貿易有限公司"])
    ws_gl.append(["Pacific Harbour Wellness Trading Limited"])
    ws_gl.append(["会计期间： 2025年04月01日-2026年03月31日"])
    ws_gl.append(["会计科目明细帐"])
    ws_gl.append(["科目", "日期", "凭证字号", "摘要", "币别", "汇率", "原币金额", "借方本位币金额", "贷方本位币金额", "余额方向", "本位币余额"])
    ws_gl.append(["银行存款-香港银行USD储蓄户日记账", "2026/03/31", "记-8", "26.03.31汇率调整", "美元", 7.8052, 617589.83, fx_gain, 0, "借", k1_bank_usd])

    wb.save(str(xlsx_path))

    # Generate 3 supporting PDF evidence documents for the scratch client
    generate_bank_statement_pdf(
        bank_pdf,
        bank_name="Bank B (Hong Kong)",
        account_no="XXX-XX9044-838 (USD S/A)",
        client_name="Pacific Harbour Wellness Trading Limited [Synthetic Demo]",
        as_at_date="2026-03-31",
        ccy="USD",
        fx_rate=7.8052,
        closing_balance=round(k1_bank_usd / 7.8052, 2),
        hkd_amount=k1_bank_usd,
    )
    generate_invoice_pdf(
        inv_pdf,
        doc_kind="Sales",
        invoice_no="PHW260318",
        date_str="2026-03-18",
        counterparty="VICTORIA BAY HEALTH DISTRIBUTION LTD",
        client_name="Pacific Harbour Wellness Trading Limited [Synthetic Demo]",
        ccy="USD",
        fx_rate=7.8052,
        orig_amount=452998.00,
        hkd_amount=round(452998.00 * 7.8052, 2),
    )
    c = rl_canvas.Canvas(str(nar1_pdf), pagesize=A4)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 780, "HONG KONG COMPANIES REGISTRY — FORM NAR1 ANNUAL RETURN")
    c.setFont("Helvetica", 11)
    c.drawString(50, 750, "Company Name: Pacific Harbour Wellness Trading Limited [Synthetic Demo]")
    c.drawString(50, 730, "Business Registration No.: XXXX-XXXX-000-03-26-X (REDACTED)")
    c.drawString(50, 710, "Issued Share Capital: 100,000 Ordinary Shares (HK$100,000.00)")
    c.drawString(50, 690, "Sole Director & Shareholder: DIRECTOR B (REDACTED — 100%)")
    c.showPage()
    c.save()

    return {"xlsx": xlsx_path, "bank_pdf": bank_pdf, "inv_pdf": inv_pdf, "nar1_pdf": nar1_pdf}


def run_end_to_end_training_and_test():
    init_db()
    files = build_scratch_client_pack()
    print("Generated Scratch Client Pack:")
    for k, p in files.items():
        print(f"  {k}: {p} ({p.stat().st_size:,} bytes)")

    # Step 1: Analyze 8-tab raw Excel workbook
    ana = analyze_client_workbook(files["xlsx"].read_bytes(), files["xlsx"].name)
    print("\n=== STEP 1: BILINGUAL WORKBOOK TRANSLATION ANALYSIS ===")
    print(f"  Client: {ana['meta']['client_name_en']} ({ana['meta']['client_name_zh']}) | FYE: {ana['meta']['year_ended']}")
    print(f"  Sheets: {len(ana['sheet_profiles'])} | TB Accounts: {ana['tb_summary']['account_count']} | Balanced: {ana['tb_summary']['is_balanced']}")
    print(f"  FX Alerts: {len(ana['fx_alerts'])} | Entity Merges: {ana['entity_merges']} | JET Flags: {ana['jet_summary']['flagged_count']}")
    assert ana["tb_summary"]["is_balanced"], "TB must balance!"
    assert len(ana["fx_alerts"]) >= 1, "Must detect CNY indirect divide FX quote!"
    assert len(ana["entity_merges"]) >= 1, "Must deduplicate VICTORIA BAY HEALT typo!"
    assert ana["jet_summary"]["flagged_count"] >= 3, "Must flag HKSA 240 JET entries!"

    # Step 2: Commit translated engagement to SQLite
    title, data = build_engagement_from_analysis(ana)
    eng_id = "pacific-harbour-fy26-scratch"
    title = "Pacific Harbour Wellness — FY2026 Scratch Ingested"
    save_engagement(eng_id, title, data)
    ensure_seed_evidence_pdfs(eng_id, data)

    # Step 3: Ingest all 3 supporting PDFs into the new engagement
    eng = get_engagement(eng_id)
    for key in ("bank_pdf", "inv_pdf", "nar1_pdf"):
        log = ingest_uploaded_file(eng_id, eng["data"], files[key].name, files[key].read_bytes())
        print(f"  Bulk Ingested {files[key].name} -> {log['mapped_wps']}: {log['summary']}")
    save_engagement(eng_id, title, eng["data"])

    # Step 4: Verify calculations (including 8.25% Tier 1 + 16.5% Tier 2 HK Profits Tax!)
    comp = compute_engagement(eng["data"])
    print("\n=== STEP 4: ACCOUNTING & TWO-TIERED HK PROFITS TAX VERIFICATION ===")
    print(f"  Turnover: HK${comp['a4_1']['turnover_2026']:,.2f} | PBT: HK${comp['a4_1']['pbt_final_2026']:,.2f}")
    print(f"  Assessable Profit: HK${comp['a2']['assessable_profit']:,.0f}")
    print(f"  Tier 1 (8.25% on HK${comp['a2']['tier1_base']:,.0f}): HK${comp['a2']['tier1_tax']:,.0f}")
    print(f"  Tier 2 (16.5% on HK${comp['a2']['tier2_base']:,.0f}): HK${comp['a2']['tier2_tax']:,.0f}")
    print(f"  Final Profits Tax YA 2025/26: HK${comp['a2']['final_tax_ya']:,.0f}")
    print(f"  Net Assets: HK${comp['a4']['net_assets_final_2026']:,.2f} | BS Check: {comp['a4']['bs_check_final']:.2f}")
    assert abs(comp["a4"]["bs_check_final"]) < 0.01, f"BS Check failed: {comp['a4']['bs_check_final']}"
    assert comp["a2"]["tier1_tax"] == 165000.0, "Tier 1 must be 8.25% * 2,000,000 = 165,000"
    assert comp["a2"]["tier2_tax"] > 0, "Tier 2 (16.5%) must fire for Assessable Profit > HK$2M!"

    # Step 5: Run 14-rule Partner QC -> Auto-Remediate -> Verify 14/14 Passed
    qc_before = run_partner_qc(eng["data"])
    print(f"\n=== STEP 5: PARTNER QC GATEKEEPER ===")
    print(f"  Before Remediation: {qc_before['passed_count']}/{qc_before['total_checks']} passed")
    for r_id in [f"QC-{i:02d}" for i in range(1, 15)]:
        eng["data"], _ = apply_autofix(eng["data"], r_id)
    qc_after = run_partner_qc(eng["data"])
    print(f"  After Remediation:  {qc_after['passed_count']}/{qc_after['total_checks']} passed | Sign-Off Ready: {qc_after['ready_for_signoff']}")
    assert qc_after["passed_count"] == 14 and qc_after["ready_for_signoff"], f"Expected 14/14, got {qc_after}"
    save_engagement(eng_id, title, eng["data"])

    # Step 6: Verify all 4 deliverable exports
    xlsx_out = export_excel_binder(eng["data"])
    qc_pdf_out = export_pdf_report(eng["data"])
    stat_docx_out = export_statutory_docx(eng["data"])
    stat_pdf_out = export_statutory_pdf(eng["data"])
    print(f"\n=== STEP 6: ALL 4 EXPORTS VERIFIED ===")
    print(f"  Golden Master Excel (.xlsx): {len(xlsx_out):,} bytes")
    print(f"  Partner QC Report (.pdf):    {len(qc_pdf_out):,} bytes")
    print(f"  Statutory FS + Report (.docx): {len(stat_docx_out):,} bytes")
    print(f"  Statutory FS + Report (.pdf):  {len(stat_pdf_out):,} bytes")
    assert len(xlsx_out) > 15000 and len(stat_docx_out) > 25000 and len(stat_pdf_out) > 3000
    print("\nALL END-TO-END SCRATCH CLIENT INGESTION & AUDIT WORKFLOW TESTS PASSED 100%!")


if __name__ == "__main__":
    run_end_to_end_training_and_test()
