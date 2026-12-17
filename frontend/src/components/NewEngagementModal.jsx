import React, { useState } from 'react';
import { Plus, X } from 'lucide-react';

export default function NewEngagementModal({ onClose, onCreate }) {
  const [clientName, setClientName] = useState('');
  const [irdFileNo, setIrdFileNo] = useState('27/XXXX-XXXX (REDACTED)');
  const [yearEnded, setYearEnded] = useState('31 March 2026');
  const [fyeIso, setFyeIso] = useState('2026-03-31');
  const [framework, setFramework] = useState('SME-FRS (HKICPA) / Cap. 622 s.359');
  const [cloneTemplate, setCloneTemplate] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!clientName.trim()) return;
    setSubmitting(true);
    try {
      await onCreate({
        client_name: clientName.trim(),
        ird_file_no: irdFileNo,
        year_ended: yearEnded,
        fye_iso: fyeIso,
        framework,
        clone_template: cloneTemplate,
      });
      onClose();
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel narrow" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            <Plus size={17} /> New HK SME Audit Engagement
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
            <div className="form-group" style={{ marginBottom: 12 }}>
              <label>Client Legal Name (English / Chinese)</label>
              <input
                className="field-input"
                placeholder="e.g. Pacific Harbour Trading Co., Limited (太平洋海港貿易有限公司)"
                value={clientName}
                onChange={(e) => setClientName(e.target.value)}
                required
              />
            </div>

            <div className="form-grid-2" style={{ marginBottom: 12 }}>
              <div className="form-group">
                <label>IRD File No.</label>
                <input
                  className="field-input"
                  value={irdFileNo}
                  onChange={(e) => setIrdFileNo(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label>Financial Year Ended</label>
                <input
                  className="field-input"
                  value={yearEnded}
                  onChange={(e) => setYearEnded(e.target.value)}
                />
              </div>
            </div>

            <div className="form-grid-2" style={{ marginBottom: 14 }}>
              <div className="form-group">
                <label>FYE ISO Date</label>
                <input
                  type="date"
                  className="field-input"
                  value={fyeIso}
                  onChange={(e) => setFyeIso(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label>Reporting Framework</label>
                <select
                  className="field-select"
                  value={framework}
                  onChange={(e) => setFramework(e.target.value)}
                >
                  <option value="SME-FRS (HKICPA) / Cap. 622 s.359">SME-FRS (HKICPA) / Cap. 622 s.359</option>
                  <option value="HKFRS for Private Entities">HKFRS for Private Entities</option>
                  <option value="Full HKFRS">Full HKFRS</option>
                </select>
              </div>
            </div>

            <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12.5, cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={cloneTemplate}
                onChange={(e) => setCloneTemplate(e.target.checked)}
              />
              Pre-populate with Redacted Demo Golden Master sample working papers
            </label>
          </div>

          <div className="modal-footer">
            <span style={{ fontSize: 11.5, color: '#64748b' }}>
              Creates all 20 HK CPA working paper tabs automatically
            </span>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="btn btn-outline" onClick={onClose}>
                Cancel
              </button>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting ? 'Creating…' : 'Create Engagement'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
