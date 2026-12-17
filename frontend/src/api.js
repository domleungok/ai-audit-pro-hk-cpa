const BASE = '';

async function req(path, opts = {}) {
  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail || detail;
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  listEngagements: () => req('/api/engagements'),
  getEngagement: (id) => req(`/api/engagements/${id}`),
  createEngagement: (payload) =>
    req('/api/engagements', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updateEngagement: (id, data, title) =>
    req(`/api/engagements/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ data, title }),
    }),
  resetEngagement: (id) =>
    req(`/api/engagements/${id}/reset`, { method: 'POST' }),
  runQCReview: (id) =>
    req(`/api/engagements/${id}/qc-review`, { method: 'POST' }),
  autoFixQC: (id, ruleId) =>
    req(`/api/engagements/${id}/qc-autofix`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rule_id: ruleId }),
    }),
  confirmVouch: (id, payload) =>
    req(`/api/engagements/${id}/vouch-confirm`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  signOff: (id, payload) =>
    req(`/api/engagements/${id}/signoff`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  bulkIngest: (id, files) => {
    const fd = new FormData();
    for (const f of files) fd.append('files', f);
    return req(`/api/engagements/${id}/ingest`, { method: 'POST', body: fd });
  },
  sampleIngest: (id) =>
    req(`/api/engagements/${id}/sample-ingest`, { method: 'POST' }),
  uploadRowEvidence: (id, wpRef, rowId, file) => {
    const fd = new FormData();
    fd.append('file', file);
    return req(`/api/engagements/${id}/evidence-upload/${encodeURIComponent(wpRef)}/${encodeURIComponent(rowId)}`, {
      method: 'POST',
      body: fd,
    });
  },
  getEvidenceMeta: (engId, evId) =>
    req(`/api/evidence/${encodeURIComponent(engId)}/${encodeURIComponent(evId)}/meta`),
  evidencePdfUrl: (engId, evId) =>
    `${BASE}/api/evidence/${encodeURIComponent(engId)}/${encodeURIComponent(evId)}/pdf`,
  exportExcelUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/excel`,
  exportPdfUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/pdf`,
  exportStatutoryDocxUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/statutory-docx`,
  exportStatutoryPdfUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/statutory-pdf`,
  exportTaxCompPdfUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/tax-computation-pdf`,
  exportBir51PdfUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/bir51-pdf`,
  exportFilingPackZipUrl: (id) => `${BASE}/api/engagements/${encodeURIComponent(id)}/export/filing-pack-zip`,
  analyzeWorkbook: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return req('/api/translator/analyze', { method: 'POST', body: fd });
  },
  analyzeAttachedWorkbook: () =>
    req('/api/translator/analyze-attached', { method: 'POST' }),
  commitTranslatedWorkbook: (analysisId, mappingOverrides = {}) =>
    req('/api/translator/commit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ analysis_id: analysisId, mapping_overrides: mappingOverrides }),
    }),
};

export function fmtHKD(val, { decimals = 2, showDashForZero = false, forceBracket = true } = {}) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  const n = Number(val);
  if (showDashForZero && Math.abs(n) < 0.005) return '—';
  const absStr = Math.abs(n).toLocaleString('en-HK', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
  if (n < -0.004) {
    return forceBracket ? `(${absStr})` : `-${absStr}`;
  }
  return absStr;
}

export function fmtInt(val) {
  return fmtHKD(val, { decimals: 0 });
}

export function fmtPct(val, decimals = 2) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  return `${Number(val).toFixed(decimals)}%`;
}
