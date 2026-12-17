import React from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  Award,
  Download,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import { fmtHKD } from '../api';

export default function TopBar({
  engagement,
  saving,
  onRunQC,
  onOpenSignOff,
  onOpenOutputs,
  onReset,
}) {
  if (!engagement) return null;
  const { data, computed, qc } = engagement;
  const meta = data.meta || {};
  const a4 = computed.a4;
  const bsOk = Math.abs(a4.bs_check_final) < 0.05;
  const hasExceptions = qc.failed_count > 0;
  const isSignedOff = Boolean(meta.partner_signoff);

  return (
    <header className="topbar">
      <div className="topbar-left">
        <div className="topbar-client">
          <h1>{meta.client_name}</h1>
          <div className="topbar-meta">
            <span>{meta.entity_type || 'Standalone'}</span>
            {meta.group_name && meta.group_name !== 'Standalone Clients' && (
              <>
                <span>·</span>
                <span>{meta.group_name}</span>
              </>
            )}
            <span>·</span>
            <span>IRD: {meta.ird_file_no}</span>
            <span>·</span>
            <span>FYE: {meta.year_ended}</span>
            {saving && <span style={{ color: '#0369a1', fontWeight: 700 }}>· Saving…</span>}
          </div>
        </div>
      </div>

      <div className="topbar-actions">
        <div className={`kpi-chip ${bsOk ? 'ok' : 'danger'}`} title="Assets - Liabilities - Equity must equal 0.00">
          {bsOk ? <CheckCircle2 size={13} /> : <AlertTriangle size={13} />}
          BS Check: {fmtHKD(a4.bs_check_final)}
        </div>

        {a4.is_net_liability && (
          <div className="kpi-chip danger" title="Net Liability Going Concern Trigger (HKSA 570)">
            Net Liab: HK${fmtHKD(a4.net_assets_final_2026)}
          </div>
        )}

        <button
          id="btn-run-partner-qc"
          type="button"
          className={`btn btn-qc ${!hasExceptions ? 'clean' : ''}`}
          onClick={onRunQC}
        >
          {hasExceptions ? <ShieldAlert size={14} /> : <ShieldCheck size={14} />}
          Run Partner QC
          <span className="badge-count">
            {hasExceptions ? `${qc.failed_count} Exc` : `${qc.passed_count}/${qc.total_checks}`}
          </span>
        </button>

        <button
          id="btn-partner-signoff"
          type="button"
          className={`btn ${isSignedOff ? 'btn-emerald' : 'btn-signoff'}`}
          onClick={onOpenSignOff}
        >
          <Award size={14} />
          {isSignedOff ? 'Signed Off' : 'Sign-Off'}
        </button>

        <button
          id="btn-open-outputs"
          type="button"
          className="btn btn-primary"
          onClick={onOpenOutputs}
          title="Download Audit Report (.docx/.pdf), HK Profits Tax Comp (.pdf), Draft IRD BIR51 (.pdf), Excel Binder (.xlsx) & Complete ZIP"
        >
          <Download size={13} />
          Exports &amp; Tax Filing
        </button>

        {(engagement.id === 'demo-client-a-draft' || engagement.id === 'demo-client-a-golden') && (
          <button
            id="btn-reset-demo"
            type="button"
            className="btn btn-ghost"
            onClick={onReset}
            title="Reset this demo engagement to its initial state"
          >
            <RotateCcw size={14} />
          </button>
        )}
      </div>
    </header>
  );
}
