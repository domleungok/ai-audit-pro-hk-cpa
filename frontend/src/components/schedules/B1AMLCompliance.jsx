import React from 'react';
import { ShieldCheck, AlertTriangle, Plus, Trash2, Wrench } from 'lucide-react';
import WPHeader from './WPHeader';

export default function B1AMLCompliance({ engagement, onUpdateData, onAutoFix }) {
  const { data } = engagement;
  const b1 = data.b1_aml || { ubos: [] };
  const isComplete =
    Boolean(b1.cdd_completed) &&
    Boolean(b1.scr_verified) &&
    (b1.pep_sanctions_status || '').toUpperCase() === 'CLEAR' &&
    Boolean(b1.engagement_letter_signed);

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.b1_aml[key] = val;
    });
  };

  const updateUbo = (idx, field, val) => {
    onUpdateData((draft) => {
      draft.b1_aml.ubos[idx][field] = val;
    });
  };

  const addUbo = () => {
    onUpdateData((draft) => {
      draft.b1_aml.ubos.push({
        id: `ubo-${Date.now()}`,
        name: 'New Beneficial Owner',
        role: 'Shareholder (>25%)',
        ownership_pct: 25,
        id_doc: 'HKID / Passport Sighted',
        nationality: 'Hong Kong',
        pep_match: 'No Match',
        scr_entered: true,
      });
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="B1-B4"
        subject="Client Acceptance, Independence, AML / KYC & SCR Verification (Cap. 615 / HKSQM 1)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {!isComplete ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-11 AFRC / Cap. 615 Mandatory Acceptance Gate Incomplete</strong>
                Client CDD/KYC, Significant Controllers Register (SCR), PEP/Sanctions screening, and Signed Engagement Letter must all be cleared before Partner Sign-Off.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-11')}>
              <Wrench size={12} /> Complete AML &amp; Acceptance
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <ShieldCheck size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Cap. 615 AML/KYC, SCR Register &amp; HKSQM 1 Acceptance Cleared</strong>
                Beneficial ownership verified to SCR, PEP/Sanctions watchlist returned CLEAR, and Engagement Letter signed.
              </div>
            </div>
          </div>
        )}

        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">B1. CDD / KYC Status</div>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, marginTop: 8, fontWeight: 700, cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={Boolean(b1.cdd_completed)}
                onChange={(e) => setField('cdd_completed', e.target.checked)}
              />
              {b1.cdd_completed ? 'Verified ✓' : 'Pending CDD'}
            </label>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">B2. SCR Register (Cap. 622)</div>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, marginTop: 8, fontWeight: 700, cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={Boolean(b1.scr_verified)}
                onChange={(e) => setField('scr_verified', e.target.checked)}
              />
              {b1.scr_verified ? 'SCR Sighted ✓' : 'Pending SCR'}
            </label>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">B3. PEP &amp; Sanctions Screening</div>
            <select
              className="field-select"
              style={{ marginTop: 6, fontWeight: 700 }}
              value={b1.pep_sanctions_status || 'PENDING'}
              onChange={(e) => setField('pep_sanctions_status', e.target.value)}
            >
              <option value="CLEAR">CLEAR — No PEP / Sanctions Match</option>
              <option value="PENDING">PENDING — Screening Required</option>
              <option value="FLAGGED">FLAGGED — Enhanced Due Diligence (EDD)</option>
            </select>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">B4. Engagement Letter</div>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, marginTop: 8, fontWeight: 700, cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={Boolean(b1.engagement_letter_signed)}
                onChange={(e) => setField('engagement_letter_signed', e.target.checked)}
              />
              {b1.engagement_letter_signed ? `Signed (${b1.engagement_letter_date})` : 'Unsigned'}
            </label>
          </div>
        </div>

        <div className="form-grid-2" style={{ marginBottom: 18 }}>
          <div className="form-group">
            <label>AML / CTF Risk Rating (HKICPA AML Guidelines)</label>
            <input
              className="field-input"
              value={b1.aml_risk_rating || ''}
              onChange={(e) => setField('aml_risk_rating', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Designated Representative for SCR (Cap. 622 s.653ZC)</label>
            <input
              className="field-input"
              value={b1.designated_representative || ''}
              onChange={(e) => setField('designated_representative', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Screening Watchlist Source &amp; Date</label>
            <input
              className="field-input"
              value={`${b1.pep_screening_source || ''} (${b1.pep_screened_date || ''})`}
              onChange={(e) => setField('pep_screening_source', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Prior Auditor Professional Clearance / Continuing Audit</label>
            <input
              className="field-input"
              value={b1.prior_auditor_clearance || ''}
              onChange={(e) => setField('prior_auditor_clearance', e.target.value)}
            />
          </div>
        </div>

        <div className="section-bar">
          <h2>Ultimate Beneficial Owners (UBO ≥ 25%) &amp; Significant Controllers Register (SCR)</h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addUbo}>
            <Plus size={12} /> Add UBO / Controller
          </button>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Beneficial Owner / Director Name</th>
                <th>Role</th>
                <th className="num">Share %</th>
                <th>Identity Document Sighted</th>
                <th>Nationality</th>
                <th>PEP Match</th>
                <th>In SCR</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {(b1.ubos || []).map((ubo, idx) => (
                <tr key={ubo.id}>
                  <td>
                    <input
                      className="cell-input"
                      style={{ fontWeight: 700 }}
                      value={ubo.name}
                      onChange={(e) => updateUbo(idx, 'name', e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      value={ubo.role}
                      onChange={(e) => updateUbo(idx, 'role', e.target.value)}
                    />
                  </td>
                  <td className="num" style={{ width: 82 }}>
                    <input
                      type="number"
                      className="cell-input num"
                      value={ubo.ownership_pct}
                      onChange={(e) => updateUbo(idx, 'ownership_pct', Number(e.target.value))}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      value={ubo.id_doc}
                      onChange={(e) => updateUbo(idx, 'id_doc', e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      className="cell-input"
                      value={ubo.nationality}
                      onChange={(e) => updateUbo(idx, 'nationality', e.target.value)}
                    />
                  </td>
                  <td>
                    <span className={`pill ${ubo.pep_match === 'No Match' ? 'pass' : 'critical'}`}>
                      {ubo.pep_match}
                    </span>
                  </td>
                  <td>
                    <input
                      type="checkbox"
                      checked={Boolean(ubo.scr_entered)}
                      onChange={(e) => updateUbo(idx, 'scr_entered', e.target.checked)}
                    />
                  </td>
                  <td>
                    {idx > 0 && (
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() =>
                          onUpdateData((draft) => {
                            draft.b1_aml.ubos.splice(idx, 1);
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
