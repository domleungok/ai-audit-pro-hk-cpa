"""Reactive HK CPA accounting, materiality, and two-tiered Profits Tax calculation engine."""
from typing import Any


def _r2(val: float) -> float:
    return round(float(val or 0.0), 2)


def _r0(val: float) -> float:
    return round(float(val or 0.0), 0)


def _row_hkd(row: dict) -> float:
    if row.get("hkd_override") is not None:
        return _r2(row["hkd_override"])
    return _r2(float(row.get("orig_amount") or 0.0) * float(row.get("fx_rate") or 1.0))


def compute_engagement(data: dict) -> dict[str, Any]:
    """
    Compute all dynamically linked HK CPA schedules from the raw engagement data.
    Returns a 'computed' summary object containing exact calculated figures for
    J2-J4, K1, L4-L8, O1, P1, RA, RA-1, Q1-Q5, A2, A3, A4, A4-1, and C8.
    """
    # 1. Supporting Asset Schedules (J2, J3, J4, K1)
    def sum_schedule(key: str):
        rows = data.get(key, {}).get("rows", [])
        out_rows = []
        tot_26 = 0.0
        tot_25 = 0.0
        for row in rows:
            hkd_26 = _row_hkd(row)
            hkd_25 = _r2(row.get("fy2025_hkd", 0.0))
            tot_26 = _r2(tot_26 + hkd_26)
            tot_25 = _r2(tot_25 + hkd_25)
            out_rows.append({**row, "fy2026_hkd": hkd_26, "fy2025_hkd": hkd_25})
        return {"rows": out_rows, "total_2026": tot_26, "total_2025": tot_25}

    j2 = sum_schedule("j2")
    j3 = sum_schedule("j3")
    j4 = sum_schedule("j4")
    k1 = sum_schedule("k1")

    # 2. Supporting Liability Schedules (L7, L6, L4, L8)
    l7 = sum_schedule("l7")
    l6 = sum_schedule("l6")
    l4 = sum_schedule("l4")

    l8_raw = data.get("l8", {})
    l8_26 = _r2(
        float(l8_raw.get("opening_2026", 0.0))
        + float(l8_raw.get("advances_2026", 0.0))
        - abs(float(l8_raw.get("repayments_2026", 0.0)))
    )
    l8_25 = _r2(
        float(l8_raw.get("opening_2025", 0.0))
        + float(l8_raw.get("advances_2025", 0.0))
        - abs(float(l8_raw.get("repayments_2025", 0.0)))
    )

    # 3. Revenue & Purchases Concentration (RA)
    ra_raw = data.get("ra", {})
    customers = []
    turnover_26 = 0.0
    for c in ra_raw.get("customers", []):
        hkd = _row_hkd(c)
        turnover_26 = _r2(turnover_26 + hkd)
        customers.append({**c, "hkd_amount": hkd})
    for c in customers:
        c["share_pct"] = _r2((c["hkd_amount"] / turnover_26 * 100.0) if turnover_26 else 0.0)

    suppliers = []
    purchases_26 = 0.0
    for s in ra_raw.get("suppliers", []):
        hkd = _row_hkd(s)
        purchases_26 = _r2(purchases_26 + hkd)
        suppliers.append({**s, "hkd_amount": hkd})
    for s in suppliers:
        s["share_pct"] = _r2((s["hkd_amount"] / purchases_26 * 100.0) if purchases_26 else 0.0)

    # 4. RA-1 Vouching Coverage
    ra1_rows = []
    sales_sample_total = 0.0
    purch_sample_total = 0.0
    sales_all_vouched = True
    purch_all_vouched = True
    for r in data.get("ra_1", {}).get("rows", []):
        hkd = _row_hkd(r)
        all_yes = bool(r.get("vouch_inv")) and bool(r.get("vouch_settle")) and bool(r.get("vouch_gl"))
        if r.get("test_type") == "Sales":
            sales_sample_total = _r2(sales_sample_total + hkd)
            if not all_yes:
                sales_all_vouched = False
        else:
            purch_sample_total = _r2(purch_sample_total + hkd)
            if not all_yes:
                purch_all_vouched = False
        ra1_rows.append({**r, "hkd_amount": hkd, "all_yes": all_yes})

    sales_cov_pct = _r2((sales_sample_total / turnover_26 * 100.0) if turnover_26 else 0.0)
    purch_cov_pct = _r2((purch_sample_total / purchases_26 * 100.0) if purchases_26 else 0.0)

    # 5. Q1-Q5 Operating Expenses, Bank Interest & FX (linked to L4 where applicable)
    l4_map = {row["id"]: row["fy2026_hkd"] for row in l4["rows"]}
    q_rows = []
    bank_interest_26 = 0.0
    fx_net_26 = 0.0
    opex_total_26 = 0.0
    opex_total_25 = 0.0
    for q in data.get("q_expenses", {}).get("rows", []):
        linked_id = q.get("linked_l4_id")
        val_26 = l4_map[linked_id] if linked_id and linked_id in l4_map else _r2(q.get("fy2026_hkd", 0.0))
        val_25 = _r2(q.get("fy2025_hkd", 0.0))
        cat = q.get("category", "expense")
        if cat == "other_income":
            bank_interest_26 = _r2(bank_interest_26 + val_26)
        elif cat == "fx":
            fx_net_26 = _r2(fx_net_26 + val_26)
        else:
            opex_total_26 = _r2(opex_total_26 + val_26)
            opex_total_25 = _r2(opex_total_25 + val_25)
        q_rows.append({**q, "fy2026_hkd": val_26, "fy2025_hkd": val_25})

    fx_gain_26 = fx_net_26 if fx_net_26 > 0 else 0.0
    fx_loss_26 = abs(fx_net_26) if fx_net_26 < 0 else 0.0
    if fx_loss_26 > 0:
        opex_total_26 = _r2(opex_total_26 + fx_loss_26)

    # 6. A4-1 Unadjusted P&L
    gp_26 = _r2(turnover_26 - purchases_26)
    gp_margin_26 = _r2((gp_26 / turnover_26 * 100.0) if turnover_26 else 0.0)
    other_rev_26 = _r2(bank_interest_26 + fx_gain_26)
    pbt_unadj_26 = _r2(gp_26 + other_rev_26 - opex_total_26)

    # 7. A2 Hong Kong Profits Tax Computation (8.25% / 16.5% Two-Tiered Logic)
    a2_raw = data.get("a2", {})
    add_backs_total = _r0(sum(float(x.get("amount", 0.0)) for x in a2_raw.get("add_backs", [])))
    other_ded_total = _r0(sum(float(x.get("amount", 0.0)) for x in a2_raw.get("other_deductions", [])))
    exempt_interest_ded = _r0(bank_interest_26) if a2_raw.get("exempt_bank_interest_deduct", True) else 0.0

    assessable_profit = max(0.0, _r0(pbt_unadj_26) + add_backs_total - exempt_interest_ded - other_ded_total)

    has_connected = bool(a2_raw.get("has_connected_entities_s1", False))
    if has_connected:
        tier1_base = 0.0
        tier1_tax = 0.0
        tier2_base = assessable_profit
        tier2_tax = _r0(tier2_base * 0.165)
    else:
        tier1_base = min(assessable_profit, 2000000.0)
        tier1_tax = _r0(tier1_base * 0.0825)
        tier2_base = max(0.0, assessable_profit - 2000000.0)
        tier2_tax = _r0(tier2_base * 0.165)

    gross_tax = _r0(tier1_tax + tier2_tax)
    red_rate = float(a2_raw.get("one_off_reduction_rate", 100.0)) / 100.0
    red_cap = float(a2_raw.get("one_off_reduction_cap", 3000.0))
    one_off_reduction = min(_r0(gross_tax * red_rate), red_cap) if gross_tax > 0 else 0.0
    final_tax_ya = max(0.0, _r0(gross_tax - one_off_reduction))
    prov_paid = float(a2_raw.get("provisional_tax_paid", 0.0))
    balance_final_tax = _r0(final_tax_ya - prov_paid)

    # Next Year Provisional Tax (without one-off reduction)
    next_prov_tax = gross_tax
    total_demand_note = _r0(balance_final_tax + next_prov_tax)

    a2_computed = {
        "pbt": pbt_unadj_26,
        "add_backs_total": add_backs_total,
        "exempt_interest_ded": exempt_interest_ded,
        "other_deductions_total": other_ded_total,
        "assessable_profit": assessable_profit,
        "has_connected_entities_s1": has_connected,
        "tier1_base": tier1_base,
        "tier1_rate": 8.25,
        "tier1_tax": tier1_tax,
        "tier2_base": tier2_base,
        "tier2_rate": 16.5,
        "tier2_tax": tier2_tax,
        "gross_tax": gross_tax,
        "one_off_reduction": one_off_reduction,
        "final_tax_ya": final_tax_ya,
        "provisional_tax_paid": prov_paid,
        "balance_final_tax": balance_final_tax,
        "next_provisional_tax": next_prov_tax,
        "total_demand_note": total_demand_note,
    }

    # 8. A3 Audit Adjustments (PAJ)
    a3_entries = []
    total_debit = 0.0
    total_credit = 0.0
    pl_tax_adj = 0.0
    pl_other_adj = 0.0
    bs_adj_by_line = {
        "trade_receivables": 0.0,
        "trade_deposits_paid": 0.0,
        "other_receivables": 0.0,
        "cash": 0.0,
        "trade_payables": 0.0,
        "trade_deposits_received": 0.0,
        "director_account": 0.0,
        "accrued_expenses": 0.0,
        "tax_payable": 0.0,
    }
    for entry in data.get("a3", {}).get("entries", []):
        amt = _r2(final_tax_ya if entry.get("auto_linked_a2") else float(entry.get("amount", 0.0)))
        debit = _r2(float(entry.get("debit_override", amt)))
        credit = _r2(float(entry.get("credit_override", amt)))
        total_debit = _r2(total_debit + debit)
        total_credit = _r2(total_credit + credit)
        target_pl = entry.get("target_pl_line")
        target_bs = entry.get("target_bs_line")
        pl_eff = 0.0
        if target_pl == "taxation":
            pl_eff = -debit
            pl_tax_adj = _r2(pl_tax_adj + pl_eff)
        elif target_pl == "opex":
            pl_eff = -debit
            pl_other_adj = _r2(pl_other_adj + pl_eff)
        elif target_pl == "revenue":
            pl_eff = credit
            pl_other_adj = _r2(pl_other_adj + pl_eff)

        if target_bs in bs_adj_by_line:
            if target_bs in ("trade_receivables", "trade_deposits_paid", "other_receivables", "cash"):
                bs_adj_by_line[target_bs] = _r2(bs_adj_by_line[target_bs] + debit)
            else:
                bs_adj_by_line[target_bs] = _r2(bs_adj_by_line[target_bs] + credit)

        a3_entries.append({**entry, "amount": amt, "debit": debit, "credit": credit, "pl_effect": pl_eff})

    # 9. Complete A4-1 (Adjusted P&L)
    pbt_final_26 = _r2(pbt_unadj_26 + pl_other_adj)
    tax_final_26 = _r2(pl_tax_adj)
    pat_unadj_26 = pbt_unadj_26
    pat_final_26 = _r2(pbt_final_26 + tax_final_26)

    comp = data.get("a4_1_comparatives", {})
    turn_25 = _r2(comp.get("turnover_2025", 0.0))
    purch_25 = _r2(comp.get("purchases_2025", 0.0))
    gp_25 = _r2(turn_25 + purch_25)
    gp_margin_25 = _r2((gp_25 / turn_25 * 100.0) if turn_25 else 0.0)
    other_rev_25 = _r2(comp.get("bank_interest_2025", 0.0) + comp.get("fx_gain_2025", 0.0))
    fx_loss_25 = sum(q["fy2025_hkd"] for q in q_rows if q.get("category") == "fx" and q["fy2025_hkd"] < 0)
    tot_opex_25 = _r2(-(opex_total_25 + abs(fx_loss_25) + abs(float(comp.get("opening_bank_fee_2025", 0.0)))))
    pbt_25 = _r2(gp_25 + other_rev_25 + tot_opex_25)
    tax_25 = _r2(comp.get("taxation_2025", 0.0))
    pat_25 = _r2(pbt_25 + tax_25)

    # 10. P1 Profits Tax Payable Roll-forward
    p1_raw = data.get("p1", {})
    p1_bf_26 = _r2(p1_raw.get("bf_2026", 0.0))
    p1_paid_26 = _r2(p1_raw.get("paid_2026", 0.0))
    p1_unadj_26 = _r2(p1_bf_26 + p1_paid_26)
    p1_prov_26 = _r2(abs(tax_final_26))
    p1_cf_26 = _r2(p1_bf_26 + p1_prov_26 + p1_paid_26)
    p1_cf_25 = _r2(
        float(p1_raw.get("bf_2025", 0.0))
        + float(p1_raw.get("provision_2025", 0.0))
        + float(p1_raw.get("paid_2025", 0.0))
    )

    # 11. A4 Adjusted Balance Sheet
    a4_ex = data.get("a4_extra", {})
    ppe_26 = _r2(a4_ex.get("plant_and_equipment_2026", 0.0))
    ppe_25 = _r2(a4_ex.get("plant_and_equipment_2025", 0.0))

    ca_unadj_26 = _r2(j2["total_2026"] + j3["total_2026"] + j4["total_2026"] + k1["total_2026"])
    ca_adj_26 = _r2(
        bs_adj_by_line["trade_receivables"]
        + bs_adj_by_line["trade_deposits_paid"]
        + bs_adj_by_line["other_receivables"]
        + bs_adj_by_line["cash"]
    )
    ca_final_26 = _r2(ca_unadj_26 + ca_adj_26)
    ca_25 = _r2(j2["total_2025"] + j3["total_2025"] + j4["total_2025"] + k1["total_2025"])

    cl_unadj_26 = _r2(l7["total_2026"] + l6["total_2026"] + l8_26 + l4["total_2026"] + p1_unadj_26)
    cl_adj_26 = _r2(
        bs_adj_by_line["trade_payables"]
        + bs_adj_by_line["trade_deposits_received"]
        + bs_adj_by_line["director_account"]
        + bs_adj_by_line["accrued_expenses"]
        + bs_adj_by_line["tax_payable"]
    )
    cl_final_26 = _r2(cl_unadj_26 + cl_adj_26)
    cl_25 = _r2(l7["total_2025"] + l6["total_2025"] + l8_25 + l4["total_2025"] + p1_cf_25)

    nca_unadj_26 = _r2(ca_unadj_26 - cl_unadj_26)
    nca_adj_26 = _r2(ca_adj_26 - cl_adj_26)
    nca_final_26 = _r2(ca_final_26 - cl_final_26)
    nca_25 = _r2(ca_25 - cl_25)

    net_assets_unadj_26 = _r2(ppe_26 + nca_unadj_26)
    net_assets_adj_26 = _r2(nca_adj_26)
    net_assets_final_26 = _r2(ppe_26 + nca_final_26)
    net_assets_25 = _r2(ppe_25 + nca_25)

    o1_raw = data.get("o1", {})
    sc_26 = _r2(o1_raw.get("share_capital_2026", 10000.0))
    sc_25 = _r2(o1_raw.get("share_capital_2025", 10000.0))
    accum_bf_26 = _r2(a4_ex.get("accumulated_losses_bf_2026", 0.0))
    accum_bf_25 = _r2(a4_ex.get("accumulated_losses_bf_2025", 0.0))

    eq_unadj_26 = _r2(sc_26 + accum_bf_26 + pat_unadj_26)
    eq_adj_26 = _r2(pl_other_adj + pl_tax_adj)
    eq_final_26 = _r2(sc_26 + accum_bf_26 + pat_final_26)
    eq_25 = _r2(sc_25 + accum_bf_25 + pat_25)

    bs_check_unadj = _r2(net_assets_unadj_26 - eq_unadj_26)
    bs_check_final = _r2(net_assets_final_26 - eq_final_26)
    bs_check_25 = _r2(net_assets_25 - eq_25)

    # 12. C8 Materiality Calculator & Guardrails
    c8_raw = data.get("c8", {})
    policy_tiers = [
        {"label": "HK$0 to HK$7.5m", "min": 0, "max": 7500000, "pct": 3.0, "range": "HK$1 – HK$225k"},
        {"label": "HK$7.5m to HK$15m", "min": 7500000, "max": 15000000, "pct": 2.5, "range": "HK$225k – HK$375k"},
        {"label": "HK$15m to HK$30m", "min": 15000000, "max": 30000000, "pct": 2.0, "range": "HK$375k – HK$600k"},
        {"label": "HK$30m to HK$50m", "min": 30000000, "max": 50000000, "pct": 1.5, "range": "HK$600k – HK$750k"},
        {"label": "Over HK$50m", "min": 50000000, "max": float("inf"), "pct": 1.0, "range": "Over HK$750k"},
    ]
    applicable_tier = policy_tiers[-1]
    for tier in policy_tiers:
        if tier["min"] <= turnover_26 < tier["max"]:
            applicable_tier = tier
            break

    gross_assets_26 = _r2(ppe_26 + ca_final_26)
    turn_pct = float(c8_raw.get("turnover_pct", applicable_tier["pct"]))
    ga_pct = float(c8_raw.get("gross_assets_pct", 3.0))
    pbt_pct = float(c8_raw.get("pbt_pct", 10.0))

    mat_turnover = round(turnover_26 * (turn_pct / 100.0), -2)
    mat_ga = round(gross_assets_26 * (ga_pct / 100.0), -2)
    mat_pbt = round(abs(pbt_final_26) * (pbt_pct / 100.0), -2)

    primary = c8_raw.get("primary_benchmark", "turnover")
    if primary == "gross_assets":
        overall_mat = mat_ga
    elif primary == "pbt":
        overall_mat = mat_pbt
    else:
        overall_mat = mat_turnover

    perf_pct = float(c8_raw.get("performance_pct", 75.0))
    triv_pct = float(c8_raw.get("trivial_pct", 5.0))
    perf_mat = round(overall_mat * (perf_pct / 100.0), -2)
    trivial_mat = round(overall_mat * (triv_pct / 100.0), -2)

    mat_exceeds_pbt = pbt_final_26 > 0 and overall_mat > pbt_final_26
    tier_policy_breach = primary == "turnover" and turn_pct > applicable_tier["pct"] + 0.001

    # 13. Cap. 622 s.359 SME-FRS Reporting Exemption Threshold Monitor (Schedule 3)
    a2_1_raw = data.get("a2_1_tax_compliance", {})
    avg_employees = int(a2_1_raw.get("average_employees", 0) or 0)
    rev_limit = 100000000.0
    asset_limit = 100000000.0
    emp_limit = 100
    rev_ok = turnover_26 <= rev_limit
    asset_ok = gross_assets_26 <= asset_limit
    emp_ok = avg_employees <= emp_limit
    criteria_met = int(rev_ok) + int(asset_ok) + int(emp_ok)
    rev_util_pct = _r2((turnover_26 / rev_limit * 100.0) if rev_limit else 0.0)
    asset_util_pct = _r2((gross_assets_26 / asset_limit * 100.0) if asset_limit else 0.0)
    s359_eligible = criteria_met >= 2
    s359_approaching = rev_util_pct >= 75.0 or asset_util_pct >= 75.0

    # 14. A3-1 Summary of Unadjusted Misstatements (SUM — HKSA 450)
    sum_items = data.get("a3_1_sum", {}).get("items", [])
    sum_asset_net = _r2(sum(float(x.get("asset_effect", 0.0)) for x in sum_items))
    sum_liab_net = _r2(sum(float(x.get("liability_effect", 0.0)) for x in sum_items))
    sum_pl_net = _r2(sum(float(x.get("pl_effect", 0.0)) for x in sum_items))
    sum_pl_abs = _r2(sum(abs(float(x.get("pl_effect", 0.0))) for x in sum_items))
    sum_exceeds_overall = overall_mat > 0 and abs(sum_pl_net) > overall_mat
    sum_exceeds_perf = perf_mat > 0 and sum_pl_abs > perf_mat

    # 15. RA-2 Cut-Off Testing & L7-1 SURL Metrics
    cutoff_rows = data.get("ra_2_cutoff", {}).get("rows", [])
    cutoff_exceptions = [r for r in cutoff_rows if r.get("recorded_period") != r.get("correct_period")]

    surl_rows = data.get("l7_1_surl", {}).get("rows", [])
    surl_exceptions = [
        r
        for r in surl_rows
        if r.get("service_period") == "FY2026" and not r.get("accrued_in_fy26") and float(r.get("amount_hkd", 0.0)) >= trivial_mat
    ]

    # 16. A2-1 DIPN 21 Offshore Score & FSIE Passive Income Sum
    dipn_factors = a2_1_raw.get("dipn21_factors", [])
    offshore_yes = sum(1 for f in dipn_factors if f.get("supports_offshore"))
    offshore_score_pct = _r2((offshore_yes / len(dipn_factors) * 100.0) if dipn_factors else 0.0)
    fsie_total_passive = _r2(
        float(a2_1_raw.get("fsie_foreign_dividends", 0.0))
        + float(a2_1_raw.get("fsie_foreign_interest", 0.0))
        + float(a2_1_raw.get("fsie_foreign_disposal_gain", 0.0))
        + float(a2_1_raw.get("fsie_foreign_ip_income", 0.0))
    )

    return {
        "j2": j2,
        "j3": j3,
        "j4": j4,
        "k1": k1,
        "l7": l7,
        "l6": l6,
        "l4": l4,
        "l8": {"closing_2026": l8_26, "closing_2025": l8_25},
        "p1": {
            "bf_2026": p1_bf_26,
            "provision_2026": p1_prov_26,
            "paid_2026": p1_paid_26,
            "unadj_2026": p1_unadj_26,
            "cf_2026": p1_cf_26,
            "cf_2025": p1_cf_25,
        },
        "ra": {
            "customers": customers,
            "suppliers": suppliers,
            "total_turnover": turnover_26,
            "total_purchases": purchases_26,
            "top_customer": customers[0] if customers else None,
            "top_supplier": suppliers[0] if suppliers else None,
        },
        "ra_1": {
            "rows": ra1_rows,
            "sales_sample_total": sales_sample_total,
            "purch_sample_total": purch_sample_total,
            "sales_coverage_pct": sales_cov_pct,
            "purch_coverage_pct": purch_cov_pct,
            "sales_all_vouched": sales_all_vouched,
            "purch_all_vouched": purch_all_vouched,
        },
        "q_expenses": {
            "rows": q_rows,
            "bank_interest_2026": bank_interest_26,
            "fx_net_2026": fx_net_26,
            "fx_gain_2026": fx_gain_26,
            "fx_loss_2026": fx_loss_26,
            "opex_total_2026": opex_total_26,
        },
        "a2": a2_computed,
        "a3": {
            "entries": a3_entries,
            "total_debit": total_debit,
            "total_credit": total_credit,
            "is_balanced": abs(total_debit - total_credit) < 0.01,
            "pl_tax_adj": pl_tax_adj,
            "pl_other_adj": pl_other_adj,
            "bs_adj_by_line": bs_adj_by_line,
        },
        "a4_1": {
            "turnover_2026": turnover_26,
            "purchases_2026": -purchases_26,
            "gross_profit_2026": gp_26,
            "gp_margin_2026": gp_margin_26,
            "bank_interest_2026": bank_interest_26,
            "fx_gain_2026": fx_gain_26,
            "other_revenue_2026": other_rev_26,
            "opex_total_2026": -opex_total_26,
            "pbt_unadj_2026": pbt_unadj_26,
            "pbt_adj_2026": pl_other_adj,
            "pbt_final_2026": pbt_final_26,
            "taxation_2026": tax_final_26,
            "pat_unadj_2026": pat_unadj_26,
            "pat_adj_2026": _r2(pl_other_adj + pl_tax_adj),
            "pat_final_2026": pat_final_26,
            "turnover_2025": turn_25,
            "purchases_2025": purch_25,
            "gross_profit_2025": gp_25,
            "gp_margin_2025": gp_margin_25,
            "other_revenue_2025": other_rev_25,
            "opex_total_2025": tot_opex_25,
            "pbt_2025": pbt_25,
            "taxation_2025": tax_25,
            "pat_2025": pat_25,
        },
        "a4": {
            "ppe_2026": ppe_26,
            "ppe_2025": ppe_25,
            "ca_unadj_2026": ca_unadj_26,
            "ca_adj_2026": ca_adj_26,
            "ca_final_2026": ca_final_26,
            "ca_2025": ca_25,
            "cl_unadj_2026": cl_unadj_26,
            "cl_adj_2026": cl_adj_26,
            "cl_final_2026": cl_final_26,
            "cl_2025": cl_25,
            "nca_unadj_2026": nca_unadj_26,
            "nca_adj_2026": nca_adj_26,
            "nca_final_2026": nca_final_26,
            "nca_2025": nca_25,
            "net_assets_unadj_2026": net_assets_unadj_26,
            "net_assets_adj_2026": net_assets_adj_26,
            "net_assets_final_2026": net_assets_final_26,
            "net_assets_2025": net_assets_25,
            "is_net_liability": net_assets_final_26 < 0,
            "share_capital_2026": sc_26,
            "share_capital_2025": sc_25,
            "accum_bf_2026": accum_bf_26,
            "accum_bf_2025": accum_bf_25,
            "eq_unadj_2026": eq_unadj_26,
            "eq_adj_2026": eq_adj_26,
            "eq_final_2026": eq_final_26,
            "eq_2025": eq_25,
            "bs_check_unadj": bs_check_unadj,
            "bs_check_final": bs_check_final,
            "bs_check_2025": bs_check_25,
            "gross_assets_2026": gross_assets_26,
        },
        "c8": {
            "policy_tiers": [
                {**t, "max": None if t["max"] == float("inf") else t["max"], "selected": t["label"] == applicable_tier["label"]}
                for t in policy_tiers
            ],
            "applicable_tier_label": applicable_tier["label"],
            "applicable_tier_pct": applicable_tier["pct"],
            "mat_turnover": mat_turnover,
            "mat_gross_assets": mat_ga,
            "mat_pbt": mat_pbt,
            "overall_materiality": overall_mat,
            "performance_materiality": perf_mat,
            "clearly_trivial": trivial_mat,
            "mat_exceeds_pbt": mat_exceeds_pbt,
            "tier_policy_breach": tier_policy_breach,
        },
        "s359": {
            "revenue": turnover_26,
            "revenue_limit": rev_limit,
            "revenue_util_pct": rev_util_pct,
            "revenue_ok": rev_ok,
            "assets": gross_assets_26,
            "assets_limit": asset_limit,
            "assets_util_pct": asset_util_pct,
            "assets_ok": asset_ok,
            "employees": avg_employees,
            "employees_limit": emp_limit,
            "employees_ok": emp_ok,
            "criteria_met": criteria_met,
            "eligible": s359_eligible,
            "approaching_warning": s359_approaching,
        },
        "a3_1_sum": {
            "item_count": len(sum_items),
            "asset_net": sum_asset_net,
            "liability_net": sum_liab_net,
            "pl_net": sum_pl_net,
            "pl_abs": sum_pl_abs,
            "exceeds_overall": sum_exceeds_overall,
            "exceeds_perf": sum_exceeds_perf,
            "verdict": "MATERIAL — ADJUSTMENT REQUIRED" if sum_exceeds_overall else ("REVIEW — EXCEEDS PERF. MATERIALITY" if sum_exceeds_perf else "IMMATERIAL — WAIVABLE UNDER HKSA 450"),
        },
        "ra_2_cutoff": {
            "total_tested": len(cutoff_rows),
            "exception_count": len(cutoff_exceptions),
            "exceptions": [r["invoice_no"] for r in cutoff_exceptions],
        },
        "l7_1_surl": {
            "total_scanned": len(surl_rows),
            "exception_count": len(surl_exceptions),
            "exceptions": [r["payee"] for r in surl_exceptions],
        },
        "a2_1_tax": {
            "offshore_yes_count": offshore_yes,
            "offshore_total_factors": len(dipn_factors),
            "offshore_score_pct": offshore_score_pct,
            "offshore_verdict": "Offshore Claim Feasible (Prepare IRD DIPN 21 Evidence Pack)" if offshore_score_pct >= 66.7 else "Onshore HK Profits Tax Recommended (High IRD Challenge Risk)",
            "fsie_total_passive": fsie_total_passive,
            "fsie_in_scope": bool(a2_1_raw.get("fsie_is_mne_group")) and fsie_total_passive > 0,
        },
    }
