import React from 'react';
import {
  X,
  Download,
  FileText,
  FileSpreadsheet,
  Calculator,
  Landmark,
  ShieldCheck,
  Archive,
  AlertTriangle,
  CheckCircle2,
} from 'lucide-react';
import { api } from '../api';

export default function OutputsModal({ engagement, onClose, onOpenSignOff }) {
  if (!engagement) return null;
  const { id, data, qc } = engagement;
  const meta = data.meta || {};
  const isSigned = Boolean(meta.partner_signoff);
  const critCount = qc?.critical_count || 0;
  const connectedS1 = Boolean(data.a2?.has_connected_entities_s1);

  const items = [
    {
      category: 'Statutory Audit Reports',
      icon: FileText,
      title: "Independent Auditor's Report & Statutory Financial Statements",
      subtitle: 'SME-FRS (Cap. 622 s.359) · Directors’ Report, Opinion, BS, P&L, SOCE & Notes',
      badge: isSigned ? 'Signed Ready' : 'Draft Copy',
      badgeTone: isSigned ? 'ok' : 'am',
      actions: [
        { label: 'Word (.docx)', href: api.exportStatutoryDocxUrl(id), primary: true },
        { label: 'PDF (.pdf)', href: api.exportStatutoryPdfUrl(id), primary: false },
      ],
    },
    {
      category: 'Hong Kong IRD Tax Filing',
      icon: Calculator,
      title: 'Hong Kong Profits Tax Computation (Schedule A2)',
      subtitle: `IRO Cap. 112 · ${connectedS1 ? '16.5% Connected Entity (Form S1)' : '8.25% / 16.5% Two-Tiered'} · Cap. 112AB Interest Exemption · Provisional Tax`,
      badge: 'YA 2025/26',
      badgeTone: 'sk',
      actions: [
        { label: 'Tax Comp (.pdf)', href: api.exportTaxCompPdfUrl(id), primary: true },
      ],
    },
    {
      category: 'Hong Kong IRD Tax Filing',
      icon: Landmark,
      title: 'Draft IRD Form BIR51 — Profits Tax Return (Corporations)',
      subtitle: `Structured transcription checksheet (Parts 1–10 + ${connectedS1 ? 'Form S1 Required' : 'Form S1 Check'}) for eTAX / official BIR51`,
      badge: connectedS1 ? 'BIR51 + S1' : 'BIR51 Draft',
      badgeTone: 'sk',
      actions: [
        { label: 'BIR51 Form (.pdf)', href: api.exportBir51PdfUrl(id), primary: true },
      ],
    },
    {
      category: 'Audit Working Papers & QC',
      icon: FileSpreadsheet,
      title: 'Complete Working Paper Binder (Golden Master)',
      subtitle: 'Multi-sheet Excel workbook with live formulas (A2, A3, A4, A4-1, C8, J2–J4, K1, L4–L8, RA, RPT)',
      badge: 'Live Formulas',
      badgeTone: 'ok',
      actions: [
        { label: 'Excel (.xlsx)', href: api.exportExcelUrl(id), primary: false },
      ],
    },
    {
      category: 'Audit Working Papers & QC',
      icon: ShieldCheck,
      title: 'Partner QC Gatekeeper & Audit Summary Report',
      subtitle: `Executive KPI summary and all ${qc?.total_checks || 14} automated HK CPA QC rules (QC-01 to QC-14)`,
      badge: `${qc?.passed_count || 0}/${qc?.total_checks || 14} Passed`,
      badgeTone: critCount === 0 ? 'ok' : 'cr',
      actions: [
        { label: 'QC Report (.pdf)', href: api.exportPdfUrl(id), primary: false },
      ],
    },
  ];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel" style={{ maxWidth: 780 }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            <Download size={17} /> Exports &amp; IRD Tax Filing Center
          </h2>
          <button type="button" className="btn btn-ghost btn-sm" style={{ color: '#e2e8f0' }} onClick={onClose}>
            <X size={17} />
          </button>
        </div>

        <div className="modal-body" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div style={{ fontSize: 12.5, color: '#334155', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
            <div>
              <strong>{meta.client_name}</strong>
              <div style={{ fontSize: 11.5, color: '#64748b' }}>
                IRD: {meta.ird_file_no} · FYE: {meta.year_ended} · {meta.tax_code || 'D-Code'} · {meta.entity_type || 'Standalone'}
              </div>
            </div>
            <a
              id="btn-export-filing-pack-zip"
              className="btn btn-primary"
              href={api.exportFilingPackZipUrl(id)}
              download
            >
              <Archive size={14} /> Download Complete Filing Pack (.zip)
            </a>
          </div>

          {critCount > 0 ? (
            <div className="alert-banner warning" style={{ marginBottom: 4 }}>
              <div className="alert-banner-left">
                <AlertTriangle size={16} style={{ flexShrink: 0 }} />
                <div>
                  <strong>Draft Mode ({critCount} Critical QC Exception{critCount > 1 ? 's' : ''} Open):</strong> You may download draft copies for review, but Partner Sign-Off is required before issuing final statutory reports to the IRD.
                </div>
              </div>
            </div>
          ) : (
            <div className="alert-banner success" style={{ marginBottom: 4 }}>
              <div className="alert-banner-left">
                <CheckCircle2 size={16} style={{ flexShrink: 0 }} />
                <div>
                  <strong>{isSigned ? 'Partner Signed Off — Ready for Issuance:' : 'QC Cleared — Ready for Partner Sign-Off:'}</strong> All critical Partner QC checks passed (`BS Check = 0.00`).
                </div>
              </div>
              {!isSigned && (
                <button type="button" className="btn btn-emerald btn-sm" onClick={() => { onClose(); onOpenSignOff(); }}>
                  Sign Off Now
                </button>
              )}
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {items.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.title}
                  style={{
                    border: '1px solid #e2e8f0',
                    borderRadius: 8,
                    padding: '11px 14px',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: 12,
                    background: '#f8fafc',
                  }}
                >
                  <div style={{ display: 'flex', gap: 11, alignItems: 'flex-start', minWidth: 0 }}>
                    <div
                      style={{
                        width: 34,
                        height: 34,
                        borderRadius: 7,
                        background: '#0f2537',
                        color: '#f8fafc',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexShrink: 0,
                      }}
                    >
                      <Icon size={16} />
                    </div>
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontSize: 10.5, fontWeight: 700, textTransform: 'uppercase', color: '#64748b', letterSpacing: '0.04em' }}>
                        {item.category}
                      </div>
                      <div style={{ fontSize: 13, fontWeight: 700, color: '#0f172a', display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                        <span>{item.title}</span>
                        <span
                          className={`status-pill ${
                            item.badgeTone === 'ok' ? 'pass' : item.badgeTone === 'cr' ? 'critical' : item.badgeTone === 'am' ? 'high' : 'info'
                          }`}
                        >
                          {item.badge}
                        </span>
                      </div>
                      <div style={{ fontSize: 11.5, color: '#475569', marginTop: 2 }}>{item.subtitle}</div>
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
                    {item.actions.map((act) => (
                      <a
                        key={act.label}
                        className={`btn btn-sm ${act.primary ? 'btn-primary' : 'btn-outline'}`}
                        href={act.href}
                        download
                      >
                        <Download size={12} /> {act.label}
                      </a>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="modal-footer">
          <span style={{ fontSize: 11.5, color: '#64748b' }}>
            All 6 deliverables are dynamically generated from the live database &amp; 8.25%/16.5% tax engine.
          </span>
          <button type="button" className="btn btn-outline" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
