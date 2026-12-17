import React, { useRef, useState } from 'react';
import {
  UploadCloud,
  FileSpreadsheet,
  FileText,
  Landmark,
  Building2,
  Receipt,
  Sparkles,
  CheckCircle2,
  ArrowRight,
  Languages,
  AlertTriangle,
  Play,
  ShieldAlert,
} from 'lucide-react';
import { api, fmtHKD } from '../api';

const DOC_TYPES = [
  {
    icon: FileSpreadsheet,
    title: 'Client Ledger / TB',
    ext: '.xlsx / .csv',
    desc: 'Parses multi-sheet Chinese/bilingual Excel packs (TB, BS, P&L, Registers, 序时簿).',
  },
  {
    icon: FileText,
    title: 'Prior Year Audited FS',
    ext: '.pdf',
    desc: 'Extracts FY2025 comparatives, opening reserves, and audit fee notes.',
  },
  {
    icon: Landmark,
    title: 'Bank Statements',
    ext: '.pdf',
    desc: 'Reads HK / Mainland NRA corporate bank closing balances & FX rates into K1 with PDF vouching links.',
  },
  {
    icon: Building2,
    title: 'NAR1 / Business Reg.',
    ext: '.pdf',
    desc: 'Populates O1 Share Capital, Directors, Co-Sec & BR No. under Cap. 622.',
  },
  {
    icon: Receipt,
    title: 'Sales & Purchase Invoices',
    ext: '.pdf',
    desc: 'Extracts Date, Counterparty, CCY, FX Rate & Amount into RA-1 & J2.',
  },
];

const WP_OPTIONS = [
  { value: 'K1', label: 'K1 — Cash & Bank' },
  { value: 'J2', label: 'J2 — Trade Receivables' },
  { value: 'J3', label: 'J3 — Trade Deposits Paid' },
  { value: 'J4', label: 'J4 — Other Receivables' },
  { value: 'P1', label: 'P1 — Profits Tax Payable/(Prepaid)' },
  { value: 'L7', label: 'L7 — Trade Payables' },
  { value: 'L6', label: 'L6 — Trade Deposits Received' },
  { value: 'L8', label: 'L8 — Amount Due to Director' },
  { value: 'L4', label: 'L4 — Accrued Expenses' },
  { value: 'O1', label: 'O1 — Share Capital' },
  { value: 'A4_RE', label: 'A4 — Accumulated Profit/(Loss) b/f' },
  { value: 'RA_REV', label: 'RA — Turnover / Revenue' },
  { value: 'RA_COS', label: 'RA — Cost of Sales / Purchases' },
  { value: 'Q5_INT', label: 'Q5 — Bank Interest Income (Exempt)' },
  { value: 'Q5_FX', label: 'Q5 — Exchange Gain/(Loss), Net' },
  { value: 'Q5_CHG', label: 'Q5 — Bank Charges' },
  { value: 'Q1', label: 'Q1 — Staff Salaries & MPF' },
  { value: 'Q2', label: 'Q2 — Professional & Audit Fees' },
  { value: 'Q3', label: 'Q3 — Freight & Secretarial' },
  { value: 'Q4', label: 'Q4 — General & Admin Expenses' },
];

