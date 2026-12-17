import React from 'react';
import { ShieldAlert, ShieldCheck, Wrench, ArrowRight } from 'lucide-react';
import { fmtHKD, fmtInt } from '../../api';
import WPHeader from './WPHeader';

export default function IndexSchedule({ engagement, onJumpWP, onRunQC, onAutoFix }) {
  const { data, computed, qc } = engagement;
  const schedStatus = qc.schedule_status || {};

  const rows = [
    { id: 'B1-B4', title: 'Client Acceptance, KYC / AML & SCR (Cap. 615)', metric: data.b1_aml?.pep_sanctions_status || 'CLEAR', summary: `CDD: ${data.b1_aml?.cdd_completed ? 'Done' : 'Pending'} · SCR: ${data.b1_aml?.scr_verified ? 'Verified' : 'Pending'} · Engagement Letter: ${data.b1_aml?.engagement_letter_signed ? 'Signed' : 'Pending'}` },
    { id: 'C3', title: 'Audit Planning Memorandum (HKSA 300)', metric: `Budget: HK$${fmtHKD(data.c3.b7_budget_hkd)}`, summary: `${data.c3.b9_activity_status} · ${data.c3.b7_chargeable_code}` },
    { id: 'C8', title: 'Audit Materiality Calculator (HKSA 320)', metric: `HK$${fmtInt(computed.c8.overall_materiality)}`, summary: `${data.c8.turnover_pct}% Turnover · Perf Mat HK$${fmtInt(computed.c8.performance_materiality)}` },
    { id: 'A4', title: 'Adjusted Balance Sheet (Lead)', metric: `HK$${fmtHKD(computed.a4.net_assets_final_2026)}`, summary: computed.a4.is_net_liability ? 'Net Liabilities (Going Concern HKSA 570 Triggered)' : 'Net Assets Position' },
    { id: 'A4-1', title: 'Adjusted Profit & Loss (Lead)', metric: `HK$${fmtHKD(computed.a4_1.pat_final_2026)}`, summary: `Turnover HK$${fmtHKD(computed.a4_1.turnover_2026)} · GP ${computed.a4_1.gp_margin_2026.toFixed(2)}%` },
    { id: 'A3', title: 'Schedule of Audit Adjustments (PAJ)', metric: `HK$${fmtHKD(computed.a3.total_debit)}`, summary: `${computed.a3.entries.length} PAJ journal(s) posted to A4 / A4-1 / P1` },
    { id: 'A3-1', title: 'Summary of Unadjusted Misstatements (SUM — HKSA 450)', metric: `HK$${fmtHKD(computed.a3_1_sum.pl_net)}`, summary: `${computed.a3_1_sum.item_count} item(s) · ${computed.a3_1_sum.verdict}` },
    { id: 'A2', title: 'HK Profits Tax Computation (8.25% Two-Tiered)', metric: `HK$${fmtInt(computed.a2.final_tax_ya)}`, summary: `Assessable HK$${fmtInt(computed.a2.assessable_profit)} · Demand Note HK$${fmtInt(computed.a2.total_demand_note)}` },
    { id: 'A2-1', title: 'Cap. 622 s.359 Monitor, DIPN 21 Offshore & FSIE', metric: `Rev ${computed.s359.revenue_util_pct}% / Cap`, summary: `s.359: ${computed.s359.criteria_met}/3 criteria · DIPN 21: ${computed.a2_1_tax.offshore_yes_count}/${computed.a2_1_tax.offshore_total_factors}` },
    { id: 'J2', title: 'Trade Receivables & Subsequent Settlement', metric: `HK$${fmtHKD(computed.j2.total_2026)}`, summary: `${computed.j2.rows.length} ledger rows · Split-Screen PDF Vouching` },
    { id: 'J3', title: 'Trade Deposits Paid', metric: `HK$${fmtHKD(computed.j3.total_2026)}`, summary: data.j3.workdone },
    { id: 'J4', title: 'Other Receivables & Security Deposits', metric: `HK$${fmtHKD(computed.j4.total_2026)}`, summary: data.j4.workdone },
    { id: 'K1', title: 'Cash & Bank Balances', metric: `HK$${fmtHKD(computed.k1.total_2026)}`, summary: `${computed.k1.rows.length} accounts (Bank A / Bank B) · Split-Screen Bank Stmt Vouching` },
    { id: 'L7', title: 'Trade Payables', metric: `HK$${fmtHKD(computed.l7.total_2026)}`, summary: `Header Index: ${data.header_indices.L7} · ${data.l7.workdone}` },
    { id: 'L7-1', title: 'Search for Unrecorded Liabilities (SURL — HKSA 500)', metric: `${computed.l7_1_surl.exception_count} Flag(s)`, summary: `Scanned ${computed.l7_1_surl.total_scanned} post-YE payments ≥ HK$${fmtInt(computed.c8.clearly_trivial)}` },
    { id: 'L6', title: 'Trade Deposits Received (Contract Liabilities)', metric: `HK$${fmtHKD(computed.l6.total_2026)}`, summary: data.l6.workdone },
    { id: 'L8', title: 'Amount Due to a Director & Going Concern', metric: `HK$${fmtHKD(computed.l8.closing_2026)}`, summary: data.l8.financial_support_letter_signed ? 'Financial Support Letter Signed (HKSA 570)' : 'PENDING Financial Support Letter' },
    { id: 'L4', title: 'Accrued Expenses', metric: `HK$${fmtHKD(computed.l4.total_2026)}`, summary: data.l4.workdone },
    { id: 'P1', title: 'Profits Tax Payable Roll-Forward', metric: `HK$${fmtHKD(computed.p1.cf_2026)}`, summary: `Header Index: ${data.header_indices.P1} · B/F + Provision - IRD Paid` },
    { id: 'O1', title: 'Share Capital & Statutory Records (Cap. 622)', metric: `HK$${fmtHKD(computed.a4.share_capital_2026)}`, summary: `${data.o1.shares_issued} · ${data.o1.sole_shareholder}` },
    { id: 'RA', title: 'Revenue & Purchases Concentration Analysis', metric: `HK$${fmtHKD(computed.ra.total_turnover)}`, summary: `Top Cust: ${computed.ra.top_customer?.share_pct || 0}% · Top Supp: ${computed.ra.top_supplier?.share_pct || 0}%` },
    { id: 'RA-1', title: 'Sales & Purchases 3-Way Vouching Table', metric: `${computed.ra_1.sales_coverage_pct}% / ${computed.ra_1.purch_coverage_pct}%`, summary: `${computed.ra_1.rows.length} sampled vouchers · Split-Screen PDF Vouching` },
    { id: 'RA-2', title: 'Year-End Sales & Purchases Cut-Off (±15 Days)', metric: `${computed.ra_2_cutoff.exception_count} Exc`, summary: `Tested ${computed.ra_2_cutoff.total_tested} B/L & AWB vouchers + L6 deferred advances` },
    { id: 'Q1-Q5', title: 'Operating Expenses, Freight, Interest & FX', metric: `HK$${fmtHKD(computed.q_expenses.opex_total_2026)}`, summary: `Exempt Bank Interest HK$${fmtHKD(computed.q_expenses.bank_interest_2026)}` },
    { id: 'RPT', title: 'Related Party Transactions (SME-FRS Sec. 20)', metric: `${data.rpt.rows.length} Parties`, summary: `${data.rpt.statutory_exemption_section}` },
  ];

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="INDEX"
        subject="Audit Program Management (APM) Index & Partner QC Gatekeeper"
        onUpdateData={() => {}}
      />

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">FY2026 Turnover</div>
            <div className="summary-tile-val">HK${fmtHKD(computed.a4_1.turnover_2026, { decimals: 0 })}</div>
            <div className="summary-tile-sub">GP Margin {computed.a4_1.gp_margin_2026.toFixed(2)}%</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Profit Before Tax / Tax</div>
            <div className="summary-tile-val">HK${fmtHKD(computed.a4_1.pbt_final_2026, { decimals: 0 })}</div>
            <div className="summary-tile-sub">HK Profits Tax (8.25%): HK${fmtInt(computed.a2.final_tax_ya)}</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">
              {computed.a4.is_net_liability ? 'Total Net Liabilities' : 'Total Net Assets'}
            </div>
            <div
              className="summary-tile-val"
              style={{ color: computed.a4.is_net_liability ? '#be123c' : '#0f766e' }}
            >
              HK${fmtHKD(computed.a4.net_assets_final_2026)}
            </div>
            <div className="summary-tile-sub">BS Check: HK${fmtHKD(computed.a4.bs_check_final)}</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Partner QC Gatekeeper</div>
            <div
              className="summary-tile-val"
              style={{ color: qc.failed_count > 0 ? '#b45309' : '#0f766e' }}
            >
              {qc.passed_count} / {qc.total_checks} Passed
            </div>
            <div className="summary-tile-sub">
              {qc.failed_count > 0 ? `${qc.critical_count} Critical · ${qc.high_count} High` : 'Cleared for Partner Sign-Off'}
            </div>
          </div>
        </div>

        <div className="section-bar">
          <h2>1. Dynamically Linked Working Paper Binder Index</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={onRunQC}>
            {qc.failed_count > 0 ? <ShieldAlert size={13} /> : <ShieldCheck size={13} />}
            Open Full Partner QC Report
          </button>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Index</th>
                <th>Schedule Title</th>
                <th className="num">FY2026 Key Metric</th>
                <th>Audit Workdone Summary</th>
                <th>Partner QC</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => {
                const sev = schedStatus[r.id];
                return (
                  <tr key={r.id} className="clickable-row" onClick={() => onJumpWP(r.id)}>
                    <td>
                      <span className="wp-link">{r.id}</span>
                    </td>
                    <td style={{ fontWeight: 700 }}>{r.title}</td>
                    <td className="num" style={{ fontWeight: 600 }}>{r.metric}</td>
                    <td style={{ color: '#475569' }}>{r.summary}</td>
                    <td>
                      <span className={`pill ${sev ? sev.toLowerCase() : 'pass'}`}>
                        {sev ? `${sev} EXC` : 'PASSED'}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="section-bar" style={{ marginTop: 24 }}>
          <h2>2. Automated Partner QC Gatekeeper Checklist ({qc.passed_count}/{qc.total_checks})</h2>
          {qc.failed_count > 0 && (
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('ALL')}>
              <Wrench size={12} /> Auto-Remediate All ({qc.failed_count})
            </button>
          )}
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Rule</th>
                <th>WP</th>
                <th>Status</th>
                <th>Diagnostic Finding</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {qc.checks.map((chk) => (
                <tr key={chk.id}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}>{chk.id}</td>
                  <td>
                    <button type="button" className="wp-link" onClick={() => onJumpWP(chk.primary_wp)}>
                      {chk.primary_wp}
                    </button>
                  </td>
                  <td>
                    <span className={`pill ${chk.status === 'PASSED' ? 'pass' : chk.severity.toLowerCase()}`}>
                      {chk.status === 'PASSED' ? 'PASSED' : chk.severity}
                    </span>
                  </td>
                  <td>{chk.message}</td>
                  <td>
                    <div style={{ display: 'flex', gap: 5 }}>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        onClick={() => onJumpWP(chk.primary_wp)}
                      >
                        Open <ArrowRight size={11} />
                      </button>
                      {chk.status === 'FAILED' && chk.can_autofix && (
                        <button
                          type="button"
                          className="btn btn-primary btn-sm"
                          onClick={() => onAutoFix(chk.id)}
                        >
                          Fix
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
