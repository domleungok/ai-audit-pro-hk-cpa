import React from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  Award,
  FileSpreadsheet,
  FileText,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import { api, fmtHKD } from '../api';

export default function TopBar({
  engagement,
  saving,
  onRunQC,
  onOpenSignOff,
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
            <span>IRD: {meta.ird_file_no}</span>
            <span>·</span>
            <span>FYE: {meta.year_ended}</span>
            <span>·</span>
            <span>{meta.framework}</span>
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
          Run Partner QC Review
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
          {isSignedOff ? 'Signed Off' : 'Partner Sign-Off'}
        </button>

        <a
          id="btn-export-statutory-docx"
          className="btn btn-primary"
          href={api.exportStatutoryDocxUrl(engagement.id)}
          download
          title="Export SME-FRS Statutory Financial Statements & Independent Auditor's Report (.docx)"
        >
          <FileText size={13} />
          FS .docx
        </a>

        <a
          id="btn-export-excel"
          className="btn btn-outline"
          href={api.exportExcelUrl(engagement.id)}
          download
          title="Export Multi-Sheet Golden Master Excel (.xlsx) with Live Formulas"
        >
          <FileSpreadsheet size={13} />
          .xlsx
        </a>

        <a
          id="btn-export-pdf"
          className="btn btn-outline"
          href={api.exportStatutoryPdfUrl(engagement.id)}
          download
          title="Export SME-FRS Statutory Financial Statements & Auditor's Report (.pdf)"
        >
          <FileText size={13} />
          FS .pdf
        </a>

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
