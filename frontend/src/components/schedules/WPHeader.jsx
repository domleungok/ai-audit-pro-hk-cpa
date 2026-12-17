import React from 'react';
import { AlertTriangle, Wrench } from 'lucide-react';

export default function WPHeader({ data, wpId, subject, onUpdateData }) {
  const meta = data?.meta || {};
  const headerIndex = data?.header_indices?.[wpId] || wpId;
  const isMismatch = headerIndex !== wpId;

  const fixHeader = () => {
    onUpdateData((draft) => {
      draft.header_indices = { ...(draft.header_indices || {}), [wpId]: wpId };
    });
  };

  return (
    <>
      <div className="wp-banner">
        <div>
          <div className="wp-banner-firm">
            {meta.firm_name_en} &nbsp;|&nbsp; {meta.firm_name_zh}
          </div>
          <div className="wp-banner-sub">{meta.firm_subtitle}</div>
        </div>

        <div className={`wp-index-pill ${isMismatch ? 'mismatch' : ''}`}>
          <span>WP: {headerIndex}</span>
          {isMismatch && (
            <button
              type="button"
              className="btn btn-sm"
              style={{ background: '#ffffff', color: '#be123c', padding: '2px 7px' }}
              onClick={fixHeader}
              title={`Header index '${headerIndex}' mismatches tab '${wpId}' (QC-06)`}
            >
              <Wrench size={11} /> Fix → {wpId}
            </button>
          )}
        </div>
      </div>

      <div className="wp-meta-grid">
        <div className="wp-meta-cell">
          <div className="wp-meta-label">Client Name</div>
          <div className="wp-meta-value">{meta.client_name}</div>
        </div>
        <div className="wp-meta-cell">
          <div className="wp-meta-label">IRD File No. / Year Ended</div>
          <div className="wp-meta-value">
            {meta.ird_file_no} · {meta.year_ended}
          </div>
        </div>
        <div className="wp-meta-cell">
          <div className="wp-meta-label">Subject</div>
          <div className="wp-meta-value">{subject}</div>
        </div>
        <div className="wp-meta-cell">
          <div className="wp-meta-label">Prepared / Reviewed</div>
          <div className="wp-meta-value">
            {meta.prepared_by} ({meta.prepared_date}) · {meta.reviewed_by || 'Pending QC'}
          </div>
        </div>
      </div>

      {isMismatch && (
        <div style={{ padding: '12px 22px 0' }}>
          <div className="alert-banner danger" style={{ marginBottom: 0 }}>
            <div className="alert-banner-left">
              <AlertTriangle size={16} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>QC-06 Cross-Reference Mismatch Detected</strong>
                Worksheet header WP Index is labeled <strong>{headerIndex}</strong> instead of canonical tab{' '}
                <strong>{wpId}</strong>. Click &ldquo;Fix → {wpId}&rdquo; to bind it cleanly.
              </div>
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={fixHeader}>
              Bind Header to {wpId}
            </button>
          </div>
        </div>
      )}
    </>
  );
}
