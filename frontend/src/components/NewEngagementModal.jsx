import React, { useState } from 'react';
import { Plus, X, GitBranch } from 'lucide-react';

export default function NewEngagementModal({ engagements = [], defaultParent = null, onClose, onCreate }) {
  const [entityType, setEntityType] = useState(defaultParent ? 'Subsidiary' : 'Standalone');
  const [parentId, setParentId] = useState(defaultParent?.id || '');
  const [groupName, setGroupName] = useState(defaultParent?.group_name || 'Standalone Clients');
  const [ownershipPct, setOwnershipPct] = useState(100);
  const [jurisdiction, setJurisdiction] = useState('Hong Kong SAR');
  const [taxCode, setTaxCode] = useState('D-Code');
  const [clientName, setClientName] = useState('');
  const [irdFileNo, setIrdFileNo] = useState('27/XXXX-XXXX (REDACTED)');
  const [yearEnded, setYearEnded] = useState('31 March 2026');
  const [fyeIso, setFyeIso] = useState('2026-03-31');
  const [framework, setFramework] = useState('SME-FRS (HKICPA) / Cap. 622 s.359');
  const [hasConnectedS1, setHasConnectedS1] = useState(Boolean(defaultParent));
  const [cloneTemplate, setCloneTemplate] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const isSub = entityType === 'Subsidiary' || entityType === 'Associate';
  const parentCandidates = engagements.filter((e) => e.entity_type !== 'Subsidiary' && e.entity_type !== 'Associate');

  const handleEntityTypeChange = (val) => {
    setEntityType(val);
    if (val === 'Subsidiary' || val === 'Associate') {
      setHasConnectedS1(true);
      if (!parentId && parentCandidates.length) {
        setParentId(parentCandidates[0].id);
        setGroupName(parentCandidates[0].group_name || 'Client Group');
      }
    } else if (val === 'Holding Company') {
      setParentId('');
      setHasConnectedS1(false);
      if (groupName === 'Standalone Clients' && clientName) {
        setGroupName(`${clientName.split(' ')[0]} Group`);
      }
    } else {
      setParentId('');
      setHasConnectedS1(false);
    }
  };

  const handleParentChange = (pid) => {
    setParentId(pid);
    const p = engagements.find((e) => e.id === pid);
    if (p) setGroupName(p.group_name || 'Client Group');
  };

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
        group_name: groupName.trim() || (entityType === 'Holding Company' ? `${clientName.trim().slice(0, 22)} Group` : 'Standalone Clients'),
        entity_type: entityType,
        parent_engagement_id: isSub && parentId ? parentId : null,
        ownership_pct: isSub ? Number(ownershipPct) || 100 : 100,
        jurisdiction,
        tax_code: taxCode,
        has_connected_s1: hasConnectedS1,
        clone_template: cloneTemplate,
      });
      onClose();
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel" style={{ maxWidth: 620 }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            {isSub ? <GitBranch size={17} /> : <Plus size={17} />}
            {defaultParent ? `Add Subsidiary under ${defaultParent.client_short || defaultParent.title}` : 'New HK Client / Group / Subsidiary'}
          </h2>
          <button type="button" className="btn btn-ghost btn-sm" style={{ color: '#e2e8f0' }} onClick={onClose}>
            <X size={17} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-grid-2" style={{ marginBottom: 12 }}>
              <div className="form-group">
                <label>Entity Role / Structure</label>
                <select className="field-select" value={entityType} onChange={(e) => handleEntityTypeChange(e.target.value)}>
                  <option value="Standalone">Standalone Company</option>
                  <option value="Holding Company">Holding Company (New Group)</option>
                  <option value="Subsidiary">Subsidiary (Linked to Parent)</option>
                  <option value="Associate">Associate / JV (20%–50%)</option>
                </select>
              </div>
              <div className="form-group">
                <label>Client Group Name</label>
                <input
                  className="field-input"
                  value={groupName}
                  onChange={(e) => setGroupName(e.target.value)}
                  placeholder="e.g. Apex NutriHealth Group"
                />
              </div>
            </div>

            {isSub && (
              <div className="form-grid-2" style={{ marginBottom: 12, padding: 10, background: '#f0f9ff', border: '1px solid #bae6fd', borderRadius: 7 }}>
                <div className="form-group">
                  <label>Parent / Holding Company</label>
                  <select className="field-select" value={parentId} onChange={(e) => handleParentChange(e.target.value)}>
                    <option value="">— Select Parent Entity —</option>
                    {parentCandidates.map((p) => (
                      <option key={p.id} value={p.id}>{p.client_name}</option>
                    ))}
                  </select>
                </div>
                <div className="form-group">
                  <label>Direct Ownership (%)</label>
                  <input
                    type="number"
                    min="1"
                    max="100"
                    step="0.5"
                    className="field-input"
                    value={ownershipPct}
                    onChange={(e) => setOwnershipPct(e.target.value)}
                  />
                </div>
              </div>
            )}

            <div className="form-group" style={{ marginBottom: 12 }}>
              <label>Client Legal Name (English / Chinese)</label>
              <input
                className="field-input"
                placeholder="e.g. Victoria Harbour Logistics Limited (維港物流有限公司)"
                value={clientName}
                onChange={(e) => setClientName(e.target.value)}
                required
              />
            </div>

            <div className="form-grid-2" style={{ marginBottom: 12 }}>
              <div className="form-group">
                <label>IRD File No.</label>
                <input className="field-input" value={irdFileNo} onChange={(e) => setIrdFileNo(e.target.value)} />
              </div>
              <div className="form-group">
                <label>Jurisdiction</label>
                <select className="field-select" value={jurisdiction} onChange={(e) => setJurisdiction(e.target.value)}>
                  <option value="Hong Kong SAR">Hong Kong SAR</option>
                  <option value="Mainland China (WFOE)">Mainland China (WFOE)</option>
                  <option value="Macau SAR">Macau SAR</option>
                  <option value="BVI">British Virgin Islands (BVI)</option>
                  <option value="Cayman Islands">Cayman Islands</option>
                  <option value="Singapore">Singapore</option>
                </select>
              </div>
            </div>

            <div className="form-grid-2" style={{ marginBottom: 12 }}>
              <div className="form-group">
                <label>FYE Date / Block Extension Code</label>
                <div style={{ display: 'flex', gap: 6 }}>
                  <input type="date" className="field-input" style={{ flex: 1 }} value={fyeIso} onChange={(e) => setFyeIso(e.target.value)} />
                  <select className="field-select" style={{ width: 96 }} value={taxCode} onChange={(e) => setTaxCode(e.target.value)}>
                    <option value="D-Code">D-Code</option>
                    <option value="N-Code">N-Code</option>
                    <option value="M-Code">M-Code</option>
                  </select>
                </div>
              </div>
              <div className="form-group">
                <label>Reporting Framework</label>
                <select className="field-select" value={framework} onChange={(e) => setFramework(e.target.value)}>
                  <option value="SME-FRS (HKICPA) / Cap. 622 s.359">SME-FRS (HKICPA) / Cap. 622 s.359</option>
                  <option value="HKFRS for Private Entities">HKFRS for Private Entities</option>
                  <option value="Full HKFRS (Consolidated)">Full HKFRS (Consolidated)</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginTop: 6 }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12.2, cursor: 'pointer', color: isSub ? '#92400e' : '#334155' }}>
                <input type="checkbox" checked={hasConnectedS1} onChange={(e) => setHasConnectedS1(e.target.checked)} />
                Connected entity — another group company elects 8.25% two-tiered tax (apply 16.5% / IRD Form S1)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12.2, cursor: 'pointer' }}>
                <input type="checkbox" checked={cloneTemplate} onChange={(e) => setCloneTemplate(e.target.checked)} />
                Pre-populate with Redacted Demo Golden Master sample working papers
              </label>
            </div>
          </div>

          <div className="modal-footer">
            <span style={{ fontSize: 11.5, color: '#64748b' }}>
              Creates all 25 HK CPA working paper tabs automatically
            </span>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="btn btn-outline" onClick={onClose}>Cancel</button>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting ? 'Creating…' : isSub ? 'Create Subsidiary' : 'Create Engagement'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
