import React from 'react';
import { AlertTriangle, CheckCircle2, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function A4BalanceSheet({ engagement, onUpdateData, onJumpWP, onAutoFix }) {
  const { data, computed } = engagement;
  const a4 = computed.a4;
  const adj = computed.a3.bs_adj_by_line;
  const bracketed = data.a4_extra?.display_net_liabilities_bracketed !== false;
  const isDeficit = a4.is_net_liability;

  const fmtSign = (val, isNetLine = false) => {
    if (isNetLine && val < 0 && !bracketed) {
      // Demonstrate the manual sign error when QC-04 hasn't been remediated yet
      return fmtHKD(Math.abs(val));
    }
    return fmtHKD(val);
  };

  const renderRow = (label, ref, unadj, adjRef, adjVal, fin, comp25) => {
    const yoy = fin - comp25;
    return (
      <tr key={label}>
        <td>{label}</td>
        <td>
          {ref ? (
            <button type="button" className="wp-link" onClick={() => onJumpWP(ref)}>
              {ref}
            </button>
          ) : (
            '—'
          )}
        </td>
        <td className={`num ${unadj < 0 ? 'num-neg' : ''}`}>{fmtHKD(unadj, { showDashForZero: true })}</td>
        <td>
          {adjRef ? (
            <button type="button" className="wp-link" onClick={() => onJumpWP('A3')}>
              {adjRef}
            </button>
          ) : (
            ''
          )}
        </td>
        <td className={`num ${adjVal < 0 ? 'num-neg' : ''}`}>{fmtHKD(adjVal, { showDashForZero: true })}</td>
        <td className={`num ${fin < 0 ? 'num-neg' : ''}`} style={{ fontWeight: 700 }}>
          {fmtHKD(fin, { showDashForZero: true })}
        </td>
        <td className={`num ${comp25 < 0 ? 'num-neg' : ''}`}>{fmtHKD(comp25, { showDashForZero: true })}</td>
        <td className={`num ${yoy < 0 ? 'num-neg' : ''}`}>{fmtHKD(yoy, { showDashForZero: true })}</td>
      </tr>
    );
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A4"
        subject={`Adjusted Balance Sheet as at ${data.meta.year_ended}`}
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {isDeficit && !bracketed && (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-04 Sign Convention Defect: Net Liabilities Displayed Without Negative Brackets</strong>
                Total Liabilities exceed Total Assets by <strong>HK${fmtHKD(Math.abs(a4.net_assets_final_2026))}</strong>.
                Under HK CPA standards, Net Liabilities and Shareholders&apos; Deficit MUST use bracketed negative signs{' '}
                <code>({fmtHKD(Math.abs(a4.net_assets_final_2026))})</code>.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-04')}>
              <Wrench size={12} /> Enforce Bracketed Negative Signs
            </button>
          </div>
        )}

        {isDeficit && (
          <div className="alert-banner warn">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>HKSA 570 Going Concern Trigger Active — Net Liabilities HK${fmtHKD(a4.net_assets_final_2026)}</strong>
                Because Total Net Assets &lt; HK$0, verify Director Financial Support Letter &amp; Going Concern disclosure on{' '}
                <strong>L8</strong>. Notice PAJ-01 Profits Tax accrual (HK${fmtHKD(adj.tax_payable)}) properly increases Net Liabilities from{' '}
                HK${fmtHKD(a4.net_assets_unadj_2026)} to HK${fmtHKD(a4.net_assets_final_2026)}.
              </div>
            </div>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => onJumpWP('L8')}>
              Inspect L8 Going Concern
            </button>
          </div>
        )}

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Balance Sheet Line Item</th>
                <th>WP Ref</th>
                <th className="num">Unadjusted T/B</th>
                <th>Adj Ref</th>
                <th className="num">Adjustments</th>
                <th className="num">Final 2026 (HK$)</th>
                <th className="num">Comp. 2025 (HK$)</th>
                <th className="num">YoY Change</th>
              </tr>
            </thead>
            <tbody>
              <tr className="group-header">
                <td colSpan={8}>Non-Current Assets</td>
              </tr>
              {renderRow('Plant and equipment', '', a4.ppe_2026, '', 0, a4.ppe_2026, a4.ppe_2025)}

              <tr className="group-header">
                <td colSpan={8}>Current Assets</td>
              </tr>
              {renderRow('Trade receivables', 'J2', computed.j2.total_2026, '', adj.trade_receivables, computed.j2.total_2026 + adj.trade_receivables, computed.j2.total_2025)}
              {renderRow('Trade deposits paid', 'J3', computed.j3.total_2026, '', adj.trade_deposits_paid, computed.j3.total_2026 + adj.trade_deposits_paid, computed.j3.total_2025)}
              {renderRow('Other receivables & deposits', 'J4', computed.j4.total_2026, '', adj.other_receivables, computed.j4.total_2026 + adj.other_receivables, computed.j4.total_2025)}
              {renderRow('Cash at banks and in hand', 'K1', computed.k1.total_2026, '', adj.cash, computed.k1.total_2026 + adj.cash, computed.k1.total_2025)}
              <tr className="subtotal-row">
                <td colSpan={2}>Total Current Assets</td>
                <td className="num">{fmtHKD(a4.ca_unadj_2026)}</td>
                <td />
                <td className="num">{fmtHKD(a4.ca_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtHKD(a4.ca_final_2026)}</td>
                <td className="num">{fmtHKD(a4.ca_2025)}</td>
                <td className="num">{fmtHKD(a4.ca_final_2026 - a4.ca_2025)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={8}>Current Liabilities</td>
              </tr>
              {renderRow('Trade payables', 'L7', computed.l7.total_2026, '', adj.trade_payables, computed.l7.total_2026 + adj.trade_payables, computed.l7.total_2025)}
              {renderRow('Trade deposits received', 'L6', computed.l6.total_2026, '', adj.trade_deposits_received, computed.l6.total_2026 + adj.trade_deposits_received, computed.l6.total_2025)}
              {renderRow('Amount due to a director', 'L8', computed.l8.closing_2026, '', adj.director_account, computed.l8.closing_2026 + adj.director_account, computed.l8.closing_2025)}
              {renderRow('Accrued expenses', 'L4', computed.l4.total_2026, '', adj.accrued_expenses, computed.l4.total_2026 + adj.accrued_expenses, computed.l4.total_2025)}
              {renderRow('Tax payable / (recoverable)', 'P1', computed.p1.unadj_2026, adj.tax_payable ? 'PAJ-01' : '', adj.tax_payable, computed.p1.cf_2026, computed.p1.cf_2025)}
              <tr className="subtotal-row">
                <td colSpan={2}>Total Current Liabilities</td>
                <td className="num">{fmtHKD(a4.cl_unadj_2026)}</td>
                <td />
                <td className="num">{fmtHKD(a4.cl_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtHKD(a4.cl_final_2026)}</td>
                <td className="num">{fmtHKD(a4.cl_2025)}</td>
                <td className="num">{fmtHKD(a4.cl_final_2026 - a4.cl_2025)}</td>
              </tr>

              <tr className={isDeficit ? 'deficit-row' : 'subtotal-row'}>
                <td colSpan={2}>{isDeficit ? 'NET CURRENT LIABILITIES' : 'NET CURRENT ASSETS'}</td>
                <td className="num">{fmtSign(a4.nca_unadj_2026, true)}</td>
                <td />
                <td className="num">{fmtHKD(a4.nca_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtSign(a4.nca_final_2026, true)}</td>
                <td className="num">{fmtSign(a4.nca_2025, true)}</td>
                <td className="num">{fmtHKD(a4.nca_final_2026 - a4.nca_2025)}</td>
              </tr>

              <tr className={isDeficit ? 'deficit-row' : 'total-row'}>
                <td colSpan={2}>{isDeficit ? 'TOTAL NET LIABILITIES' : 'TOTAL NET ASSETS'}</td>
                <td className="num">{fmtSign(a4.net_assets_unadj_2026, true)}</td>
                <td />
                <td className="num">{fmtHKD(a4.net_assets_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtSign(a4.net_assets_final_2026, true)}</td>
                <td className="num">{fmtSign(a4.net_assets_2025, true)}</td>
                <td className="num">{fmtHKD(a4.net_assets_final_2026 - a4.net_assets_2025)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={8}>Capital and Reserves</td>
              </tr>
              {renderRow('Share capital (10,000 ordinary shares)', 'O1', a4.share_capital_2026, '', 0, a4.share_capital_2026, a4.share_capital_2025)}
              <tr>
                <td>Accumulated losses b/f (Editable)</td>
                <td>PY FS</td>
                <td className="num">
                  <input
                    type="number"
                    step="0.01"
                    className={`cell-input num ${a4.accum_bf_2026 < 0 ? 'num-neg' : ''}`}
                    value={data.a4_extra.accumulated_losses_bf_2026}
                    onChange={(e) =>
                      onUpdateData((draft) => {
                        draft.a4_extra.accumulated_losses_bf_2026 = Number(e.target.value);
                      })
                    }
                  />
                </td>
                <td />
                <td className="num">—</td>
                <td className={`num ${a4.accum_bf_2026 < 0 ? 'num-neg' : ''}`} style={{ fontWeight: 700 }}>
                  {fmtHKD(a4.accum_bf_2026)}
                </td>
                <td className={`num ${a4.accum_bf_2025 < 0 ? 'num-neg' : ''}`}>{fmtHKD(a4.accum_bf_2025)}</td>
                <td className="num">{fmtHKD(a4.accum_bf_2026 - a4.accum_bf_2025)}</td>
              </tr>
              {renderRow('Profit for the year', 'A4-1', computed.a4_1.pat_unadj_2026, 'PAJ-01', computed.a4_1.pat_adj_2026, computed.a4_1.pat_final_2026, computed.a4_1.pat_2025)}

              <tr className={isDeficit ? 'deficit-row' : 'total-row'}>
                <td colSpan={2}>{isDeficit ? "TOTAL SHAREHOLDERS' DEFICIT" : "TOTAL SHAREHOLDERS' EQUITY"}</td>
                <td className="num">{fmtSign(a4.eq_unadj_2026, true)}</td>
                <td />
                <td className="num">{fmtHKD(a4.eq_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtSign(a4.eq_final_2026, true)}</td>
                <td className="num">{fmtSign(a4.eq_2025, true)}</td>
                <td className="num">{fmtHKD(a4.eq_final_2026 - a4.eq_2025)}</td>
              </tr>

              <tr>
                <td colSpan={2} style={{ fontWeight: 700, color: Math.abs(a4.bs_check_final) < 0.05 ? '#0f766e' : '#be123c' }}>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                    <CheckCircle2 size={14} /> Accounting Equation Check (Assets − Liabilities − Equity = 0.00)
                  </span>
                </td>
                <td className="num">{fmtHKD(a4.bs_check_unadj)}</td>
                <td />
                <td className="num">0.00</td>
                <td className="num" style={{ fontWeight: 800, color: Math.abs(a4.bs_check_final) < 0.05 ? '#0f766e' : '#be123c' }}>
                  {fmtHKD(a4.bs_check_final)}
                </td>
                <td className="num">{fmtHKD(a4.bs_check_2025)}</td>
                <td className="num">—</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
