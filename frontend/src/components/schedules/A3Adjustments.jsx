import React from 'react';
import { Plus, Trash2, CheckCircle2, AlertTriangle } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function A3Adjustments({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const a3 = computed.a3;
  const pl = computed.a4_1;

  const updateEntry = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.a3.entries[idx][field] = val;
      if (field === 'amount') draft.a3.entries[idx].auto_linked_a2 = false;
    });
  };

  const addEntry = () => {
    const nextNum = data.a3.entries.length + 1;
    onUpdateData((draft) => {
      draft.a3.entries.push({
        id: `paj-${Date.now()}`,
        jnl_no: `PAJ-${String(nextNum).padStart(2, '0')}`,
        wp_ref: 'L4 / Q2',
        description: 'Additional year-end accrual adjustment',
        debit_account: 'Administrative Expenses (P&L)',
        credit_account: 'Accrued Expenses (B/S)',
        target_bs_line: 'accrued_expenses',
        target_pl_line: 'opex',
        amount: 0,
        approved_by_director: true,
        auto_linked_a2: false,
      });
    });
  };

  const removeEntry = (idx) => {
    onUpdateData((draft) => {
      draft.a3.entries.splice(idx, 1);
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A3"
        subject="Schedule of Proposed & Passed Audit Adjustments (PAJ)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="section-bar">
          <h2>1. Audit Adjustment Journal Entries (Posted Automatically to A4 &amp; A4-1)</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addEntry}>
            <Plus size={13} /> Add PAJ Journal
          </button>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 22 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Jnl #</th>
                <th>WP Ref</th>
                <th>Debit / Credit Account &amp; Narration</th>
                <th className="num">Debit (HK$)</th>
                <th className="num">Credit (HK$)</th>
                <th className="num">P&amp;L Effect</th>
                <th>Director Approval</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {a3.entries.map((entry, idx) => (
                <React.Fragment key={entry.id}>
                  <tr>
                    <td rowSpan={2} style={{ fontFamily: 'var(--font-mono)', fontWeight: 800 }}>
                      {entry.jnl_no}
                      {entry.auto_linked_a2 && (
                        <div style={{ marginTop: 4 }}>
                          <button type="button" className="wp-link" onClick={() => onJumpWP('A2')}>
                            Linked A2
                          </button>
                        </div>
                      )}
                    </td>
                    <td rowSpan={2}>
                      <input
                        className="cell-input"
                        value={entry.wp_ref}
                        onChange={(e) => updateEntry(idx, 'wp_ref', e.target.value)}
                      />
                    </td>
                    <td>
                      <div style={{ fontWeight: 700 }}>Dr. {entry.debit_account}</div>
                      <input
                        className="cell-input"
                        style={{ fontSize: 11.5, color: '#475569' }}
                        value={entry.description}
                        onChange={(e) => updateEntry(idx, 'description', e.target.value)}
                      />
                    </td>
                    <td className="num" style={{ width: 130 }}>
                      <input
                        type="number"
                        step="0.01"
                        className="cell-input num"
                        value={entry.debit}
                        onChange={(e) => updateEntry(idx, 'amount', Number(e.target.value))}
                      />
                    </td>
                    <td className="num">—</td>
                    <td className={`num ${entry.pl_effect < 0 ? 'num-neg' : ''}`}>
                      {fmtHKD(entry.pl_effect, { showDashForZero: true })}
                    </td>
                    <td rowSpan={2}>
                      <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'pointer', fontSize: 12 }}>
                        <input
                          type="checkbox"
                          checked={Boolean(entry.approved_by_director)}
                          onChange={(e) => updateEntry(idx, 'approved_by_director', e.target.checked)}
                        />
                        <span className={`pill ${entry.approved_by_director ? 'pass' : 'warn'}`}>
                          {entry.approved_by_director ? 'Approved' : 'Pending'}
                        </span>
                      </label>
                    </td>
                    <td rowSpan={2}>
                      {!entry.auto_linked_a2 && (
                        <button
                          type="button"
                          className="btn btn-ghost btn-sm"
                          onClick={() => removeEntry(idx)}
                          title="Delete PAJ"
                        >
                          <Trash2 size={13} color="#be123c" />
                        </button>
                      )}
                    </td>
                  </tr>
                  <tr>
                    <td style={{ paddingLeft: 26, color: '#334155' }}>Cr. {entry.credit_account}</td>
                    <td className="num">—</td>
                    <td className="num">{fmtHKD(entry.credit)}</td>
                    <td className="num">—</td>
                  </tr>
                </React.Fragment>
              ))}
              <tr className="total-row">
                <td colSpan={3}>
                  Total Audit Adjustments ({a3.is_balanced ? 'Debits = Credits Balanced ✓' : 'OUT OF BALANCE'})
                </td>
                <td className="num">{fmtHKD(a3.total_debit)}</td>
                <td className="num">{fmtHKD(a3.total_credit)}</td>
                <td className={`num ${(a3.pl_tax_adj + a3.pl_other_adj) < 0 ? 'num-neg' : ''}`}>
                  {fmtHKD(a3.pl_tax_adj + a3.pl_other_adj)}
                </td>
                <td colSpan={2}>
                  {a3.is_balanced ? (
                    <span className="pill pass"><CheckCircle2 size={11} /> Balanced</span>
                  ) : (
                    <span className="pill critical"><AlertTriangle size={11} /> Unbalanced</span>
                  )}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div className="section-bar">
          <h2>2. Reconciliation of Profit Before / After Taxation</h2>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <tbody>
              <tr>
                <td>Profit before taxation per Unadjusted Management Accounts (A4-1)</td>
                <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(pl.pbt_unadj_2026)}</td>
              </tr>
              <tr>
                <td>Audit Adjustments affecting Operating Profit</td>
                <td className="num">{fmtHKD(a3.pl_other_adj, { showDashForZero: true })}</td>
              </tr>
              <tr>
                <td>Less: PAJ-01 Hong Kong Profits Tax Provision (A2 / P1)</td>
                <td className="num num-neg">{fmtHKD(a3.pl_tax_adj)}</td>
              </tr>
              <tr className="total-row">
                <td>Profit After Taxation per Audited Financial Statements (A4-1 &amp; A4)</td>
                <td className="num">{fmtHKD(pl.pat_final_2026)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
