"""Generate authentic PDF invoices and bank statements with exact highlight coordinates for Split-Screen Vouching."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas

from database import EVIDENCE_DIR, save_evidence_doc

PAGE_W, PAGE_H = A4  # 595.27 x 841.89 pt


def _rect_pct(x: float, y_bottom: float, w: float, h: float) -> dict:
    """Convert ReportLab bottom-left pt coordinates to top-left percentage coordinates for HTML overlay."""
    return {
        "x": round(x / PAGE_W * 100, 2),
        "y": round((PAGE_H - (y_bottom + h - 8)) / PAGE_H * 100, 2),
        "w": round(w / PAGE_W * 100, 2),
        "h": round(h / PAGE_H * 100, 2),
    }


import re


def _ascii_clean(text: str) -> str:
    """Remove non-ASCII segments (including nested Chinese parentheticals) so Helvetica renders cleanly."""
    s = str(text or "")
    s = re.sub(r"\s*\([^()]*\([^()]*\)[^()]*\)", "", s)
    s = re.sub(r"\s*\([^)]*[^\x00-\x7F][^)]*\)", "", s)
    s = re.sub(r"[^\x20-\x7E]+", " ", s).strip()
    return re.sub(r"\s{2,}", " ", s) or "Client Entity Limited"


def generate_invoice_pdf(
    file_path: Path,
    *,
    doc_kind: str,
    invoice_no: str,
    date_str: str,
    counterparty: str,
    client_name: str,
    ccy: str,
    fx_rate: float,
    orig_amount: float,
    hkd_amount: float,
    settlement_note: str = "Wire Transfer Confirmed via Corporate Banking (Hong Kong)",
) -> list[dict]:
    """Render a crisp commercial invoice PDF and return exact normalized highlight boxes."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(file_path), pagesize=A4)

    client_clean = _ascii_clean(client_name)
    cp_clean = _ascii_clean(counterparty)
    is_sales = doc_kind.lower() == "sales"
    issuer = client_clean if is_sales else cp_clean
    counterparty = cp_clean
    client_name = client_clean

    # Top letterhead bar
    c.setFillColor(colors.HexColor("#0F2537"))
    c.rect(0, PAGE_H - 96, PAGE_W, 96, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(42, PAGE_H - 44, issuer[:54])
    c.setFont("Helvetica", 9)
    c.drawString(42, PAGE_H - 62, "COMMERCIAL INVOICE & CROSS-BORDER E-COMMERCE SETTLEMENT ADVICE")
    c.drawString(42, PAGE_H - 76, "Suite XXXX, X/F, Commercial Tower (Address Redacted), Hong Kong")

    c.setFont("Helvetica-Bold", 13)
    c.drawRightString(PAGE_W - 42, PAGE_H - 46, "SALES INVOICE" if is_sales else "SUPPLIER INVOICE")
    c.setFont("Helvetica", 10)
    c.drawRightString(PAGE_W - 42, PAGE_H - 64, f"Invoice No.: {invoice_no}")

    # Metadata block
    y_meta = PAGE_H - 150
    c.setFillColor(colors.HexColor("#F4F6F9"))
    c.roundRect(42, y_meta - 55, PAGE_W - 84, 82, 4, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.roundRect(42, y_meta - 55, PAGE_W - 84, 82, 4, fill=0, stroke=1)

    # Counterparty box (left)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(56, y_meta + 10, "BILL TO / CUSTOMER:" if is_sales else "SUPPLIER / VENDOR:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(56, y_meta - 8, counterparty[:46])
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(56, y_meta - 24, f"Counterparty Ref: {invoice_no}  |  Cross-Border Nutrition Trading")
    c.drawString(56, y_meta - 38, "Incoterms: CIF Hong Kong / Bonded Warehouse Clearance")

    # Right metadata (Date, Currency, FX Rate)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(368, y_meta + 10, "INVOICE DATE:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(452, y_meta + 10, date_str)

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(368, y_meta - 12, "CURRENCY:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(452, y_meta - 12, ccy)

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(368, y_meta - 34, "HKMA FX RATE:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(452, y_meta - 34, f"{fx_rate:.4f}")

    # Line items table
    y_tbl = y_meta - 96
    c.setFillColor(colors.HexColor("#1E3A5F"))
    c.rect(42, y_tbl, PAGE_W - 84, 24, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(52, y_tbl + 8, "ITEM / DESCRIPTION")
    c.drawString(290, y_tbl + 8, "QTY (CARTONS)")
    c.drawString(380, y_tbl + 8, f"UNIT ({ccy})")
    c.drawRightString(PAGE_W - 52, y_tbl + 8, f"LINE TOTAL ({ccy})")

    items = [
        ("Omega-3 DHA Nutrition Softgels (Batch FY26-A)", 420, orig_amount * 0.52),
        ("Probiotic Complex Capsules 60ct (Bonded E-Comm)", 310, orig_amount * 0.31),
        ("Collagen & Vitamin D3 Assortment (Export Pack)", 185, orig_amount - round(orig_amount * 0.52, 2) - round(orig_amount * 0.31, 2)),
    ]
    curr_y = y_tbl - 24
    for idx, (desc, qty, amt) in enumerate(items):
        if idx % 2 == 0:
            c.setFillColor(colors.HexColor("#F8FAFC"))
            c.rect(42, curr_y, PAGE_W - 84, 24, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica", 9)
        c.drawString(52, curr_y + 8, desc)
        c.drawString(308, curr_y + 8, f"{qty:,}")
        c.drawString(380, curr_y + 8, f"{amt / qty:,.2f}")
        c.drawRightString(PAGE_W - 52, curr_y + 8, f"{amt:,.2f}")
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.line(42, curr_y, PAGE_W - 42, curr_y)
        curr_y -= 24

    # Totals summary box
    y_tot = curr_y - 68
    c.setFillColor(colors.HexColor("#F1F5F9"))
    c.roundRect(300, y_tot, PAGE_W - 342, 62, 4, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#0F2537"))
    c.roundRect(300, y_tot, PAGE_W - 342, 62, 4, fill=0, stroke=1)

    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(312, y_tot + 40, f"TOTAL AMOUNT ({ccy}):")
    c.setFillColor(colors.HexColor("#0F2537"))
    c.setFont("Helvetica-Bold", 11.5)
    c.drawRightString(PAGE_W - 52, y_tot + 40, f"{ccy} {orig_amount:,.2f}")

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 8.5)
    c.drawString(312, y_tot + 16, f"HKD Equivalent (@ {fx_rate:.4f}):")
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(colors.HexColor("#0F766E"))
    c.drawRightString(PAGE_W - 52, y_tot + 16, f"HK$ {hkd_amount:,.2f}")

    # Settlement & Audit Trail Footer
    y_foot = y_tot - 95
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.roundRect(42, y_foot, PAGE_W - 84, 72, 4, fill=0, stroke=1)
    c.setFillColor(colors.HexColor("#0F2537"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(54, y_foot + 52, "PAYMENT SETTLEMENT & SHIPPING CONFIRMATION")
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#334155"))
    c.drawString(54, y_foot + 36, f"Settlement Evidence: {settlement_note}")
    c.drawString(54, y_foot + 22, f"General Ledger Posting Ref: GL-{invoice_no}  |  Bill of Lading / Air Waybill Verified")
    c.drawString(54, y_foot + 8, "Authorized Signatory: DIRECTOR [REDACTED]  —  Original Electronic Copy for Statutory Audit")

    c.setFont("Helvetica-Oblique", 7.5)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawString(42, 34, "AI-APM Evidence Vault Document  |  Hong Kong SME-FRS Statutory Audit Working Paper Supporting Voucher")
    c.showPage()
    c.save()

    return [
        {
            "field": "Date",
            "value": date_str,
            "color": "sky",
            **_rect_pct(364, y_meta + 4, 176, 18),
        },
        {
            "field": "Counterparty",
            "value": counterparty,
            "color": "navy",
            **_rect_pct(52, y_meta - 14, 290, 22),
        },
        {
            "field": "Currency",
            "value": ccy,
            "color": "amber",
            **_rect_pct(364, y_meta - 18, 176, 18),
        },
        {
            "field": "FX Rate",
            "value": f"{fx_rate:.4f}",
            "color": "violet",
            **_rect_pct(364, y_meta - 40, 176, 18),
        },
        {
            "field": "Amount",
            "value": f"{ccy} {orig_amount:,.2f} (HK$ {hkd_amount:,.2f})",
            "color": "emerald",
            **_rect_pct(306, y_tot + 8, PAGE_W - 352, 48),
        },
    ]


def generate_bank_statement_pdf(
    file_path: Path,
    *,
    bank_name: str,
    account_no: str,
    client_name: str,
    as_at_date: str,
    ccy: str,
    fx_rate: float,
    closing_balance: float,
    hkd_amount: float,
) -> list[dict]:
    """Render an authentic HK corporate bank statement PDF with exact highlight coordinates."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(file_path), pagesize=A4)
    bank_name = _ascii_clean(bank_name)
    client_name = _ascii_clean(client_name)
    account_no = _ascii_clean(account_no)

    is_hk_bank = "bank b" in bank_name.lower() or "hong kong" in bank_name.lower()
    brand_hex = "#B91C1C" if is_hk_bank else "#0F4C5C"

    c.setFillColor(colors.HexColor(brand_hex))
    c.rect(0, PAGE_H - 84, PAGE_W, 84, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 17)
    c.drawString(42, PAGE_H - 42, bank_name)
    c.setFont("Helvetica", 9.5)
    c.drawString(42, PAGE_H - 60, "CORPORATE BANKING — MONTHLY ACCOUNT STATEMENT & AUDIT CONFIRMATION EXTRACT")
    c.drawRightString(PAGE_W - 42, PAGE_H - 44, "STATEMENT OF ACCOUNT")
    c.setFont("Helvetica", 9)
    c.drawRightString(PAGE_W - 42, PAGE_H - 60, f"Period Ended: {as_at_date}")

    y_info = PAGE_H - 140
    c.setFillColor(colors.HexColor("#F8FAFC"))
    c.roundRect(42, y_info - 58, PAGE_W - 84, 86, 4, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.roundRect(42, y_info - 58, PAGE_W - 84, 86, 4, fill=0, stroke=1)

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(54, y_info + 12, "ACCOUNT HOLDER & BANK INSTITUTION:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(54, y_info - 6, f"{bank_name} — {account_no}")
    c.setFont("Helvetica", 9)
    c.drawString(54, y_info - 22, client_name[:58])
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawString(54, y_info - 38, "Direct Bank Confirmation Ref: HKICPA Standard Form C/C Agreed")

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(375, y_info + 12, "STATEMENT DATE:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(472, y_info + 12, as_at_date)

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(375, y_info - 10, "CURRENCY:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(472, y_info - 10, ccy)

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(375, y_info - 32, "CLOSING FX RATE:")
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(472, y_info - 32, f"{fx_rate:.4f}")

    # Transactions table
    y_tbl = y_info - 98
    c.setFillColor(colors.HexColor("#0F2537"))
    c.rect(42, y_tbl, PAGE_W - 84, 22, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(52, y_tbl + 7, "VALUE DATE")
    c.drawString(130, y_tbl + 7, "TRANSACTION DESCRIPTION")
    c.drawRightString(420, y_tbl + 7, f"DEBIT / CREDIT ({ccy})")
    c.drawRightString(PAGE_W - 52, y_tbl + 7, f"BALANCE ({ccy})")

    opening = round(closing_balance * 0.88, 2)
    inflow = round(closing_balance - opening, 2)
    txns = [
        ("2026-03-01", "BALANCE BROUGHT FORWARD", "", f"{opening:,.2f}"),
        ("2026-03-18", "TT REMITTANCE — CROSS-BORDER E-COMMERCE SETTLEMENT", f"+{inflow:,.2f}", f"{closing_balance:,.2f}"),
        (as_at_date, "CLOSING LEDGER & AVAILABLE BALANCE AS AT YEAR END", "", f"{closing_balance:,.2f}"),
    ]
    cy = y_tbl - 24
    for idx, (dt, desc, mov, bal) in enumerate(txns):
        if idx == 2:
            c.setFillColor(colors.HexColor("#ECFDF5"))
            c.rect(42, cy, PAGE_W - 84, 24, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica-Bold" if idx == 2 else "Helvetica", 8.5)
        c.drawString(52, cy + 8, dt)
        c.drawString(130, cy + 8, desc)
        c.drawRightString(420, cy + 8, mov)
        c.drawRightString(PAGE_W - 52, cy + 8, bal)
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.line(42, cy, PAGE_W - 42, cy)
        cy -= 24

    y_bal = cy - 66
    c.setFillColor(colors.HexColor("#F8FAFC"))
    c.roundRect(275, y_bal, PAGE_W - 317, 56, 4, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#0F766E"))
    c.roundRect(275, y_bal, PAGE_W - 317, 56, 4, fill=0, stroke=1)
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(288, y_bal + 36, f"CONFIRMED CLOSING BALANCE ({ccy}):")
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#0F2537"))
    c.drawRightString(PAGE_W - 50, y_bal + 36, f"{ccy} {closing_balance:,.2f}")
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#0F766E"))
    c.drawString(288, y_bal + 14, f"HKD Translated Balance (@ {fx_rate:.4f}):")
    c.setFont("Helvetica-Bold", 9.5)
    c.drawRightString(PAGE_W - 50, y_bal + 14, f"HK$ {hkd_amount:,.2f}")

    c.setFont("Helvetica-Oblique", 7.5)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawString(42, 34, "AI-APM Bank Confirmation & Statement Vault  |  Reconciled to Working Paper K1")
    c.showPage()
    c.save()

    return [
        {"field": "Date", "value": as_at_date, "color": "sky", **_rect_pct(370, y_info + 6, 176, 18)},
        {"field": "Counterparty", "value": f"{bank_name} ({account_no})", "color": "navy", **_rect_pct(50, y_info - 12, 310, 22)},
        {"field": "Currency", "value": ccy, "color": "amber", **_rect_pct(370, y_info - 16, 176, 18)},
        {"field": "FX Rate", "value": f"{fx_rate:.4f}", "color": "violet", **_rect_pct(370, y_info - 38, 176, 18)},
        {"field": "Amount", "value": f"{ccy} {closing_balance:,.2f} (HK$ {hkd_amount:,.2f})", "color": "emerald", **_rect_pct(280, y_bal + 6, PAGE_W - 326, 44)},
    ]


def ensure_seed_evidence_pdfs(engagement_id: str, data: dict):
    """Ensure every vouchable row in RA-1, J2, and K1 has a generated source PDF with highlight metadata."""
    client_name = data.get("meta", {}).get("client_name", "Client Limited")
    eng_dir = EVIDENCE_DIR / engagement_id
    eng_dir.mkdir(parents=True, exist_ok=True)

    # RA-1 invoices
    for row in data.get("ra_1", {}).get("rows", []):
        ev_id = row.get("evidence_id")
        if not ev_id:
            continue
        ev_full_id = f"{engagement_id}__{ev_id}"
        fname = f"{row['test_type']}_Invoice_{row['invoice_no']}.pdf"
        fpath = eng_dir / fname
        hkd = round(float(row["orig_amount"]) * float(row["fx_rate"]), 2)
        highlights = generate_invoice_pdf(
            fpath,
            doc_kind=row["test_type"],
            invoice_no=row["invoice_no"],
            date_str=row["date"],
            counterparty=row["counterparty"],
            client_name=client_name,
            ccy=row["ccy"],
            fx_rate=float(row["fx_rate"]),
            orig_amount=float(row["orig_amount"]),
            hkd_amount=hkd,
        )
        save_evidence_doc(
            ev_id=ev_full_id,
            engagement_id=engagement_id,
            doc_type=f"{row['test_type']} Invoice PDF",
            wp_ref="RA-1",
            row_id=row["id"],
            filename=fname,
            file_path=str(fpath),
            extracted={
                "date": row["date"],
                "counterparty": row["counterparty"],
                "invoice_no": row["invoice_no"],
                "ccy": row["ccy"],
                "fx_rate": float(row["fx_rate"]),
                "orig_amount": float(row["orig_amount"]),
                "hkd_amount": hkd,
                "confidence": 99.4,
            },
            highlights=highlights,
        )

    # J2 trade receivables invoices
    for row in data.get("j2", {}).get("rows", []):
        ev_id = row.get("evidence_id")
        if not ev_id:
            continue
        ev_full_id = f"{engagement_id}__{ev_id}"
        fname = f"AR_Invoice_{row['invoice_no']}.pdf"
        fpath = eng_dir / fname
        hkd = round(float(row["orig_amount"]) * float(row["fx_rate"]), 2)
        highlights = generate_invoice_pdf(
            fpath,
            doc_kind="Sales",
            invoice_no=row["invoice_no"],
            date_str=row["date"],
            counterparty=row["counterparty"],
            client_name=client_name,
            ccy=row["ccy"],
            fx_rate=float(row["fx_rate"]),
            orig_amount=float(row["orig_amount"]),
            hkd_amount=hkd,
            settlement_note=f"Subsequent Settlement Tracking: {row.get('subsequent_status', 'Verified')}",
        )
        save_evidence_doc(
            ev_id=ev_full_id,
            engagement_id=engagement_id,
            doc_type="Receivable Sales Invoice PDF",
            wp_ref="J2",
            row_id=row["id"],
            filename=fname,
            file_path=str(fpath),
            extracted={
                "date": row["date"],
                "counterparty": row["counterparty"],
                "invoice_no": row["invoice_no"],
                "ccy": row["ccy"],
                "fx_rate": float(row["fx_rate"]),
                "orig_amount": float(row["orig_amount"]),
                "hkd_amount": hkd,
                "confidence": 99.2,
            },
            highlights=highlights,
        )

    # K1 bank statements
    for row in data.get("k1", {}).get("rows", []):
        ev_id = row.get("evidence_id")
        if not ev_id:
            continue
        ev_full_id = f"{engagement_id}__{ev_id}"
        safe_acc = "".join(ch if ch.isalnum() else "_" for ch in row["invoice_no"])[:26]
        fname = f"Bank_Statement_{safe_acc}.pdf"
        fpath = eng_dir / fname
        hkd = round(float(row["orig_amount"]) * float(row["fx_rate"]), 2)
        highlights = generate_bank_statement_pdf(
            fpath,
            bank_name=row["counterparty"],
            account_no=row["invoice_no"],
            client_name=client_name,
            as_at_date=row["date"],
            ccy=row["ccy"],
            fx_rate=float(row["fx_rate"]),
            closing_balance=float(row["orig_amount"]),
            hkd_amount=hkd,
        )
        save_evidence_doc(
            ev_id=ev_full_id,
            engagement_id=engagement_id,
            doc_type="Bank Statement & Confirmation PDF",
            wp_ref="K1",
            row_id=row["id"],
            filename=fname,
            file_path=str(fpath),
            extracted={
                "date": row["date"],
                "counterparty": f"{row['counterparty']} — {row['invoice_no']}",
                "invoice_no": row["invoice_no"],
                "ccy": row["ccy"],
                "fx_rate": float(row["fx_rate"]),
                "orig_amount": float(row["orig_amount"]),
                "hkd_amount": hkd,
                "confidence": 99.7,
            },
            highlights=highlights,
        )
