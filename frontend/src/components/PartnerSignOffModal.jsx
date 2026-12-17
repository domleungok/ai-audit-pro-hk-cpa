import React, { useState } from 'react';
import { Award, X, ShieldAlert, CheckCircle2, FileSpreadsheet, FileText } from 'lucide-react';
import { api } from '../api';

export default function PartnerSignOffModal({ engagement, onClose, onSubmitSignOff }) {
  const existing = engagement?.data?.meta?.partner_signoff;
  const qc = engagement?.qc;

  const [partnerName, setPartnerName] = useState(existing?.partner_name || 'Partner A, FCPA (Practising)');
  const [pcNo, setPcNo] = useState(existing?.pc_no || 'P0XXXX (REDACTED)');
  const [opinion, setOpinion] = useState(
    existing?.opinion ||
      'Unqualified (True and Fair View under SME-FRS with Going Concern Material Uncertainty Note)'
  );
  const [remarks, setRemarks] = useState(
    existing?.remarks ||
      'Partner QC Gatekeeper verified 14/14 checks. Director Letter of Financial Support sighted on L8.'
  );
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  if (!engagement) return null;
  const blocked = qc.critical_count > 0;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await onSubmitSignOff({ partner_name: partnerName, pc_no: pcNo, opinion, remarks });
    } catch (err) {
      setError(err.message || 'Sign-off blocked');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel narrow" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            <Award size={18} />
            Engagement Partner Sign-Off &amp; Export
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

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {blocked ? (
              <div className="alert-banner danger">
                <div className="alert-banner-left">
                  <ShieldAlert size={18} style={{ flexShrink: 0 }} />
                  <div>
                    <strong>Sign-Off Blocked by Partner QC Gatekeeper</strong>
                    {qc.critical_count} Critical exception(s) remain unresolved. Close this dialog and click{' '}
                    <strong>Run Partner QC Review</strong> to remediate them before Partner sign-off.
                  </div>
                </div>
              </div>
            ) : existing ? (
              <div className="alert-banner success">
                <div className="alert-banner-left">
                  <CheckCircle2 size={18} style={{ flexShrink: 0 }} />
                  <div>
                    <strong>Audit Binder Signed Off</strong>
                    Signed by {existing.partner_name} (PC No. {existing.pc_no}) on{' '}
                    {new Date(existing.signed_at).toLocaleString()}
                  </div>
                </div>
              </div>
            ) : (
              <div className="alert-banner success">
                <div className="alert-banner-left">
                  <CheckCircle2 size={18} style={{ flexShrink: 0 }} />
                  <div>
                    <strong>Partner QC Gatekeeper Cleared ({qc.passed_count}/{qc.total_checks})</strong>
                    Zero critical exceptions. Ready for Practising Partner statutory sign-off under HKSA 220.
                  </div>
                </div>
              </div>
            )}

            {error && <div className="alert-banner danger">{error}</div>}

            <div className="form-grid-2" style={{ marginBottom: 14 }}>
              <div className="form-group">
                <label>Engagement Partner (HKICPA Practising)</label>
                <input
                  className="field-input"
                  value={partnerName}
                  onChange={(e) => setPartnerName(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label>Practising Certificate No.</label>
                <input
                  className="field-input"
                  value={pcNo}
                  onChange={(e) => setPcNo(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="form-group" style={{ marginBottom: 14 }}>
              <label>Statutory Audit Opinion (Cap. 622 s.405)</label>
              <select className="field-select" value={opinion} onChange={(e) => setOpinion(e.target.value)}>
                <option value="Unqualified (True and Fair View under SME-FRS with Going Concern Material Uncertainty Note)">
                  Unqualified — SME-FRS w/ Going Concern Note (HKSA 570)
                </option>
                <option value="Unqualified (True and Fair View under SME-FRS)">
                  Unqualified — Standard SME-FRS
                </option>
                <option value="Unqualified (True and Fair View under HKFRS)">
                  Unqualified — Full HKFRS
                </option>
                <option value="Qualified Opinion (Except For)">Qualified Opinion (Except For)</option>
              </select>
            </div>

            <div className="form-group">
              <label>Partner Review Remarks</label>
              <textarea
                className="field-textarea"
                value={remarks}
                onChange={(e) => setRemarks(e.target.value)}
              />
            </div>
          </div>

          <div className="modal-footer">
            <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap' }}>
              <a className="btn btn-primary btn-sm" href={api.exportStatutoryDocxUrl(engagement.id)} download>
                <FileText size={12} /> Statutory FS (.docx)
              </a>
              <a className="btn btn-outline btn-sm" href={api.exportStatutoryPdfUrl(engagement.id)} download>
                <FileText size={12} /> Statutory FS (.pdf)
              </a>
              <a className="btn btn-outline btn-sm" href={api.exportExcelUrl(engagement.id)} download>
                <FileSpreadsheet size={12} /> Binder (.xlsx)
              </a>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="btn btn-outline" onClick={onClose}>
                Cancel
              </button>
              <button
                id="btn-confirm-partner-signoff"
                type="submit"
                className="btn btn-signoff"
                disabled={blocked || submitting}
              >
                <Award size={14} />
                {submitting ? 'Signing…' : existing ? 'Update Sign-Off' : 'Approve & Sign Off'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
