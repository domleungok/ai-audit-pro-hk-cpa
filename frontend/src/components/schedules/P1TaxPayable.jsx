import React from 'react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function P1TaxPayable({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const p1 = data.p1;
  const cp1 = computed.p1;

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.p1[key] = val;
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="P1"
        subject="Hong Kong Profits Tax Payable Roll-Forward"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Tax Movement Description</th>
                <th>Ref</th>
                <th>Payment Date</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                <th>Audit Verification</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Balance brought forward</td>
                <td>L/Y FS</td>
                <td>—</td>
                <td className="num" style={{ width: 140 }}>
                  <input
                    type="number"
                    step="0.01"
                    className="cell-input num"
                    value={p1.bf_2026}
                    onChange={(e) => setField('bf_2026', Number(e.target.value))}
                  />
                </td>
                <td className="num">{fmtHKD(p1.bf_2025)}</td>
                <td>Agreed to PY Audited FS</td>
              </tr>
              <tr>
                <td>Add: Current year profits tax provision</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('A2')}>
                    A2 / PAJ-01
                  </button>
                </td>
                <td>—</td>
                <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(cp1.provision_2026)}</td>
                <td className="num">{fmtHKD(p1.provision_2025)}</td>
                <td>Agreed to Tax Computation A2</td>
              </tr>
              <tr>
                <td>Less: Profits tax paid to Inland Revenue Department</td>
                <td>Bank / IRD</td>
                <td>
                  <input
                    className="cell-input"
                    style={{ width: 112, fontFamily: 'var(--font-mono)', fontSize: 11.5 }}
                    value={p1.paid_date_2026}
                    onChange={(e) => setField('paid_date_2026', e.target.value)}
                  />
                </td>
                <td className="num">
                  <input
                    type="number"
                    step="0.01"
                    className="cell-input num num-neg"
                    value={p1.paid_2026}
                    onChange={(e) => setField('paid_2026', Number(e.target.value))}
                  />
                </td>
                <td className="num num-neg">{fmtHKD(p1.paid_2025)}</td>
                <td>Vouched to IRD payment receipt &amp; bank slip</td>
              </tr>
              <tr className="total-row">
                <td>Balance carried forward &lt;A4 Balance Sheet&gt;</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('A4')}>
                    A4
                  </button>
                </td>
                <td />
                <td className="num">{fmtHKD(cp1.cf_2026)}</td>
                <td className="num">{fmtHKD(cp1.cf_2025)}</td>
                <td>Reconciled 100%</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
