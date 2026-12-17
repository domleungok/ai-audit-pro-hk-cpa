import React from 'react';
import { fmtHKD, fmtPct } from '../../api';
import WPHeader from './WPHeader';

export default function A41ProfitLoss({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const pl = computed.a4_1;
  const qRows = computed.q_expenses.rows;

  const findQ = (substr) => qRows.find((r) => r.item.toLowerCase().includes(substr));

  const renderLine = (label, ref, unadj, adjRef, adjVal, fin, comp25) => {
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

  const accFee = findQ('accountancy');
  const audFee = findQ('auditor');
  const bankChg = findQ('bank charges');
  const secFee = findQ('secretarial');
  const freight = findQ('freight');
  const fxRow = findQ('exchange');
  const otherOpexRows = qRows.filter(
    (r) =>
      r.category === 'expense' &&
      ![accFee?.id, audFee?.id, bankChg?.id, secFee?.id, freight?.id].includes(r.id) &&
      (r.fy2026_hkd !== 0 || r.fy2025_hkd !== 0)
  );

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A4-1"
        subject={`Adjusted Statement of Profit or Loss — Year Ended ${data.meta.year_ended}`}
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Profit &amp; Loss Line Item</th>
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
              {renderLine('Turnover', 'RA', pl.turnover_2026, '', 0, pl.turnover_2026, pl.turnover_2025)}
              {renderLine('Cost of sales — Purchases', 'RA', pl.purchases_2026, '', 0, pl.purchases_2026, pl.purchases_2025)}
              <tr className="subtotal-row">
                <td colSpan={2}>GROSS PROFIT</td>
                <td className="num">{fmtHKD(pl.gross_profit_2026)}</td>
                <td />
                <td className="num">—</td>
                <td className="num">{fmtHKD(pl.gross_profit_2026)}</td>
                <td className="num">{fmtHKD(pl.gross_profit_2025)}</td>
                <td className="num">{fmtHKD(pl.gross_profit_2026 - pl.gross_profit_2025)}</td>
              </tr>
              <tr>
                <td colSpan={2} style={{ color: '#475569', fontStyle: 'italic' }}>
                  Gross Profit Margin (%)
                </td>
                <td className="num">{fmtPct(pl.gp_margin_2026)}</td>
                <td />
                <td className="num">—</td>
                <td className="num" style={{ fontWeight: 700 }}>{fmtPct(pl.gp_margin_2026)}</td>
                <td className="num">{fmtPct(pl.gp_margin_2025)}</td>
                <td className="num">{fmtPct(pl.gp_margin_2026 - pl.gp_margin_2025)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={8}>Other Revenue</td>
              </tr>
              {renderLine('Bank interest income (Exempt Cap. 112AB)', 'Q1-Q5', pl.bank_interest_2026, '', 0, pl.bank_interest_2026, 0)}
              {renderLine('Exchange gain, net', 'Q1-Q5', pl.fx_gain_2026, '', 0, pl.fx_gain_2026, 0)}
              <tr className="subtotal-row">
                <td colSpan={2}>Total Other Revenue</td>
                <td className="num">{fmtHKD(pl.other_revenue_2026)}</td>
                <td />
                <td className="num">—</td>
                <td className="num">{fmtHKD(pl.other_revenue_2026)}</td>
                <td className="num">{fmtHKD(pl.other_revenue_2025, { showDashForZero: true })}</td>
                <td className="num">{fmtHKD(pl.other_revenue_2026 - pl.other_revenue_2025)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={8}>Administrative &amp; Operating Expenses</td>
              </tr>
              {accFee && renderLine('Accountancy fee', 'Q1-Q5', -accFee.fy2026_hkd, '', 0, -accFee.fy2026_hkd, -accFee.fy2025_hkd)}
              {audFee && renderLine("Auditors' remuneration", 'Q1-Q5', -audFee.fy2026_hkd, '', 0, -audFee.fy2026_hkd, -audFee.fy2025_hkd)}
              {bankChg && renderLine('Bank charges', 'Q1-Q5', -bankChg.fy2026_hkd, '', 0, -bankChg.fy2026_hkd, -bankChg.fy2025_hkd)}
              {secFee && renderLine('Company secretarial fee', 'Q1-Q5', -secFee.fy2026_hkd, '', 0, -secFee.fy2026_hkd, -secFee.fy2025_hkd)}
              {renderLine('Exchange loss, net', 'Q1-Q5', -computed.q_expenses.fx_loss_2026, '', 0, -computed.q_expenses.fx_loss_2026, fxRow && fxRow.fy2025_hkd < 0 ? fxRow.fy2025_hkd : 0)}
              {renderLine('Opening bank account fee', '', 0, '', 0, 0, data.a4_1_comparatives.opening_bank_fee_2025)}
              {freight && renderLine('Transportation & freight', 'Q1-Q5', -freight.fy2026_hkd, '', 0, -freight.fy2026_hkd, -freight.fy2025_hkd)}
              {otherOpexRows.map((o) => renderLine(o.item, 'Q1-Q5', -o.fy2026_hkd, '', 0, -o.fy2026_hkd, -o.fy2025_hkd))}
              <tr className="subtotal-row">
                <td colSpan={2}>Total Administrative &amp; Operating Expenses</td>
                <td className="num num-neg">{fmtHKD(pl.opex_total_2026)}</td>
                <td />
                <td className="num">{fmtHKD(pl.pbt_adj_2026, { showDashForZero: true })}</td>
                <td className="num num-neg">{fmtHKD(pl.opex_total_2026 + pl.pbt_adj_2026)}</td>
                <td className="num num-neg">{fmtHKD(pl.opex_total_2025)}</td>
                <td className="num">{fmtHKD(pl.opex_total_2026 - pl.opex_total_2025)}</td>
              </tr>

              <tr className="subtotal-row">
                <td colSpan={2}>PROFIT BEFORE TAXATION</td>
                <td className="num">{fmtHKD(pl.pbt_unadj_2026)}</td>
                <td />
                <td className="num">{fmtHKD(pl.pbt_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtHKD(pl.pbt_final_2026)}</td>
                <td className="num">{fmtHKD(pl.pbt_2025)}</td>
                <td className="num">{fmtHKD(pl.pbt_final_2026 - pl.pbt_2025)}</td>
              </tr>

              {renderLine('Taxation — Hong Kong Profits Tax (8.25% Two-Tiered)', 'A2', 0, 'PAJ-01', pl.taxation_2026, pl.taxation_2026, pl.taxation_2025)}

              <tr className="total-row">
                <td colSpan={2}>PROFIT FOR THE YEAR</td>
                <td className="num">{fmtHKD(pl.pat_unadj_2026)}</td>
                <td />
                <td className="num num-neg">{fmtHKD(pl.pat_adj_2026, { showDashForZero: true })}</td>
                <td className="num">{fmtHKD(pl.pat_final_2026)}</td>
                <td className="num">{fmtHKD(pl.pat_2025)}</td>
                <td className="num">{fmtHKD(pl.pat_final_2026 - pl.pat_2025)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
