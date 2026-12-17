import React from 'react';
import { AlertTriangle, CheckCircle2, Plus, Trash2, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function RPTSchedule({ engagement, onUpdateData, onJumpWP, onAutoFix }) {
  const { data, computed } = engagement;
  const rpt = data.rpt;
  const legacyRef = (rpt.statutory_exemption_section || '').toLowerCase().includes('141d');
  const hasBlank = rpt.rows.some((r) => r.fy2026_hkd === null || r.fy2026_hkd === '' || !r.disclosure_complete);
  const qc07Fail = legacyRef || hasBlank || !rpt.signed_declaration_obtained;

  const updateRow = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.rpt.rows[idx][field] = val;
    });
  };

  const addParty = () => {
    onUpdateData((draft) => {
      draft.rpt.rows.push({
        id: `rpt-${Date.now()}`,
        party_name: 'New Related Entity',
        relationship: 'Common Director / Shareholder',
        nature: 'Intercompany transactions / balances',
        linked_l8: false,
        fy2026_hkd: 0,
        fy2025_hkd: 0,
        disclosure_complete: true,
        action_required: 'Verify signed RPT declaration',
      });
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="RPT"
        subject="Related Party Transactions & Balances Disclosure (SME-FRS Sec. 20 / Cap. 622)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {qc07Fail ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-07 Related Party &amp; Statutory Exemption Exception</strong>
                {hasBlank && 'One or more related parties (e.g. Related Entity A) have blank balances or incomplete disclosures. '}
                {!rpt.signed_declaration_obtained && 'Signed Director RPT Declaration has not been obtained. '}
                {legacyRef && 'Reporting exemption still cites repealed Cap. 32 s.141D instead of Cap. 622 s.359.'}
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-07')}>
              <Wrench size={12} /> Remediate RPT &amp; s.359
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>SME-FRS Sec. 20 &amp; Cap. 622 s.359 RPT Compliance Verified</strong>
                Signed RPT declaration obtained and all related party balances (including Nil balance confirmations) disclosed.
              </div>
            </div>
          </div>
        )}

        <div
          className="form-grid-2"
          style={{
            padding: '13px 15px',
            background: 'var(--bg-subtle)',
            border: '1px solid var(--border-light)',
            borderRadius: 'var(--radius-md)',
            marginBottom: 18,
          }}
        >
          <div className="form-group">
            <label>Hong Kong Companies Ordinance Reporting Exemption Basis</label>
            <select
              className="field-select"
              value={rpt.statutory_exemption_section}
              onChange={(e) =>
                onUpdateData((draft) => {
                  draft.rpt.statutory_exemption_section = e.target.value;
                })
              }
            >
              <option value="s.359 (Companies Ordinance Cap. 622)">s.359 (Companies Ordinance Cap. 622) — Valid</option>
              <option value="s.141D (Legacy Cap. 32)">s.141D (Legacy Cap. 32) — Repealed / Invalid</option>
            </select>
          </div>

          <div className="form-group" style={{ justifyContent: 'center' }}>
            <label>Related Party Confirmation Control</label>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 8, marginTop: 6, cursor: 'pointer', fontSize: 12.5 }}>
              <input
                type="checkbox"
                checked={Boolean(rpt.signed_declaration_obtained)}
                onChange={(e) =>
                  onUpdateData((draft) => {
                    draft.rpt.signed_declaration_obtained = e.target.checked;
                  })
                }
              />
              Signed Director Related Party Declaration Obtained &amp; Filed
            </label>
          </div>
        </div>

        <div className="section-bar">
          <h2>Identified Related Parties &amp; Year-End Balances</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addParty}>
            <Plus size={13} /> Add Related Party
          </button>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Related Party Name</th>
                <th>Relationship</th>
                <th>Nature of Transaction / Balance</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                <th>Disclosed</th>
                <th>Audit Action</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {rpt.rows.map((row, idx) => {
                const isL8 = Boolean(row.linked_l8);
                return (
                  <tr key={row.id}>
                    <td>
                      <input
                        className="cell-input"
                        style={{ fontWeight: 700 }}
                        value={row.party_name}
                        onChange={(e) => updateRow(idx, 'party_name', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        value={row.relationship}
                        onChange={(e) => updateRow(idx, 'relationship', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        value={row.nature}
                        onChange={(e) => updateRow(idx, 'nature', e.target.value)}
                      />
                    </td>
                    <td className="num" style={{ width: 125 }}>
                      {isL8 ? (
                        <button type="button" className="wp-link" onClick={() => onJumpWP('L8')}>
                          {fmtHKD(computed.l8.closing_2026)} (L8)
                        </button>
                      ) : (
                        <input
                          type="number"
                          step="0.01"
                          placeholder="BLANK!"
                          className="cell-input num"
                          style={row.fy2026_hkd === null ? { background: '#fff1f2', borderColor: '#fecdd3' } : undefined}
                          value={row.fy2026_hkd ?? ''}
                          onChange={(e) =>
                            updateRow(idx, 'fy2026_hkd', e.target.value === '' ? null : Number(e.target.value))
                          }
                        />
                      )}
                    </td>
                    <td className="num" style={{ width: 115 }}>
                      {isL8 ? (
                        fmtHKD(computed.l8.closing_2025)
                      ) : (
                        <input
                          type="number"
                          step="0.01"
                          placeholder="BLANK!"
                          className="cell-input num"
                          value={row.fy2025_hkd ?? ''}
                          onChange={(e) =>
                            updateRow(idx, 'fy2025_hkd', e.target.value === '' ? null : Number(e.target.value))
                          }
                        />
                      )}
                    </td>
                    <td>
                      <input
                        type="checkbox"
                        checked={Boolean(row.disclosure_complete)}
                        onChange={(e) => updateRow(idx, 'disclosure_complete', e.target.checked)}
                      />
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        style={{ fontSize: 11.5 }}
                        value={row.action_required}
                        onChange={(e) => updateRow(idx, 'action_required', e.target.value)}
                      />
                    </td>
                    <td>
                      {!isL8 && (
                        <button
                          type="button"
                          className="btn btn-ghost btn-sm"
                          onClick={() =>
                            onUpdateData((draft) => {
                              draft.rpt.rows.splice(idx, 1);
                            })
                          }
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
