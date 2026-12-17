import React from 'react';
import { AlertTriangle, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function C3PlanningMemo({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const c3 = data.c3;
  const turnover = computed.a4_1.turnover_2026;
  const dormantConflict =
    turnover > 0 &&
    (c3.b9_activity_status === 'Dormant' || (c3.b9_nature_of_business || '').toLowerCase().includes('dormant'));
  const fyeYear = (data.meta.fye_iso || '2026').slice(0, 4);
  const staleCode = !(c3.b7_chargeable_code || '').includes(fyeYear);

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.c3[key] = val;
    });
  };

  const totalHours =
    Number(c3.b7_hours_partner || 0) + Number(c3.b7_hours_senior || 0) + Number(c3.b7_hours_junior || 0);

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="C3"
        subject="Audit Planning Memorandum (HKSA 300)"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {dormantConflict && (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-01 Guardrail Breach: Dormant vs. Active Revenue Contradiction</strong>
                Section B9 marks this company as <strong>Dormant</strong>, contradicting audited FY2026 Turnover of{' '}
                <strong>HK${fmtHKD(turnover)}</strong> on A4-1.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-01')}>
              <Wrench size={12} /> Fix B9 to Active
            </button>
          </div>
        )}

        {staleCode && (
          <div className="alert-banner warn">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-02 Warning: Stale Chargeable Code Detected</strong>
                Audit code <code>{c3.b7_chargeable_code}</code> does not match Engagement FYE ({data.meta.year_ended}).
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-02')}>
              <Wrench size={12} /> Sync to FY{fyeYear}
            </button>
          </div>
        )}

        <div className="section-bar">
          <h2>Section A: Administration, Client Management &amp; Independence</h2>
        </div>

        <div className="form-grid-2" style={{ marginBottom: 18 }}>
          <div className="form-group">
            <label>A1. First Things To Do</label>
            <textarea
              className="field-textarea"
              value={c3.a1_first_things}
              onChange={(e) => setField('a1_first_things', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>A2. Client Assistance Required (PBC)</label>
            <textarea
              className="field-textarea"
              value={c3.a2_client_assistance}
              onChange={(e) => setField('a2_client_assistance', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>A3. Client Management &amp; Key Officers</label>
            <textarea
              className="field-textarea"
              value={c3.a3_client_management}
              onChange={(e) => setField('a3_client_management', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>A4. Acceptance &amp; Independence (HKSA 220 / HKSQM 1)</label>
            <textarea
              className="field-textarea"
              value={c3.a4_independence}
              onChange={(e) => setField('a4_independence', e.target.value)}
            />
          </div>
        </div>

        <div className="section-bar">
          <h2>Section B: Overall Audit Strategy &amp; Risk Assessment</h2>
        </div>

        <div className="form-grid-2" style={{ marginBottom: 14 }}>
          <div className="form-group">
            <label>B1. Laws &amp; Regulations</label>
            <input className="field-input" value={c3.b1_laws} onChange={(e) => setField('b1_laws', e.target.value)} />
          </div>
          <div className="form-group">
            <label>B2. Statutory Audit Scope</label>
            <input className="field-input" value={c3.b2_scope} onChange={(e) => setField('b2_scope', e.target.value)} />
          </div>
          <div className="form-group">
            <label>B3. Audit Opinion Target</label>
            <input className="field-input" value={c3.b3_opinion} onChange={(e) => setField('b3_opinion', e.target.value)} />
          </div>
          <div className="form-group">
            <label>B4. Financial Reporting Framework</label>
            <input
              className="field-input"
              value={c3.b4_framework}
              onChange={(e) => setField('b4_framework', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>B5. Services Required</label>
            <input
              className="field-input"
              value={c3.b5_services}
              onChange={(e) => setField('b5_services', e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>B6. Audit Timetable &amp; IRD Filing Code</label>
            <input
              className="field-input"
              value={c3.b6_timetable}
              onChange={(e) => setField('b6_timetable', e.target.value)}
            />
          </div>
        </div>

        <div className="summary-strip" style={{ marginTop: 14 }}>
          <div className="summary-tile">
            <div className="summary-tile-label">B7. Chargeable Code</div>
            <input
              className="field-input"
              style={{ marginTop: 6, fontFamily: 'var(--font-mono)', fontWeight: 700 }}
              value={c3.b7_chargeable_code}
              onChange={(e) => setField('b7_chargeable_code', e.target.value)}
            />
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Audit Fee Budget (HK$)</div>
            <input
              type="number"
              step="0.01"
              className="field-input"
              style={{ marginTop: 6, fontFamily: 'var(--font-mono)', fontWeight: 700 }}
              value={c3.b7_budget_hkd}
              onChange={(e) => setField('b7_budget_hkd', Number(e.target.value))}
            />
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Staffing Hours ({totalHours} hrs)</div>
            <div style={{ display: 'flex', gap: 6, marginTop: 6 }}>
              <input
                type="number"
                className="field-input"
                title="Partner hrs"
                value={c3.b7_hours_partner}
                onChange={(e) => setField('b7_hours_partner', Number(e.target.value))}
              />
              <input
                type="number"
                className="field-input"
                title="Senior hrs"
                value={c3.b7_hours_senior}
                onChange={(e) => setField('b7_hours_senior', Number(e.target.value))}
              />
              <input
                type="number"
                className="field-input"
                title="Junior hrs"
                value={c3.b7_hours_junior}
                onChange={(e) => setField('b7_hours_junior', Number(e.target.value))}
              />
            </div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">B9. Activity Classification</div>
            <select
              id="c3-activity-status"
              className="field-select"
              style={{ marginTop: 6, fontWeight: 700 }}
              value={c3.b9_activity_status}
              onChange={(e) => setField('b9_activity_status', e.target.value)}
            >
              <option value="Active">Active Trading Entity</option>
              <option value="Dormant">Dormant (Cap. 622 s.5)</option>
            </select>
          </div>
        </div>

        <div className="form-group" style={{ marginBottom: 14 }}>
          <label>B8. Key Audit Focus Areas &amp; Significant Risks</label>
          <textarea
            className="field-textarea"
            value={c3.b8_focus_areas}
            onChange={(e) => setField('b8_focus_areas', e.target.value)}
          />
        </div>

        <div className="form-group">
          <label>B9. Principal Nature of Business</label>
          <textarea
            className="field-textarea"
            value={c3.b9_nature_of_business}
            onChange={(e) => setField('b9_nature_of_business', e.target.value)}
          />
        </div>
      </div>
    </div>
  );
}