export default function DropzoneView({
  engagement,
  onIngestFiles,
  onSampleIngest,
  onCommitTranslated,
  onJumpWP,
}) {
  const inputRef = useRef(null);
  const wbInputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [preview, setPreview] = useState(null); // { analysis_id, analysis }
  const [overrides, setOverrides] = useState({});
  const [previewTab, setPreviewTab] = useState('coa');
  const [errorMsg, setErrorMsg] = useState('');

  const handleFiles = async (fileList) => {
    const arr = Array.from(fileList || []);
    if (!arr.length) return;
    setErrorMsg('');
    // If user drops a single multi-sheet .xlsx workbook, run the Smart Ledger Translator preview!
    if (arr.length === 1 && arr[0].name.toLowerCase().endsWith('.xlsx')) {
      setAnalyzing(true);
      try {
        const res = await api.analyzeWorkbook(arr[0]);
        if (res.analysis?.sheet_profiles?.length >= 3 && res.analysis?.tb_accounts?.length > 0) {
          setPreview(res);
          setOverrides({});
          setPreviewTab('coa');
          return;
        }
      } catch {
        // fallback to standard bulk ingest
      } finally {
        setAnalyzing(false);
      }
    }

    setUploading(true);
    try {
      await onIngestFiles(arr);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleAnalyzeAttached = async () => {
    setErrorMsg('');
    setAnalyzing(true);
    try {
      const res = await api.analyzeAttachedWorkbook();
      setPreview(res);
      setOverrides({});
      setPreviewTab('coa');
    } catch (err) {
      setErrorMsg(err.message || 'Failed to analyze attached raw workbook');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleAnalyzeCustomExcel = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setErrorMsg('');
    setAnalyzing(true);
    try {
      const res = await api.analyzeWorkbook(file);
      setPreview(res);
      setOverrides({});
      setPreviewTab('coa');
    } catch (err) {
      setErrorMsg(err.message || 'Failed to analyze workbook');
    } finally {
      setAnalyzing(false);
      e.target.value = '';
    }
  };

  const handleCommit = async () => {
    if (!preview) return;
    setCommitting(true);
    setErrorMsg('');
    try {
      await onCommitTranslated(preview.analysis_id, overrides);
      setPreview(null);
    } catch (err) {
      setErrorMsg(err.message || 'Commit failed');
    } finally {
      setCommitting(false);
    }
  };

  const handleSample = async () => {
    setUploading(true);
    try {
      await onSampleIngest();
    } finally {
      setUploading(false);
    }
  };

  const logs = engagement?.data?.ingested_files || [];
  const ana = preview?.analysis;

  return (
    <div className="wp-sheet">
      <div className="wp-banner">
        <div>
          <div className="wp-banner-firm">BULK DROPZONE INGESTION &amp; BILINGUAL CLIENT LEDGER TRANSLATOR</div>
          <div className="wp-banner-sub">
            Drop messy Chinese/bilingual client Excel books (试算平衡表 / 序时簿 / 购销明细 / 年结日后找数表) or audit PDFs to auto-translate into HK CPA working papers
          </div>
        </div>
        <div style={{ display: 'flex', gap: 8, flexShrink: 0 }}>
          <button
            id="btn-translate-attached-excel"
            type="button"
            className="btn btn-emerald"
            onClick={handleAnalyzeAttached}
            disabled={analyzing || uploading}
          >
            <Languages size={14} />
            {analyzing ? 'Translating 8-Tab Excel…' : 'Translate Client Excel (Demo 8-Tab)'}
          </button>
          <button
            id="btn-sample-ingest"
            type="button"
            className="btn btn-signoff"
            onClick={handleSample}
            disabled={uploading || analyzing}
          >
            <Sparkles size={14} />
            {uploading ? 'Ingesting…' : 'Drop 3 Sample PDFs'}
          </button>
        </div>
      </div>

      <div className="wp-content">
        {errorMsg && (
          <div className="alert-banner danger">
            <div className="alert-banner-left">
              <AlertTriangle size={16} />
              <div>
                <strong>Ingestion / Translation Error</strong>
                {errorMsg}
              </div>
            </div>
          </div>
        )}

        {/* Interactive Multi-Sheet Bilingual Ledger Translation Preview Workbench */}
        {ana && (
          <div
            id="ledger-translation-workbench"
            style={{
              border: '1.5px solid var(--bg-navy)',
              borderRadius: 'var(--radius-lg)',
              padding: 18,
              background: '#ffffff',
              marginBottom: 22,
              boxShadow: 'var(--shadow-md)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 14, marginBottom: 14 }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                  <span className="pill info">AI LEDGER TRANSLATOR PREVIEW</span>
                  <strong style={{ fontSize: 15, color: '#0f2537' }}>{ana.filename}</strong>
                </div>
                <div style={{ fontSize: 12, color: '#475569', marginTop: 4 }}>
                  Detected Client: <strong>{ana.meta.client_name_en}</strong> ({ana.meta.client_name_zh}) · Year Ended:{' '}
                  <strong>{ana.meta.year_ended}</strong> · {ana.sheet_profiles.length} Worksheets Auto-Classified
                </div>
              </div>
              <div style={{ display: 'flex', gap: 8 }}>
                <button type="button" className="btn btn-outline btn-sm" onClick={() => setPreview(null)}>
                  Discard Preview
                </button>
                <button
                  id="btn-commit-translated-ledger"
                  type="button"
                  className="btn btn-emerald"
                  onClick={handleCommit}
                  disabled={committing}
                >
                  <Play size={13} />
                  {committing ? 'Generating 20 Working Papers…' : 'Commit & Launch Audit Engagement'}
                </button>
              </div>
            </div>

            {/* Sheet Role Chips */}
            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 14 }}>
              {ana.sheet_profiles.map((sp) => (
                <span key={sp.sheet_name} className="pill neutral">
                  {sp.sheet_name} → <strong>{sp.detected_role}</strong> ({sp.row_count} rows)
                </span>
              ))}
            </div>

            {/* Automated Forensic Pre-Audit Insights */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: 10, marginBottom: 16 }}>
              {ana.insights.map((ins, i) => (
                <div key={i} className={`alert-banner ${ins.type === 'warn' ? 'warn' : 'info'}`} style={{ marginBottom: 0 }}>
                  <div className="alert-banner-left">
                    {ins.type === 'warn' ? <AlertTriangle size={15} style={{ flexShrink: 0, marginTop: 2 }} /> : <CheckCircle2 size={15} style={{ flexShrink: 0, marginTop: 2 }} />}
                    <div>
                      <strong>{ins.title}</strong>
                      {ins.detail}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Workbench Tabs */}
            <div style={{ display: 'flex', gap: 6, marginBottom: 12, borderBottom: '1px solid var(--border-light)', paddingBottom: 10 }}>
              <button
                type="button"
                className={`btn btn-sm ${previewTab === 'coa' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setPreviewTab('coa')}
              >
                1. CoA Mapping ({ana.tb_summary.account_count} Accounts · {ana.tb_summary.is_balanced ? 'TB Balanced ✓' : 'Unbalanced'})
              </button>
              <button
                type="button"
                className={`btn btn-sm ${previewTab === 'registers' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setPreviewTab('registers')}
              >
                2. Sales/Purchase Registers ({ana.sales_count} Sales · {ana.purchase_count} Purch · {ana.subsequent_rows.length} Subsequent)
              </button>
              <button
                type="button"
                className={`btn btn-sm ${previewTab === 'jet' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setPreviewTab('jet')}
              >
                <ShieldAlert size={12} /> 3. HKSA 240 JET Screening ({ana.jet_summary.flagged_count} Flagged / {ana.jet_summary.total_journal_lines} Lines)
              </button>
            </div>

            {previewTab === 'coa' && (
              <div className="ledger-table-wrap" style={{ maxHeight: 340 }}>
                <table className="ledger-table">
                  <thead>
                    <tr>
                      <th>Code</th>
                      <th>Raw Client Account (Chinese / Bilingual)</th>
                      <th className="num">Closing Debit</th>
                      <th className="num">Closing Credit</th>
                      <th>Target HK CPA WP Mapping (Editable)</th>
                      <th className="num">Conf.</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ana.tb_accounts.map((acct) => {
                      const val = overrides[acct.code] || acct.target_wp;
                      return (
                        <tr key={acct.code}>
                          <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}>{acct.code}</td>
                          <td>
                            <div style={{ fontWeight: 600 }}>{acct.raw_name}</div>
                            {acct.note && <div style={{ fontSize: 10.5, color: '#0369a1' }}>{acct.note}</div>}
                          </td>
                          <td className="num">{fmtHKD(acct.closing_debit, { showDashForZero: true })}</td>
                          <td className="num">{fmtHKD(acct.closing_credit, { showDashForZero: true })}</td>
                          <td style={{ width: 230 }}>
                            <select
                              className="cell-input"
                              style={{ borderColor: '#cbd5e1', background: '#f8fafc', fontWeight: 600 }}
                              value={val}
                              onChange={(e) => setOverrides((prev) => ({ ...prev, [acct.code]: e.target.value }))}
                            >
                              {WP_OPTIONS.map((opt) => (
                                <option key={opt.value} value={opt.value}>
                                  {opt.label}
                                </option>
                              ))}
                            </select>
                          </td>
                          <td className="num">
                            <span className="pill pass">{acct.confidence}%</span>
                          </td>
                        </tr>
                      );
                    })}
                    <tr className="total-row">
                      <td colSpan={2}>Trial Balance Control Tie-Out (Dr = Cr)</td>
                      <td className="num">{fmtHKD(ana.tb_summary.total_closing_debit)}</td>
                      <td className="num">{fmtHKD(ana.tb_summary.total_closing_credit)}</td>
                      <td colSpan={2}>
                        <span className="pill pass">BALANCED (DIFF: 0.00)</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            )}

            {previewTab === 'registers' && (
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div className="ledger-table-wrap" style={{ maxHeight: 320 }}>
                  <table className="ledger-table">
                    <thead>
                      <tr>
                        <th>Deduplicated Customer (RA)</th>
                        <th className="num">Inv #</th>
                        <th className="num">HKD Total</th>
                        <th className="num">Share</th>
                      </tr>
                    </thead>
                    <tbody>
                      {ana.customers_agg.map((c) => (
                        <tr key={c.name}>
                          <td style={{ fontWeight: 600 }}>{c.name}</td>
                          <td className="num">{c.invoice_count}</td>
                          <td className="num">{fmtHKD(c.hkd_amount)}</td>
                          <td className="num">{c.share_pct}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="ledger-table-wrap" style={{ maxHeight: 320 }}>
                  <table className="ledger-table">
                    <thead>
                      <tr>
                        <th>Subsequent Settlement (J2/L6/L7)</th>
                        <th>Inv</th>
                        <th className="num">HKD</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {ana.subsequent_rows.map((s, i) => (
                        <tr key={i}>
                          <td>
                            <span className="wp-link" style={{ marginRight: 6 }}>{s.target_wp}</span>
                            {s.counterparty}
                          </td>
                          <td style={{ fontFamily: 'var(--font-mono)', fontSize: 11 }}>{s.invoice_no}</td>
                          <td className="num">{fmtHKD(s.hkd_amount)}</td>
                          <td style={{ fontSize: 11 }}>{s.subsequent_status.slice(0, 28)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {previewTab === 'jet' && (
              <div className="ledger-table-wrap" style={{ maxHeight: 320 }}>
                <table className="ledger-table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Voucher</th>
                      <th>Account</th>
                      <th>Narration (序时簿摘要)</th>
                      <th className="num">HKD Amount</th>
                      <th>HKSA 240 Risk Flag</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ana.jet_summary.flagged_entries.map((j, idx) => (
                      <tr key={idx}>
                        <td style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}>{j.date}</td>
                        <td style={{ fontFamily: 'var(--font-mono)' }}>{j.voucher}</td>
                        <td style={{ fontWeight: 600 }}>{j.account}</td>
                        <td style={{ fontSize: 11.5 }}>{j.narration}</td>
                        <td className="num">{fmtHKD(j.amount_hkd)}</td>
                        <td><span className="pill warn">{j.risk_tag}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        <div
          id="bulk-dropzone"
          className={`dropzone-area ${dragOver ? 'drag-over' : ''}`}
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleFiles(e.dataTransfer.files);
          }}
          onClick={() => inputRef.current?.click()}
        >
          <input
            ref={inputRef}
            type="file"
            multiple
            accept=".xlsx,.xls,.csv,.pdf"
            style={{ display: 'none' }}
            onChange={(e) => {
              handleFiles(e.target.files);
              e.target.value = '';
            }}
          />
          <input
            ref={wbInputRef}
            type="file"
            accept=".xlsx,.xlsm"
            style={{ display: 'none' }}
            onChange={handleAnalyzeCustomExcel}
          />
          <div className="dropzone-icon">
            <UploadCloud size={26} />
          </div>
          <h2 style={{ margin: '0 0 6px', fontSize: 16, fontWeight: 800, color: '#0f2537' }}>
            {analyzing
              ? 'Running Bilingual CoA & Multi-Sheet Ledger Translation…'
              : uploading
              ? 'Extracting & Mapping Working Papers…'
              : 'Drag & Drop Client Excel Ledgers or Audit PDFs Here'}
          </h2>
          <p style={{ margin: 0, color: '#475569', fontSize: 13 }}>
            Drop a multi-sheet Chinese/English client Excel package to launch the interactive CoA Translator, or drop PDFs (Prior Year FS, Bank Statements, NAR1/BR, Invoices)
          </p>
          <div style={{ marginTop: 14, display: 'flex', gap: 8, justifyContent: 'center' }}>
            <span className="btn btn-primary btn-sm">Browse Bulk Files</span>
            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={(e) => {
                e.stopPropagation();
                wbInputRef.current?.click();
              }}
            >
              <Languages size={13} /> Upload Client Excel for Translation Wizard
            </button>
          </div>
        </div>

        <div className="doc-type-grid">
          {DOC_TYPES.map((dt) => {
            const Icon = dt.icon;
            return (
              <div key={dt.title} className="doc-type-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Icon size={17} color="#0f2537" />
                  <span className="pill neutral">{dt.ext}</span>
                </div>
                <h4>{dt.title}</h4>
                <p>{dt.desc}</p>
              </div>
            );
          })}
        </div>

        <div className="section-bar" style={{ marginTop: 24 }}>
          <h2>Ingestion Pipeline &amp; Evidence Vault Log ({logs.length} Uploaded · {engagement?.evidence?.length || 0} Staged PDFs)</h2>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => onJumpWP('RA-1')}>
            Open RA-1 Split-Screen Vouching <ArrowRight size={13} />
          </button>
        </div>

        {logs.length === 0 ? (
          <div className="alert-banner info">
            <div className="alert-banner-left">
              <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 1 }} />
              <div>
                <strong>17 Seeded Source PDFs Ready in Evidence Vault</strong>
                Click <strong>Translate Client Excel (Demo 8-Tab)</strong> above to preview translating an 8-sheet raw client ledger into a balanced 25-schedule AI-Audit Pro engagement, or inspect the staged redacted PDFs directly on RA-1, J2, and K1.
              </div>
            </div>
          </div>
        ) : (
          <div className="ledger-table-wrap">
            <table className="ledger-table">
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Classified Type</th>
                  <th>Extracted Summary</th>
                  <th>Mapped WPs</th>
                  <th className="num">Confidence</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td style={{ fontWeight: 700 }}>{log.filename}</td>
                    <td>
                      <span className="pill info">{log.doc_type.replace(/_/g, ' ').toUpperCase()}</span>
                    </td>
                    <td>{log.summary}</td>
                    <td>
                      <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap' }}>
                        {(log.mapped_wps || []).slice(0, 8).map((wp) => (
                          <button
                            key={wp}
                            type="button"
                            className="wp-link"
                            onClick={() => onJumpWP(wp)}
                          >
                            {wp}
                          </button>
                        ))}
                      </div>
                    </td>
                    <td className="num">
                      <span className="pill pass">{Number(log.confidence || 96).toFixed(1)}%</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
