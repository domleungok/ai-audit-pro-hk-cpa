import React from 'react';
import { AlertTriangle, CheckCircle2, Globe2, Scale, Wrench } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

export default function A21TaxCompliance({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const a21 = data.a2_1_tax_compliance || { dipn21_factors: [] };
  const s359 = computed.s359;
  const taxC = computed.a2_1_tax;

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.a2_1_tax_compliance[key] = val;
    });
  };

  const toggleFactor = (idx) => {
    onUpdateData((draft) => {
      draft.a2_1_tax_compliance.dipn21_factors[idx].supports_offshore =
        !draft.a2_1_tax_compliance.dipn21_factors[idx].supports_offshore;
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A2-1"
        subject="Cap. 622 s.359 SME-FRS Threshold Monitor, DIPN 21 Offshore Exemption & FSIE Assessment"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {!a21.reviewed && (
          <div className="alert-banner warn">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-14 Tax Compliance Review Pending</strong>
                Confirm DIPN 21 Offshore vs. Onshore determination, FSIE passive income screening, and Cap. 622 s.359 reporting exemption sign-off.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => onAutoFix('QC-14')}>
              <Wrench size={12} /> Sign Off A2-1 Assessment
            </button>
          </div>
        )}

        {/* 1. Cap. 622 s.359 Reporting Exemption 3-Criteria Monitor */}
        <div className="section-bar">
          <h2>
            <Scale size={14} style={{ marginRight: 6, verticalAlign: 'middle' }} />
            1. Hong Kong Companies Ordinance (Cap. 622 s.359 / Schedule 3) — SME-FRS Exemption Monitor
          </h2>
          <span className={`pill ${s359.eligible ? 'pass' : 'critical'}`}>
            {s359.eligible ? `QUALIFIED (${s359.criteria_met}/3 Criteria Met — Need ≥ 2)` : `DISQUALIFIED (${s359.criteria_met}/3 — Full HKFRS Required)`}
          </span>
        </div>

        {s359.approaching_warning && (
          <div className="alert-banner warn">
            <div className="alert-banner-left">
              <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Proactive HKFRS Transition Advisory: Turnover at {s359.revenue_util_pct}% of HK$100M Statutory Cap</strong>
                Annual Revenue (<strong>HK${fmtHKD(s359.revenue)}</strong>) exceeds 75% of the Cap. 622 s.359 HK$100M threshold. Advise client management in Management Letter to monitor FY2027 revenue growth in case Full HKFRS / HKFRS for Private Entities is triggered.
              </div>
            </div>
          </div>
        )}

        <div className="summary-strip" style={{ gridTemplateColumns: 'repeat(3, minmax(0, 1fr))' }}>
          <div className="summary-tile">
            <div className="summary-tile-label">Criterion 1: Annual Revenue (&le; HK$100M)</div>
            <div className="summary-tile-val" style={{ color: s359.revenue_util_pct >= 75 ? '#b45309' : '#0f766e' }}>
              HK${fmtHKD(s359.revenue, { decimals: 0 })} ({s359.revenue_util_pct}%)
            </div>
            <div className="share-bar-track" style={{ width: '100%', marginTop: 8, height: 8 }}>
              <div
                className={`share-bar-fill ${s359.revenue_util_pct >= 75 ? 'high-conc' : ''}`}
                style={{ width: `${Math.min(100, s359.revenue_util_pct)}%` }}
              />
            </div>
            <div className="summary-tile-sub">{s359.revenue_ok ? 'Within HK$100M limit ✓' : 'EXCEEDS HK$100M LIMIT'}</div>
          </div>

          <div className="summary-tile">
            <div className="summary-tile-label">Criterion 2: Total Assets (&le; HK$100M)</div>
            <div className="summary-tile-val" style={{ color: s359.assets_ok ? '#0f766e' : '#be123c' }}>
              HK${fmtHKD(s359.assets, { decimals: 0 })} ({s359.assets_util_pct}%)
            </div>
            <div className="share-bar-track" style={{ width: '100%', marginTop: 8, height: 8 }}>
              <div className="share-bar-fill" style={{ width: `${Math.min(100, s359.assets_util_pct)}%` }} />
            </div>
            <div className="summary-tile-sub">{s359.assets_ok ? 'Within HK$100M limit ✓' : 'EXCEEDS HK$100M LIMIT'}</div>
          </div>

          <div className="summary-tile">
            <div className="summary-tile-label">Criterion 3: Average Employees (&le; 100)</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 6 }}>
              <input
                type="number"
                min="0"
                className="field-input"
                style={{ width: 90, fontFamily: 'var(--font-mono)', fontWeight: 700 }}
                value={a21.average_employees ?? 0}
                onChange={(e) => setField('average_employees', Number(e.target.value))}
              />
              <span className={`pill ${s359.employees_ok ? 'pass' : 'critical'}`}>
                {s359.employees_ok ? '≤ 100 Staff ✓' : '> 100 Staff'}
              </span>
            </div>
            <div className="summary-tile-sub">Verified against IR56B Employer&apos;s Return</div>
          </div>
        </div>

        {/* 2. DIPN 21 Offshore Profits Tax Exemption Operations Test */}
        <div className="section-bar" style={{ marginTop: 22 }}>
          <h2>
            <Globe2 size={14} style={{ marginRight: 6, verticalAlign: 'middle' }} />
            2. HK Offshore Profits Tax Claim Assessment (IRD DIPN 21 Operations Test)
          </h2>
          <span className={`pill ${taxC.offshore_score_pct >= 66.7 ? 'pass' : 'warn'}`}>
            Offshore Score: {taxC.offshore_yes_count}/{taxC.offshore_total_factors} ({taxC.offshore_score_pct}%)
          </span>
        </div>

        <div className="alert-banner info" style={{ marginBottom: 12 }}>
          <div className="alert-banner-left">
            <CheckCircle2 size={16} style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <strong>AI-APM DIPN 21 Verdict: {taxC.offshore_verdict}</strong>
              Because HSBC Hong Kong banking, HK trading counterparties (&gt;60% HK entities), and HK bonded logistics create strong Hong Kong nexus, electing 8.25% two-tiered onshore tax (HK$157,692) avoids protracted IRD offshore query risk.
            </div>
          </div>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 20 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>DIPN 21 Operations Factor</th>
                <th>Observed Client Fact Pattern</th>
                <th>Supports Offshore Claim?</th>
              </tr>
            </thead>
            <tbody>
              {(a21.dipn21_factors || []).map((f, idx) => (
                <tr key={f.id}>
                  <td style={{ fontWeight: 700 }}>{f.factor}</td>
                  <td>
                    <input
                      className="cell-input"
                      value={f.location}
                      onChange={(e) =>
                        onUpdateData((draft) => {
                          draft.a2_1_tax_compliance.dipn21_factors[idx].location = e.target.value;
                        })
                      }
                    />
                  </td>
                  <td style={{ width: 170 }}>
                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, cursor: 'pointer' }}>
                      <input type="checkbox" checked={Boolean(f.supports_offshore)} onChange={() => toggleFactor(idx)} />
                      <span className={`pill ${f.supports_offshore ? 'pass' : 'warn'}`}>
                        {f.supports_offshore ? 'Offshore Factor' : 'HK Onshore Nexus'}
                      </span>
                    </label>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* 3. FSIE (Foreign-Sourced Income Exemption — IRO s.15H-15T) */}
        <div className="section-bar">
          <h2>3. Foreign-Sourced Income Exemption (FSIE — IRO s.15H–15T) Screening</h2>
          <span className={`pill ${taxC.fsie_in_scope ? 'warn' : 'pass'}`}>
            {taxC.fsie_in_scope ? 'IN SCOPE — Economic Substance Required' : 'OUT OF SCOPE / NIL PASSIVE INCOME'}
          </span>
        </div>

        <div className="form-grid-2" style={{ marginBottom: 12 }}>
          <div className="form-group">
            <label>MNE Group Membership &amp; Review Sign-Off</label>
            <div style={{ display: 'flex', gap: 18, marginTop: 6, flexWrap: 'wrap' }}>
              <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, cursor: 'pointer', fontWeight: 600 }}>
                <input
                  type="checkbox"
                  checked={Boolean(a21.fsie_is_mne_group)}
                  onChange={(e) => setField('fsie_is_mne_group', e.target.checked)}
                />
                Constituent Entity of MNE Group
              </label>
              <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, cursor: 'pointer', fontWeight: 700, color: '#0f766e' }}>
                <input
                  type="checkbox"
                  checked={Boolean(a21.reviewed)}
                  onChange={(e) => setField('reviewed', e.target.checked)}
                />
                Partner / Tax Manager Reviewed A2-1 ✓
              </label>
            </div>
          </div>

          <div className="form-group">
            <label>Foreign-Sourced Passive Income Received in HK (Div / Int / Disposal / IP — HK$)</label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 6 }}>
              {['fsie_foreign_dividends', 'fsie_foreign_interest', 'fsie_foreign_disposal_gain', 'fsie_foreign_ip_income'].map((k) => (
                <input
                  key={k}
                  type="number"
                  className="field-input"
                  style={{ fontFamily: 'var(--font-mono)' }}
                  title={k}
                  value={a21[k] ?? 0}
                  onChange={(e) => setField(k, Number(e.target.value))}
                />
              ))}
            </div>
          </div>
        </div>

        <div className="form-group">
          <label>FSIE &amp; DIPN 21 Audit Documentation Conclusion</label>
          <textarea
            className="field-textarea"
            value={a21.fsie_conclusion || ''}
            onChange={(e) => setField('fsie_conclusion', e.target.value)}
          />
        </div>
      </div>
    </div>
  );
}
