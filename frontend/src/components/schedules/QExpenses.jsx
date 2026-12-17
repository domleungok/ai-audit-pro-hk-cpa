import React from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function QExpenses({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const qRows = computed.q_expenses.rows;

  const updateRow = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.q_expenses.rows[idx][field] = val;
    });
  };

  const addRow = () => {
    onUpdateData((draft) => {
      draft.q_expenses.rows.push({
        id: `q-${Date.now()}`,
        ref: 'Q4',
        item: 'New Operating Expense',
        details: 'Supporting invoice / voucher ref',
        category: 'expense',
        fy2026_hkd: 0,
        fy2025_hkd: 0,
        linked_l4_id: null,
        workdone: 'Vouched to invoice',
      });
    });
  };

  const removeRow = (idx) => {
    onUpdateData((draft) => {
      draft.q_expenses.rows.splice(idx, 1);
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="Q1-Q5"
        subject="Operating Expenses (Q1–Q4), Bank Interest (Cap. 112AB) & FX Schedule (Q5)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Total Operating Expenses</div>
            <div className="summary-tile-val">HK${fmtHKD(computed.q_expenses.opex_total_2026)}</div>
            <div className="summary-tile-sub">Linked directly to A4-1 P&amp;L</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Exempt Bank Interest (Q5)</div>
            <div className="summary-tile-val" style={{ color: '#0f766e' }}>
              HK${fmtHKD(computed.q_expenses.bank_interest_2026)}
            </div>
            <div className="summary-tile-sub">Auto-deducted on A2 Tax Comp</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Net Exchange Gain / (Loss)</div>
            <div className="summary-tile-val">HK${fmtHKD(computed.q_expenses.fx_net_2026)}</div>
            <div className="summary-tile-sub">Year-end USD/CNY revaluation</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Professional Fees (Q2 → L4)</div>
            <div className="summary-tile-val">HK${fmtHKD(computed.l4.total_2026)}</div>
            <div className="summary-tile-sub">Auto-tied to L4 Accrued Expenses</div>
          </div>
        </div>

        <div className="section-bar">
          <h2>Q1–Q5 Detailed P&amp;L Expense, Interest &amp; Exchange Schedule</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addRow}>
            <Plus size={13} /> Add Expense Line
          </button>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Ref</th>
                <th>Expense / Income Item</th>
                <th>Category</th>
                <th>Counterparty / Details</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                <th>Audit Workdone</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {qRows.map((row, idx) => {
                const isLinkedL4 = Boolean(row.linked_l4_id);
                return (
                  <tr key={row.id}>
                    <td style={{ width: 68 }}>
                      <select
                        className="cell-input"
                        style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}
                        value={row.ref}
                        onChange={(e) => updateRow(idx, 'ref', e.target.value)}
                      >
                        <option value="Q1">Q1</option>
                        <option value="Q2">Q2</option>
                        <option value="Q3">Q3</option>
                        <option value="Q4">Q4</option>
                        <option value="Q5">Q5</option>
                      </select>
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        style={{ fontWeight: 600 }}
                        value={row.item}
                        onChange={(e) => updateRow(idx, 'item', e.target.value)}
                      />
                    </td>
                    <td style={{ width: 112 }}>
                      <span
                        className={`pill ${
                          row.category === 'other_income' ? 'pass' : row.category === 'fx' ? 'info' : 'neutral'
                        }`}
                      >
                        {row.category === 'other_income' ? 'Exempt Inc' : row.category === 'fx' ? 'FX Net' : 'Expense'}
                      </span>
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        value={row.details}
                        onChange={(e) => updateRow(idx, 'details', e.target.value)}
                      />
                    </td>
                    <td className="num" style={{ width: 126 }}>
                      {isLinkedL4 ? (
                        <button
                          type="button"
                          className="wp-link"
                          onClick={() => onJumpWP('L4')}
                          title="Auto-linked from L4 Accrued Expenses"
                        >
                          {fmtHKD(row.fy2026_hkd)} (L4)
                        </button>
                      ) : (
                        <input
                          type="number"
                          step="0.01"
                          className="cell-input num"
                          value={row.fy2026_hkd}
                          onChange={(e) => updateRow(idx, 'fy2026_hkd', Number(e.target.value))}
                        />
                      )}
                    </td>
                    <td className="num" style={{ width: 110 }}>
                      <input
                        type="number"
                        step="0.01"
                        className="cell-input num"
                        value={row.fy2025_hkd}
                        onChange={(e) => updateRow(idx, 'fy2025_hkd', Number(e.target.value))}
                      />
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        style={{ fontSize: 11.5 }}
                        value={row.workdone}
                        onChange={(e) => updateRow(idx, 'workdone', e.target.value)}
                      />
                    </td>
                    <td>
                      {!isLinkedL4 && (
                        <button
                          type="button"
                          className="btn btn-ghost btn-sm"
                          onClick={() => removeRow(idx)}
                        >
                          <Trash2 size={12} color="#be123c" />
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
