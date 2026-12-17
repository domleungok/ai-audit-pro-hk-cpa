import React, { useEffect, useRef, useState } from 'react';
import {
  X,
  FileCheck2,
  CheckCircle2,
  Upload,
  Sparkles,
  Check,
} from 'lucide-react';
import { api, fmtHKD } from '../api';
import PdfHighlightViewer from './PdfHighlightViewer';

export default function EvidenceVouchingDrawer({
  engagementId,
  vouchTarget,
  onClose,
  onConfirmVouch,
  onUploadEvidence,
}) {
  const [meta, setMeta] = useState(null);
  const [focusedField, setFocusedField] = useState('Amount');
  const [loading, setLoading] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const fileRef = useRef(null);

  const { wpRef, row } = vouchTarget || {};
  const evId = row?.evidence_id;

  useEffect(() => {
    let active = true;
    async function fetchMeta() {
      if (!engagementId || !evId) {
        setMeta(null);
        return;
      }
      setLoading(true);
      try {
        const res = await api.getEvidenceMeta(engagementId, evId);
        if (active) setMeta(res);
      } catch {
        if (active) setMeta(null);
      } finally {
        if (active) setLoading(false);
      }
    }
    fetchMeta();
    return () => {
      active = false;
    };
  }, [engagementId, evId]);

  if (!vouchTarget || !row) return null;

  const isFullyVouched = Boolean(row.vouch_inv && row.vouch_settle && row.vouch_gl);
  const pdfUrl = evId ? api.evidencePdfUrl(engagementId, evId) : null;
  const hkdAmt = row.hkd_amount ?? row.fy2026_hkd ?? row.orig_amount * row.fx_rate;

  const handleAutoVouch = async () => {
    setConfirming(true);
    try {
      await onConfirmVouch({
        wp_ref: wpRef,
        row_id: row.id,
        vouch_inv: true,
        vouch_settle: true,
        vouch_gl: true,
      });
    } finally {
      setConfirming(false);
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    await onUploadEvidence(wpRef, row.id, file);
    e.target.value = '';
  };

  return (
    <aside className="evidence-pane" aria-label="Split-Screen Evidence Vouching Panel">
      <div className="evidence-header">
        <h3>
          <FileCheck2 size={16} />
          Split-Screen Vouching · {wpRef} · {row.invoice_no || row.counterparty}
        </h3>
        <button
          id="btn-close-vouch-drawer"
          type="button"
          className="btn btn-ghost btn-sm"
          style={{ color: '#e2e8f0' }}
          onClick={onClose}
        >
          <X size={16} />
        </button>
      </div>

      <div className="evidence-body">
        {/* Extracted Fields Comparison & Auto-Vouch Card */}
        <div className="extract-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
            <div>
              <div style={{ fontSize: 12.5, fontWeight: 800, color: '#0f2537' }}>
                {meta?.doc_type || 'Source PDF Evidence'}
              </div>
              <div style={{ fontSize: 11, color: '#64748b' }}>
                {meta?.filename || 'No PDF attached yet — upload below'}
                {meta?.extracted?.confidence ? ` · AI Match ${meta.extracted.confidence}%` : ''}
              </div>
            </div>
            <div style={{ display: 'flex', gap: 6 }}>
              <input
                ref={fileRef}
                type="file"
                accept=".pdf"
                style={{ display: 'none' }}
                onChange={handleUpload}
              />
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => fileRef.current?.click()}
              >
                <Upload size={12} /> Replace PDF
              </button>
            </div>
          </div>

          <div className="extract-grid">
            {[
              { field: 'Date', value: meta?.extracted?.date || row.date },
              { field: 'Counterparty', value: meta?.extracted?.counterparty || row.counterparty },
              { field: 'Currency', value: meta?.extracted?.ccy || row.ccy },
              { field: 'FX Rate', value: Number(meta?.extracted?.fx_rate ?? row.fx_rate).toFixed(4) },
              {
                field: 'Amount',
                value: `${row.ccy} ${fmtHKD(row.orig_amount)} → HK$ ${fmtHKD(hkdAmt)}`,
                full: true,
              },
            ].map((item) => (
              <div
                key={item.field}
                className={`extract-field ${focusedField === item.field ? 'focused' : ''}`}
                style={item.full ? { gridColumn: '1 / -1' } : undefined}
                onClick={() => setFocusedField(item.field)}
              >
                <div className="extract-field-lbl">
                  <span>{item.field}</span>
                  <span style={{ color: '#0f766e', display: 'inline-flex', alignItems: 'center', gap: 2 }}>
                    <Check size={11} /> Agreed to GL
                  </span>
                </div>
                <div className="extract-field-val">{item.value}</div>
              </div>
            ))}
          </div>

          <div
            style={{
              marginTop: 12,
              paddingTop: 11,
              borderTop: '1px solid var(--border-light)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 10,
            }}
          >
            <div style={{ display: 'flex', gap: 6, alignItems: 'center', flexWrap: 'wrap' }}>
              <span className={`pill ${row.vouch_inv ? 'pass' : 'warn'}`}>
                Inv / Stmt: {row.vouch_inv ? 'Yes' : 'Pending'}
              </span>
              <span className={`pill ${row.vouch_settle ? 'pass' : 'warn'}`}>
                Settle / C/C: {row.vouch_settle ? 'Yes' : 'Pending'}
              </span>
              <span className={`pill ${row.vouch_gl ? 'pass' : 'warn'}`}>
                GL Tie: {row.vouch_gl ? 'Yes' : 'Pending'}
              </span>
            </div>

            <button
              id="btn-confirm-vouch-yes"
              type="button"
              className={`btn btn-sm ${isFullyVouched ? 'btn-outline' : 'btn-emerald'}`}
              onClick={handleAutoVouch}
              disabled={confirming}
            >
              {isFullyVouched ? (
                <>
                  <CheckCircle2 size={13} /> Vouched Yes / Yes / Yes
                </>
              ) : (
                <>
                  <Sparkles size={13} /> Auto-Populate Yes / Yes / Yes
                </>
              )}
            </button>
          </div>
        </div>

        {/* Live PDF Canvas with Bounding-Box Highlights */}
        {loading ? (
          <div className="extract-card" style={{ textAlign: 'center', padding: 36, color: '#64748b' }}>
            Loading PDF Evidence…
          </div>
        ) : pdfUrl ? (
          <PdfHighlightViewer
            pdfUrl={pdfUrl}
            highlights={meta?.highlights || []}
            focusedField={focusedField}
            onSelectField={setFocusedField}
          />
        ) : (
          <div className="extract-card" style={{ textAlign: 'center', padding: 30, color: '#64748b' }}>
            No source PDF linked to this row yet. Click <strong>Replace PDF</strong> above to attach one.
          </div>
        )}
      </div>
    </aside>
  );
}
