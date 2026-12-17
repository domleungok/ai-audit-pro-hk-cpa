import React from 'react';
import { AlertTriangle, CheckCircle2, Plus, Trash2, Wrench } from 'lucide-react';
import { fmtHKD, fmtInt } from '../../api';
import WPHeader from './WPHeader';

export default function L71UnrecordedLiab({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const surl = data.l7_1_surl || { rows: [], scan_period: '2026-04-01 to 2026-07-31', workdone: '' };
  const surlC = computed.l7_1_surl;
  const trivial = computed.c8.clearly_trivial;

  const updateRow = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.l7_1_surl.rows[idx][field] = val;
    });
  };

  const addRow = () => {
    onUpdateData((draft) => {
      draft.l7_1_surl.rows.push({
        id: `surl-${Date.now()}`,
        payment_date: '2026-05-02',
        bank_account: 'Bank B (HK) USD S/A',
        payee: 'Post-YE Payee',
        description: 'Subsequent disbursement reviewed on bank statement',
        amount_hkd: 50000,
        service_period: 'FY2027',
        accrued_in_fy26: false,
        wp_ref: 'N/A (FY27)',
        status: 'Verified — FY2027 Service',
      });
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="L7-1"
        subject="Search for Unrecorded Liabilities (SURL — HKSA 500) & Subsequent Events (HKSA 560)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {surlC.exception_count > 0 ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-13 Potential Unrecorded Liability Flagged ({surlC.exception_count})</strong>
                Post-year-end disbursement to <strong>{surlC.exceptions.join(', ')}</strong> exceeds C8 Clearly Trivial threshold (
                <strong>HK${fmtInt(trivial)}</strong>) for a FY2026 service period without confirmed FY26 accrual.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-13')}>
              <Wrench size={12} /> Verify Accrual Completeness
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Search for Unrecorded Liabilities Cleared ({surlC.total_scanned} Subsequent Payments)</strong>
                All post-year-end disbursements above HK${fmtInt(trivial)} relating to FY2026 are properly accrued in L7 / L4.
              </div>
            </div>
          </div>
        )}

        <div className="section-bar">
          <h2>Post-Year-End Bank Disbursements Review ({surl.scan_period} · Threshold &ge; HK${fmtInt(trivial)})</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addRow}>
            <Plus size={12} /> Add Subsequent Payment
          </button>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 16 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Pay Date</th>
                <th>Bank</th>
                <th>Payee</th>
                <th>Description / Underlying Service</th>
                <th className="num">Amount (HK$)</th>
                <th>Period</th>
                <th>Accrued FY26?</th>
                <th>Verdict</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {surl.rows.map((r, idx) => {
                const isUnrec = r.service_period === 'FY2026' && !r.accrued_in_fy26 && Number(r.amount_hkd) >= trivial;
                return (
                  <tr key={r.id} style={isUnrec ? { background: '#fff1f2' } : undefined}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}>{r.payment_date}</td>
                    <td style={{ fontSize: 11.5 }}>{r.bank_account}</td>
                    <td style={{ fontWeight: 700 }}>{r.payee}</td>
                    <td>
                      <input
                        className="cell-input"
                        value={r.description}
                        onChange={(e) => updateRow(idx, 'description', e.target.value)}
                      />
                    </td>
                    <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(r.amount_hkd)}</td>
                    <td style={{ width: 92 }}>
                      <select
                        className="cell-input"
                        value={r.service_period}
                        onChange={(e) => updateRow(idx, 'service_period', e.target.value)}
                      >
                        <option value="FY2026">FY2026</option>
                        <option value="FY2027">FY2027</option>
                      </select>
                    </td>
                    <td style={{ textAlign: 'center' }}>
                      <input
                        type="checkbox"
                        checked={Boolean(r.accrued_in_fy26)}
                        onChange={(e) => updateRow(idx, 'accrued_in_fy26', e.target.checked)}
                      />
                    </td>
                    <td>
                      <span className={`pill ${isUnrec ? 'critical' : 'pass'}`}>
                        {isUnrec ? 'UNRECORDED' : r.service_period === 'FY2026' ? 'ACCRUED ✓' : 'FY27 OK'}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() =>
                          onUpdateData((draft) => {
                            draft.l7_1_surl.rows.splice(idx, 1);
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
          <label>SURL &amp; Subsequent Events Conclusion (HKSA 500 / HKSA 560)</label>
          <textarea
            className="field-textarea"
            value={surl.workdone}
            onChange={(e) =>
              onUpdateData((draft) => {
                draft.l7_1_surl.workdone = e.target.value;
              })
            }
          />
        </div>
      </div>
    </div>
  );
}
