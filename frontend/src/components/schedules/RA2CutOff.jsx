import React from 'react';
import { AlertTriangle, CheckCircle2, Plus, Trash2, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function RA2CutOff({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const co = data.ra_2_cutoff || { rows: [], window_days: 15, workdone: '' };
  const coC = computed.ra_2_cutoff;

  const updateRow = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.ra_2_cutoff.rows[idx][field] = val;
    });
  };

  const addRow = () => {
    onUpdateData((draft) => {
      draft.ra_2_cutoff.rows.push({
        id: `co-${Date.now()}`,
        cycle: 'Sales',
        invoice_no: 'INV-CUTOFF',
        counterparty: 'Customer A (HK E-Commerce Ltd) [Redacted]',
        invoice_date: '2026-03-31',
        bl_delivery_date: '2026-03-31',
        incoterms: 'CIF Hong Kong',
        amount_hkd: 0,
        recorded_period: 'FY2026',
        correct_period: 'FY2026',
        conclusion: 'Proper Cut-Off',
      });
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="RA-2"
        subject={`Year-End Sales & Purchases Cut-Off Testing (±${co.window_days || 15} Days Around ${data.meta.year_ended})`}
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {coC.exception_count > 0 ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-13 Year-End Cut-Off Exception Detected ({coC.exception_count} Voucher)</strong>
                Invoice <strong>{coC.exceptions.join(', ')}</strong> has a Bill of Lading / Delivery Date in FY2027 while recorded in FY2026. Verify FOB/CIF title transfer date or propose a cut-off PAJ.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-13')}>
              <Wrench size={12} /> Verify B/L &amp; Clear
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>HKSA 240 / SME-FRS Sec. 11 Cut-Off Testing Passed ({coC.total_tested} Vouchers)</strong>
                All sampled pre/post year-end invoices and HK$8.19M L6 contract liability advances match their physical delivery / B/L title transfer periods.
              </div>
            </div>
          </div>
        )}

        <div className="section-bar">
          <h2>Cut-Off Window Vouchers (2026-03-16 to 2026-04-15 · B/L &amp; AWB Verification)</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addRow}>
            <Plus size={12} /> Add Cut-Off Sample
          </button>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 16 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Cycle</th>
                <th>Invoice No.</th>
                <th>Counterparty</th>
                <th>Inv Date</th>
                <th>B/L / AWB Date</th>
                <th>Incoterms</th>
                <th className="num">Amount (HK$)</th>
                <th>Recorded</th>
                <th>Correct</th>
                <th>Result</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {co.rows.map((r, idx) => {
                const isExc = r.recorded_period !== r.correct_period;
                return (
                  <tr key={r.id} style={isExc ? { background: '#fff1f2' } : undefined}>
                    <td style={{ fontWeight: 700 }}>{r.cycle}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}>{r.invoice_no}</td>
                    <td>{r.counterparty}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}>{r.invoice_date}</td>
                    <td style={{ width: 108 }}>
                      <input
                        className="cell-input"
                        style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}
                        value={r.bl_delivery_date}
                        onChange={(e) => updateRow(idx, 'bl_delivery_date', e.target.value)}
                      />
                    </td>
                    <td style={{ fontSize: 11.5 }}>{r.incoterms}</td>
                    <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(r.amount_hkd)}</td>
                    <td style={{ width: 102 }}>
                      <select
                        className="cell-input"
                        value={r.recorded_period}
                        onChange={(e) => updateRow(idx, 'recorded_period', e.target.value)}
                      >
                        <option value="FY2026">FY2026</option>
                        <option value="FY2027">FY2027</option>
                        <option value="FY2027 (Deferred in L6)">FY2027 (L6)</option>
                      </select>
                    </td>
                    <td style={{ width: 102 }}>
                      <select
                        className="cell-input"
                        value={r.correct_period}
                        onChange={(e) => updateRow(idx, 'correct_period', e.target.value)}
                      >
                        <option value="FY2026">FY2026</option>
                        <option value="FY2027">FY2027</option>
                        <option value="FY2027 (Deferred in L6)">FY2027 (L6)</option>
                      </select>
                    </td>
                    <td>
                      <span className={`pill ${isExc ? 'critical' : 'pass'}`}>
                        {isExc ? 'MISMATCH' : 'PROPER'}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() =>
                          onUpdateData((draft) => {
                            draft.ra_2_cutoff.rows.splice(idx, 1);
                          })
                        }
                      >
                        <Trash2 size={12} color="#be123c" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="form-group">
          <label>Cut-Off Audit Workdone &amp; Conclusion (HKSA 240)</label>
          <textarea
            className="field-textarea"
            value={co.workdone}
            onChange={(e) =>
              onUpdateData((draft) => {
                draft.ra_2_cutoff.workdone = e.target.value;
              })
            }
          />
        </div>
      </div>
    </div>
  );
}
