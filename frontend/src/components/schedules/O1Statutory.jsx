import React from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function O1Statutory({ engagement, onUpdateData }) {
  const { data } = engagement;
  const o1 = data.o1;

  const updateRec = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.o1.records[idx][field] = val;
      if (idx === 0 && field === 'amount_2026') {
        draft.o1.share_capital_2026 = Number(val) || 0;
      }
    });
  };

  const addRec = () => {
    onUpdateData((draft) => {
      draft.o1.records.push({
        id: `o1-${Date.now()}`,
        category: 'Statutory Filing (NAR1 / ND2A)',
        particulars: 'Companies Registry Filing',
        details: 'Verified to CR Electronic Search',
        effective_date: data.meta.fye_iso || '2026-03-31',
        amount_2026: null,
        amount_2025: null,
      });
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="O1"
        subject="Share Capital, Directors & Company Secretarial Records (Cap. 622 / NAR1 / BR)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Issued Share Capital</div>
            <div className="summary-tile-val">HK${fmtHKD(o1.share_capital_2026)}</div>
            <div className="summary-tile-sub">{o1.shares_issued}</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">CR Incorporation No.</div>
            <div className="summary-tile-val" style={{ fontSize: 15 }}>{data.meta.cr_no || 'CR-XXXXXXX (REDACTED)'}</div>
            <div className="summary-tile-sub">Hong Kong Companies Registry</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Business Reg. (BR) No.</div>
            <div className="summary-tile-val" style={{ fontSize: 14 }}>{data.meta.br_no || 'Verified'}</div>
            <div className="summary-tile-sub">Valid &amp; Sighted</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Ultimate Shareholder</div>
            <div className="summary-tile-val" style={{ fontSize: 14 }}>{o1.sole_shareholder}</div>
            <div className="summary-tile-sub">Significant Controllers Register (SCR)</div>
          </div>
        </div>

        <div className="section-bar">
          <h2>Statutory Register &amp; NAR1 / BR Verification</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addRec}>
            <Plus size={13} /> Add Statutory Record
          </button>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Statutory Category</th>
                <th>Particulars / Entity Name</th>
                <th>Details / Registered Address</th>
                <th>Effective / Cessation</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {o1.records.map((rec, idx) => (
                <tr key={rec.id}>
                  <td>
                    <input
                      className="cell-input"
                      style={{ fontWeight: 700 }}
                      value={rec.category}
                      onChange={(e) => updateRec(idx, 'category', e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      value={rec.particulars}
                      onChange={(e) => updateRec(idx, 'particulars', e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      value={rec.details}
                      onChange={(e) => updateRec(idx, 'details', e.target.value)}
                    />
                  </td>
                  <td style={{ width: 150 }}>
                    <input
                      className="cell-input"
                      value={rec.effective_date}
                      onChange={(e) => updateRec(idx, 'effective_date', e.target.value)}
                    />
                  </td>
                  <td className="num" style={{ width: 105 }}>
                    {rec.amount_2026 !== null ? (
                      <input
                        type="number"
                        className="cell-input num"
                        value={rec.amount_2026}
                        onChange={(e) => updateRec(idx, 'amount_2026', Number(e.target.value))}
                      />
                    ) : (
                      '—'
                    )}
                  </td>
                  <td className="num">{rec.amount_2025 !== null ? fmtHKD(rec.amount_2025) : '—'}</td>
                  <td>
                    {idx > 0 && (
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() =>
                          onUpdateData((draft) => {
                            draft.o1.records.splice(idx, 1);
                          })
                        }
                      >
                        <Trash2 size={12} color="#be123c" />
                      </button>
                    )}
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
