import React from 'react';
import { Plus, Trash2, ArrowUpRight, CheckCircle2, AlertTriangle } from 'lucide-react';
import { fmtHKD, fmtInt } from '../../api';
import WPHeader from './WPHeader';

export default function A31UnadjustedSUM({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const sumRaw = data.a3_1_sum || { items: [], workdone: '' };
  const sumC = computed.a3_1_sum;
  const c8 = computed.c8;

  const updateItem = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.a3_1_sum.items[idx][field] = val;
    });
  };

  const addItem = () => {
    onUpdateData((draft) => {
      draft.a3_1_sum.items.push({
        id: `sum-${Date.now()}`,
        ref: 'Q3',
        description: 'Unadjusted audit difference identified during fieldwork',
        category: 'Factual',
        asset_effect: 0,
        liability_effect: 15000,
        equity_effect: -15000,
        pl_effect: -15000,
        disposition: 'Waived — Below Clearly Trivial Threshold',
      });
    });
  };

  const promoteToPAJ = (idx) => {
    const item = sumRaw.items[idx];
    if (!item) return;
    const amt = Math.abs(Number(item.pl_effect || item.liability_effect || 0));
    onUpdateData((draft) => {
      const nextNum = (draft.a3.entries?.length || 0) + 1;
      draft.a3.entries.push({
        id: `paj-sum-${Date.now()}`,
        jnl_no: `PAJ-${String(nextNum).padStart(2, '0')}`,
        wp_ref: item.ref || 'A3-1',
        description: `[Promoted from SUM] ${item.description}`,
        debit_account: 'Administrative / Operating Expenses (P&L)',
        credit_account: 'Trade Payables / Accrued Expenses (B/S)',
        target_bs_line: 'accrued_expenses',
        target_pl_line: 'opex',
        amount: amt,
        approved_by_director: true,
        auto_linked_a2: false,
      });
      draft.a3_1_sum.items.splice(idx, 1);
    });
    onJumpWP('A3');
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A3-1"
        subject="Summary of Unadjusted Misstatements (SUM — HKSA 450)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className={`alert-banner ${sumC.exceeds_overall ? 'danger' : sumC.exceeds_perf ? 'warn' : 'success'}`}>
          <div className="alert-banner-left">
            {sumC.exceeds_overall || sumC.exceeds_perf ? (
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
            ) : (
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
            )}
            <div>
              <strong>HKSA 450 Evaluation Verdict: {sumC.verdict}</strong>
              Aggregate Net P&amp;L impact is <strong>HK${fmtHKD(sumC.pl_net)}</strong> (Gross absolute impact{' '}
              <strong>HK${fmtHKD(sumC.pl_abs)}</strong>) compared against C8 Performance Materiality{' '}
              <strong>HK${fmtInt(c8.performance_materiality)}</strong> and Overall Materiality{' '}
              <strong>HK${fmtInt(c8.overall_materiality)}</strong>.
            </div>
          </div>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => onJumpWP('C8')}>
            View C8 Thresholds
          </button>
        </div>

        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Net P&amp;L Effect (SUM)</div>
            <div className={`summary-tile-val ${sumC.pl_net < 0 ? 'num-neg' : ''}`}>
              HK${fmtHKD(sumC.pl_net)}
            </div>
            <div className="summary-tile-sub">{sumC.item_count} unadjusted difference(s)</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Gross Absolute Impact</div>
            <div className="summary-tile-val">HK${fmtHKD(sumC.pl_abs)}</div>
            <div className="summary-tile-sub">Non-offsetting sum check</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">C8 Clearly Trivial (5%)</div>
            <div className="summary-tile-val">HK${fmtInt(c8.clearly_trivial)}</div>
            <div className="summary-tile-sub">Posting threshold</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">C8 Overall Materiality</div>
            <div className="summary-tile-val" style={{ color: '#0f766e' }}>
              HK${fmtInt(c8.overall_materiality)}
            </div>
            <div className="summary-tile-sub">Headroom: HK${fmtHKD(c8.overall_materiality - Math.abs(sumC.pl_net), { decimals: 0 })}</div>
          </div>
        </div>

        <div className="section-bar">
          <h2>Unadjusted Audit Differences Schedule</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addItem}>
            <Plus size={12} /> Add Unadjusted Item
          </button>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 16 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>WP Ref</th>
                <th>Misstatement Description</th>
                <th>Type</th>
                <th className="num">Asset Effect</th>
                <th className="num">Liab. Effect</th>
                <th className="num">P&amp;L Effect (HK$)</th>
                <th>Disposition</th>
                <th>Promote</th>
              </tr>
            </thead>
            <tbody>
              {sumRaw.items.map((item, idx) => (
                <tr key={item.id}>
                  <td style={{ width: 115 }}>
                    <input
                      className="cell-input"
                      style={{ fontFamily: 'var(--font-mono)', fontSize: 11 }}
                      value={item.ref}
                      onChange={(e) => updateItem(idx, 'ref', e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      style={{ fontWeight: 600 }}
                      value={item.description}
                      onChange={(e) => updateItem(idx, 'description', e.target.value)}
                    />
                  </td>
                  <td style={{ width: 100 }}>
                    <select
                      className="cell-input"
                      value={item.category}
                      onChange={(e) => updateItem(idx, 'category', e.target.value)}
                    >
                      <option value="Factual">Factual</option>
                      <option value="Judgmental">Judgmental</option>
                      <option value="Projected">Projected</option>
                    </select>
                  </td>
                  <td className="num" style={{ width: 96 }}>
                    <input
                      type="number"
                      step="0.01"
                      className="cell-input num"
                      value={item.asset_effect}
                      onChange={(e) => updateItem(idx, 'asset_effect', Number(e.target.value))}
                    />
                  </td>
                  <td className="num" style={{ width: 96 }}>
                    <input
                      type="number"
                      step="0.01"
                      className="cell-input num"
                      value={item.liability_effect}
                      onChange={(e) => updateItem(idx, 'liability_effect', Number(e.target.value))}
                    />
                  </td>
                  <td className="num" style={{ width: 108 }}>
                    <input
                      type="number"
                      step="0.01"
                      className={`cell-input num ${item.pl_effect < 0 ? 'num-neg' : ''}`}
                      value={item.pl_effect}
                      onChange={(e) => updateItem(idx, 'pl_effect', Number(e.target.value))}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      style={{ fontSize: 11.5 }}
                      value={item.disposition}
                      onChange={(e) => updateItem(idx, 'disposition', e.target.value)}
                    />
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 4 }}>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        title="Promote to Passed Audit Adjustment (A3)"
                        onClick={() => promoteToPAJ(idx)}
                      >
                        <ArrowUpRight size={11} /> PAJ
                      </button>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() =>
                          onUpdateData((draft) => {
                            draft.a3_1_sum.items.splice(idx, 1);
                          })
                        }
                      >
                        <Trash2 size={12} color="#be123c" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
              <tr className="total-row">
                <td colSpan={3}>Aggregate Unadjusted Misstatements (HKSA 450)</td>
                <td className="num">{fmtHKD(sumC.asset_net)}</td>
                <td className="num">{fmtHKD(sumC.liability_net)}</td>
                <td className={`num ${sumC.pl_net < 0 ? 'num-neg' : ''}`}>{fmtHKD(sumC.pl_net)}</td>
                <td colSpan={2}>
                  <span className={`pill ${sumC.exceeds_overall ? 'critical' : 'pass'}`}>
                    {sumC.exceeds_overall ? 'EXCEEDS MATERIALITY' : 'IMMATERIAL ✓'}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div className="form-group">
          <label>Audit Conclusion &amp; Communication to Director (HKSA 450 / 260)</label>
          <textarea
            className="field-textarea"
            value={sumRaw.workdone}
            onChange={(e) =>
              onUpdateData((draft) => {
                draft.a3_1_sum.workdone = e.target.value;
              })
            }
          />
        </div>
      </div>
    </div>
  );
}
