import React from 'react';
import { AlertTriangle, CheckCircle2, Wrench } from 'lucide-react';
import { fmtHKD, fmtInt } from '../../api';
import WPHeader from './WPHeader';

export default function C8Materiality({ engagement, onUpdateData, onAutoFix }) {
  const { data, computed } = engagement;
  const c8 = data.c8;
  const cc8 = computed.c8;
  const pbt = computed.a4_1.pbt_final_2026;
  const turnover = computed.a4_1.turnover_2026;

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.c8[key] = val;
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="C8"
        subject="Audit Materiality Calculator & HKSA 320 Guardrails"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        {(cc8.mat_exceeds_pbt || cc8.tier_policy_breach) ? (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-03 Hard Guardrail Triggered: Materiality Exceeds Adjusted PBT / Firm Policy Tier</strong>
                Computed Overall Materiality (<strong>HK${fmtInt(cc8.overall_materiality)}</strong>) exceeds Adjusted PBT (
                <strong>HK${fmtHKD(pbt)}</strong>) or breaches the firm policy cap of{' '}
                <strong>{cc8.applicable_tier_pct}%</strong> for Turnover tier <strong>{cc8.applicable_tier_label}</strong>.
              </div>
            </div>
            <button
              id="btn-c8-apply-tier"
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() => onAutoFix('QC-03')}
            >
              <Wrench size={12} /> Apply {cc8.applicable_tier_pct}% Policy Tier
            </button>
          </div>
        ) : (
          <div className="alert-banner success">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>HKSA 320 Materiality Guardrail Passed</strong>
                Overall Materiality of <strong>HK${fmtInt(cc8.overall_materiality)}</strong> is safely below Adjusted PBT (
                <strong>HK${fmtHKD(pbt)}</strong>) and complies with Firm Policy ({cc8.applicable_tier_pct}% for {cc8.applicable_tier_label}).
              </div>
            </div>
          </div>
        )}

        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Overall Audit Materiality</div>
            <div
              className="summary-tile-val"
              style={{ color: cc8.mat_exceeds_pbt ? '#be123c' : '#0f2537' }}
            >
              HK${fmtInt(cc8.overall_materiality)}
            </div>
            <div className="summary-tile-sub">
              {pbt > 0 ? `${((cc8.overall_materiality / pbt) * 100).toFixed(1)}% of Adjusted PBT` : 'Primary benchmark'}
            </div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Performance Materiality ({c8.performance_pct}%)</div>
            <div className="summary-tile-val">HK${fmtInt(cc8.performance_materiality)}</div>
            <div className="summary-tile-sub">Substantive sampling threshold</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Clearly Trivial ({c8.trivial_pct}%)</div>
            <div className="summary-tile-val">HK${fmtInt(cc8.clearly_trivial)}</div>
            <div className="summary-tile-sub">SUM / PAJ posting threshold</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Adjusted PBT Ceiling</div>
            <div className="summary-tile-val" style={{ color: '#0f766e' }}>
              HK${fmtHKD(pbt, { decimals: 0 })}
            </div>
            <div className="summary-tile-sub">Linked dynamically from A4-1</div>
          </div>
        </div>

        <div className="section-bar">
          <h2>1. Firm Materiality Benchmark Policy Lookup Table</h2>
          <span className="pill info">Current Turnover: HK${fmtHKD(turnover)}</span>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 22 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Turnover / Gross Assets Tier</th>
                <th className="num">Policy Rate (%)</th>
                <th>Indicative Materiality Range</th>
                <th>Applicability</th>
              </tr>
            </thead>
            <tbody>
              {cc8.policy_tiers.map((tier) => (
                <tr
                  key={tier.label}
                  style={tier.selected ? { background: '#ecfdf5', fontWeight: 700 } : undefined}
                >
                  <td>{tier.label}</td>
                  <td className="num">{tier.pct.toFixed(2)}%</td>
                  <td>{tier.range}</td>
                  <td>
                    {tier.selected ? (
                      <span className="pill pass">APPLICABLE TIER ({tier.pct}%)</span>
                    ) : (
                      <span style={{ color: '#94a3b8' }}>—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="section-bar">
          <h2>2. Interactive Benchmark Calculation (Linked to A4 &amp; A4-1)</h2>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 18 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Select</th>
                <th>Benchmark Basis</th>
                <th className="num">Applied %</th>
                <th className="num">Audited Base (HK$)</th>
                <th className="num">Materiality (HK$)</th>
                <th>PBT Guardrail</th>
              </tr>
            </thead>
            <tbody>
              {[
                {
                  key: 'turnover',
                  pctKey: 'turnover_pct',
                  label: 'Turnover (Primary — Trading SME)',
                  base: turnover,
                  mat: cc8.mat_turnover,
                },
                {
                  key: 'gross_assets',
                  pctKey: 'gross_assets_pct',
                  label: 'Gross Assets (Total Assets per A4)',
                  base: computed.a4.gross_assets_2026,
                  mat: cc8.mat_gross_assets,
                },
                {
                  key: 'pbt',
                  pctKey: 'pbt_pct',
                  label: 'Adjusted Profit Before Taxation (A4-1)',
                  base: pbt,
                  mat: cc8.mat_pbt,
                },
              ].map((row) => {
                const selected = c8.primary_benchmark === row.key;
                const exceeds = pbt > 0 && row.mat > pbt;
                return (
                  <tr key={row.key} style={selected ? { background: '#f0f9ff' } : undefined}>
                    <td>
                      <input
                        type="radio"
                        name="primary_benchmark"
                        checked={selected}
                        onChange={() => setField('primary_benchmark', row.key)}
                      />
                    </td>
                    <td style={{ fontWeight: selected ? 700 : 500 }}>{row.label}</td>
                    <td className="num" style={{ width: 110 }}>
                      <input
                        id={`c8-pct-${row.key}`}
                        type="number"
                        step="0.1"
                        min="0.1"
                        max="25"
                        className="cell-input num"
                        value={c8[row.pctKey]}
                        onChange={(e) => setField(row.pctKey, Number(e.target.value))}
                      />
                    </td>
                    <td className="num">{fmtHKD(row.base)}</td>
                    <td className={`num ${exceeds ? 'num-neg' : ''}`} style={{ fontWeight: 700 }}>
                      {fmtInt(row.mat)}
                    </td>
                    <td>
                      {exceeds ? (
                        <span className="pill critical">EXCEEDS PBT</span>
                      ) : (
                        <span className="pill pass">SAFE (&lt; PBT)</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="form-group">
          <label>Audit Materiality Rationale &amp; Partner Sign-Off Justification</label>
          <textarea
            className="field-textarea"
            value={c8.rationale}
            onChange={(e) => setField('rationale', e.target.value)}
          />
        </div>
      </div>
    </div>
  );
}
