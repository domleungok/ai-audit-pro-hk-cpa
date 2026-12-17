import React from 'react';
import { AlertTriangle, CheckCircle2, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function L8DirectorAccount({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const l8 = data.l8;
  const cl8 = computed.l8;
  const isNetLiab = computed.a4.is_net_liability;
  const gcMissing =
    isNetLiab &&
    (!l8.financial_support_letter_signed || !l8.direct_confirmation_obtained || !(l8.going_concern_note || '').trim());

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.l8[key] = val;
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="L8"
        subject="Amount Due to a Director & Going Concern Assessment (HKSA 570)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {gcMissing ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-08 Net Liability Going Concern Trigger (HKSA 570)</strong>
                Entity reports Net Liabilities of <strong>HK${fmtHKD(computed.a4.net_assets_final_2026)}</strong> on A4.
                You must confirm receipt of Director <strong>{l8.director_name}</strong>&apos;s signed Letter of Financial Support,
                Direct Balance Confirmation, and Going Concern disclosure note.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-08')}>
              <Wrench size={12} /> Complete Going Concern Note
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>HKSA 570 Going Concern Assessment Verified</strong>
                Director Financial Support Letter &amp; Direct Confirmation are documented for Net Liabilities of HK${fmtHKD(computed.a4.net_assets_final_2026)}.
              </div>
            </div>
          </div>
        )}

        <div className="section-bar">
          <h2>1. Director Current Account Movement Schedule</h2>
          <span className="pill neutral">Director: {l8.director_name}</span>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 20 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Movement Description</th>
                <th>Director</th>
                <th>Ref</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                <th>Audit Verification</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Opening balance brought forward</td>
                <td>{l8.director_name}</td>
                <td>L/Y FS</td>
                <td className="num" style={{ width: 150 }}>
                  <input
                    type="number"
                    step="0.01"
                    className="cell-input num"
                    value={l8.opening_2026}
                    onChange={(e) => setField('opening_2026', Number(e.target.value))}
                  />
                </td>
                <td className="num">{fmtHKD(l8.opening_2025)}</td>
                <td>Agreed to Prior Year Audited FS</td>
              </tr>
              <tr>
                <td>Add: Advances / expenses paid on behalf</td>
                <td>{l8.director_name}</td>
                <td>G/L</td>
                <td className="num">
                  <input
                    type="number"
                    step="0.01"
                    className="cell-input num"
                    value={l8.advances_2026}
                    onChange={(e) => setField('advances_2026', Number(e.target.value))}
                  />
                </td>
                <td className="num">{fmtHKD(l8.advances_2025, { showDashForZero: true })}</td>
                <td>Vouched to bank payment slips</td>
              </tr>
              <tr>
                <td>Less: Repayments during the year</td>
                <td>{l8.director_name}</td>
                <td>G/L</td>
                <td className="num">
                  <input
                    type="number"
                    step="0.01"
                    className="cell-input num"
                    value={l8.repayments_2026}
                    onChange={(e) => setField('repayments_2026', Number(e.target.value))}
                  />
                </td>
                <td className="num">{fmtHKD(l8.repayments_2025, { showDashForZero: true })}</td>
                <td>N/A</td>
              </tr>
              <tr className="total-row">
                <td colSpan={3}>Closing Balance Carried Forward &lt;A4 &amp; RPT&gt;</td>
                <td className="num">{fmtHKD(cl8.closing_2026)}</td>
                <td className="num">{fmtHKD(cl8.closing_2025)}</td>
                <td>{l8.direct_confirmation_obtained ? 'Direct Confirmation Obtained ✓' : 'Pending Confirmation'}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div className="section-bar">
          <h2>2. HKSA 570 Going Concern &amp; Financial Support Controls</h2>
        </div>

        <div
          style={{
            display: 'flex',
            gap: 24,
            flexWrap: 'wrap',
            marginBottom: 14,
            padding: '12px 14px',
            background: 'var(--bg-subtle)',
            border: '1px solid var(--border-light)',
            borderRadius: 'var(--radius-md)',
          }}
        >
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontWeight: 700, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={Boolean(l8.direct_confirmation_obtained)}
              onChange={(e) => setField('direct_confirmation_obtained', e.target.checked)}
            />
            Direct Director Balance Confirmation Sighted (C/₵)
          </label>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontWeight: 700, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={Boolean(l8.financial_support_letter_signed)}
              onChange={(e) => setField('financial_support_letter_signed', e.target.checked)}
            />
            Signed Letter of Continuing Financial Support Obtained (HKSA 570)
          </label>
        </div>

        <div className="form-group">
          <label>Going Concern &amp; Financial Statement Note Disclosure (SME-FRS Sec. 3)</label>
          <textarea
            className="field-textarea"
            style={{ minHeight: 92 }}
            placeholder="Document terms (unsecured, interest-free, repayable on demand) and Director's undertaking not to demand repayment..."
            value={l8.going_concern_note}
            onChange={(e) => setField('going_concern_note', e.target.value)}
          />
        </div>
      </div>
    </div>
  );
}
