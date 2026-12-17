import React, { useState } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  X,
  Wrench,
  ArrowRight,
  Award,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';

export default function PartnerQCModal({
  qc,
  onClose,
  onJumpWP,
  onAutoFix,
  onProceedSignOff,
}) {
  const [fixingId, setFixingId] = useState(null);

  if (!qc) return null;

  const handleFix = async (ruleId) => {
    setFixingId(ruleId);
    try {
      await onAutoFix(ruleId);
    } finally {
      setFixingId(null);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            {qc.failed_count > 0 ? <ShieldAlert size={18} /> : <ShieldCheck size={18} />}
            Partner QC Gatekeeper Scan — {qc.passed_count}/{qc.total_checks} Passed
          </h2>
          <button
            type="button"
            className="btn btn-ghost btn-sm"
            style={{ color: '#e2e8f0' }}
            onClick={onClose}
          >
            <X size={17} />
          </button>
        </div>

        <div className="modal-body">
          <div className="summary-strip">
            <div className="summary-tile">
              <div className="summary-tile-label">Critical Exceptions</div>
              <div className="summary-tile-val" style={{ color: qc.critical_count > 0 ? '#be123c' : '#0f766e' }}>
                {qc.critical_count}
              </div>
              <div className="summary-tile-sub">Blocks Partner Sign-Off</div>
            </div>
            <div className="summary-tile">
              <div className="summary-tile-label">High Severity</div>
              <div className="summary-tile-val" style={{ color: qc.high_count > 0 ? '#b45309' : '#0f766e' }}>
                {qc.high_count}
              </div>
              <div className="summary-tile-sub">Requires Remediation</div>
            </div>
            <div className="summary-tile">
              <div className="summary-tile-label">Medium / Vouching</div>
              <div className="summary-tile-val" style={{ color: qc.medium_count > 0 ? '#0369a1' : '#0f766e' }}>
                {qc.medium_count}
              </div>
              <div className="summary-tile-sub">Evidence Check Items</div>
            </div>
            <div className="summary-tile">
              <div className="summary-tile-label">Sign-Off Status</div>
              <div className="summary-tile-val" style={{ fontSize: 14, color: qc.ready_for_signoff ? '#0f766e' : '#be123c' }}>
                {qc.ready_for_signoff ? 'CLEARED' : 'BLOCKED'}
              </div>
              <div className="summary-tile-sub">HKSA 220 / HKSQM 1</div>
            </div>
          </div>

          {qc.checks.map((chk) => {
            const isFail = chk.status === 'FAILED';
            const sevClass = chk.severity.toLowerCase();
            return (
              <div
                key={chk.id}
                className={`qc-row-card ${isFail ? `failed ${sevClass}` : 'passed'}`}
              >
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 800, fontSize: 12, color: '#0f2537' }}>
                      {chk.id}
                    </span>
                    <span className={`pill ${isFail ? sevClass : 'pass'}`}>
                      {isFail ? <AlertTriangle size={11} /> : <CheckCircle2 size={11} />}
                      {isFail ? chk.severity : 'PASSED'}
                    </span>
                    <strong style={{ fontSize: 13 }}>{chk.title}</strong>
                    {chk.affected_wps.map((wp) => (
                      <button
                        key={wp}
                        type="button"
                        className="wp-link"
                        onClick={() => {
                          onJumpWP(wp);
                          onClose();
                        }}
                      >
                        {wp}
                      </button>
                    ))}
                  </div>
                  <p style={{ margin: '6px 0 4px', fontSize: 12.5, color: '#1e293b' }}>{chk.message}</p>
                  <div style={{ fontSize: 11, color: '#64748b' }}>
                    <strong>Guardrail:</strong> {chk.guardrail}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
                  <button
                    type="button"
                    className="btn btn-outline btn-sm"
                    onClick={() => {
                      onJumpWP(chk.primary_wp);
                      onClose();
                    }}
                  >
                    Inspect <ArrowRight size={12} />
                  </button>
                  {isFail && chk.can_autofix && (
                    <button
                      id={`btn-autofix-${chk.id}`}
                      type="button"
                      className="btn btn-primary btn-sm"
                      disabled={fixingId !== null}
                      onClick={() => handleFix(chk.id)}
                    >
                      <Wrench size={12} />
                      {fixingId === chk.id ? 'Fixing…' : 'Auto-Fix'}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        <div className="modal-footer">
          <div style={{ fontSize: 12, color: '#475569' }}>
            {qc.failed_count > 0
              ? `${qc.failed_count} actionable exception(s) detected across working papers.`
              : 'All 10 HK CPA Partner QC rules verified. Binder is cleared for Partner Sign-Off.'}
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            {qc.failed_count > 0 && (
              <button
                id="btn-autofix-all"
                type="button"
                className="btn btn-primary"
                disabled={fixingId !== null}
                onClick={() => handleFix('ALL')}
              >
                <Wrench size={14} />
                {fixingId === 'ALL' ? 'Remediating All…' : 'Auto-Remediate All Exceptions'}
              </button>
            )}
            <button
              id="btn-qc-proceed-signoff"
              type="button"
              className="btn btn-signoff"
              disabled={qc.critical_count > 0}
              onClick={() => {
                onClose();
                onProceedSignOff();
              }}
            >
              <Award size={14} />
              Proceed to Partner Sign-Off
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
