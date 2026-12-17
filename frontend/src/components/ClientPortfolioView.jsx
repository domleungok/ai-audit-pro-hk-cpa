import React, { useMemo, useState } from 'react';
import {
  Building2,
  GitBranch,
  Plus,
  ExternalLink,
  FolderOpen,
  Search,
  ShieldCheck,
} from 'lucide-react';

export default function ClientPortfolioView({
  engagements,
  activeEngId,
  onSelectEngagement,
  onOpenNewClient,
  onAddSubsidiary,
}) {
  const [query, setQuery] = useState('');
  const [taxFilter, setTaxFilter] = useState('ALL');

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (engagements || []).filter((e) => {
      if (taxFilter !== 'ALL' && (e.tax_code || 'D-Code') !== taxFilter) return false;
      if (!q) return true;
      return (
        (e.client_name || '').toLowerCase().includes(q) ||
        (e.title || '').toLowerCase().includes(q) ||
        (e.ird_file_no || '').toLowerCase().includes(q) ||
        (e.group_name || '').toLowerCase().includes(q)
      );
    });
  }, [engagements, query, taxFilter]);

  const grouped = useMemo(() => {
    const map = new Map();
    for (const e of filtered) {
      const g = e.group_name || 'Standalone Clients';
      if (!map.has(g)) map.set(g, []);
      map.get(g).push(e);
    }
    return Array.from(map.entries());
  }, [filtered]);

  const totalSubs = (engagements || []).filter((e) => e.entity_type === 'Subsidiary' || e.entity_type === 'Associate').length;
  const totalGroups = new Set((engagements || []).map((e) => e.group_name || 'Standalone Clients')).size;
  const totalS1 = (engagements || []).filter((e) => e.has_connected_s1).length;

  return (
    <div className="wp-sheet">
      <div className="wp-banner">
        <div>
          <h2>CLIENT GROUPS, ENTITIES &amp; SUBSIDIARIES PORTFOLIO</h2>
          <div className="wp-banner-sub">
            Switch clients, manage parent-subsidiary trees, open entities side-by-side in new tabs, or add a new company / subsidiary
          </div>
        </div>
        <button
          id="btn-portfolio-new-client"
          type="button"
          className="btn btn-emerald"
          onClick={onOpenNewClient}
        >
          <Plus size={14} /> New Client / Group
        </button>
      </div>

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Total Client Entities</div>
            <div className="summary-tile-val">{engagements.length}</div>
            <div className="summary-tile-sub">Active audit binders</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Client Groups</div>
            <div className="summary-tile-val">{totalGroups}</div>
            <div className="summary-tile-sub">Grouped &amp; standalone</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Subsidiaries / Assoc.</div>
            <div className="summary-tile-val">{totalSubs}</div>
            <div className="summary-tile-sub">Linked to parent entity</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">IRD Form S1 Connected</div>
            <div className="summary-tile-val">{totalS1}</div>
            <div className="summary-tile-sub">Standard 16.5% rate applied</div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 10, marginBottom: 14, alignItems: 'center', flexWrap: 'wrap' }}>
          <div style={{ position: 'relative', flex: 1, minWidth: 220 }}>
            <Search size={14} style={{ position: 'absolute', left: 10, top: 10, color: '#64748b' }} />
            <input
              className="field-input"
              style={{ paddingLeft: 32, width: '100%' }}
              placeholder="Search by client name, group, or IRD file no.…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <div style={{ display: 'flex', gap: 6 }}>
            {['ALL', 'D-Code', 'N-Code', 'M-Code'].map((code) => (
              <button
                key={code}
                type="button"
                className={`btn btn-sm ${taxFilter === code ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setTaxFilter(code)}
              >
                {code === 'ALL' ? 'All Tax Codes' : code}
              </button>
            ))}
          </div>
        </div>

        {grouped.map(([groupName, members]) => (
          <div
            key={groupName}
            style={{
              border: '1px solid #cbd5e1',
              borderRadius: 9,
              marginBottom: 14,
              overflow: 'hidden',
              background: '#fff',
            }}
          >
            <div
              style={{
                background: '#f1f5f9',
                padding: '9px 14px',
                borderBottom: '1px solid #cbd5e1',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 800, color: '#0f2537', fontSize: 13 }}>
                <Building2 size={15} />
                <span>{groupName}</span>
                <span className="status-pill info">{members.length} entit{members.length === 1 ? 'y' : 'ies'}</span>
              </div>
              <div style={{ fontSize: 11.5, color: '#475569', display: 'flex', alignItems: 'center', gap: 5 }}>
                <ShieldCheck size={13} color="#0f766e" />
                Two-Tiered 8.25% Tax Election: 1 entity per connected group (Form S1)
              </div>
            </div>

            <div className="ledger-table-wrap" style={{ border: 'none', borderRadius: 0, marginBottom: 0 }}>
              <table className="ledger-table">
                <thead>
                  <tr>
                    <th>Entity / Legal Name</th>
                    <th>Role &amp; %</th>
                    <th>Jurisdiction</th>
                    <th>IRD File No.</th>
                    <th>FYE / Code</th>
                    <th>Tax Rate</th>
                    <th style={{ textAlign: 'right' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {members.map((eng) => {
                    const isSub = eng.entity_type === 'Subsidiary' || eng.entity_type === 'Associate';
                    const isActive = eng.id === activeEngId;
                    return (
                      <tr key={eng.id} style={isActive ? { background: '#eff6ff' } : undefined}>
                        <td style={{ paddingLeft: isSub ? 28 : 10 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                            {isSub && <GitBranch size={13} color="#64748b" />}
                            <div>
                              <div style={{ fontWeight: 700, color: '#0f172a' }}>{eng.client_name}</div>
                              <div style={{ fontSize: 11, color: '#64748b' }}>{eng.status}</div>
                            </div>
                          </div>
                        </td>
                        <td>
                          <span className={`status-pill ${isSub ? 'info' : 'pass'}`}>
                            {eng.entity_type || 'Standalone'}{isSub ? ` · ${eng.ownership_pct ?? 100}%` : ''}
                          </span>
                        </td>
                        <td>{eng.jurisdiction || 'Hong Kong SAR'}</td>
                        <td className="mono" style={{ fontSize: 11.5 }}>{eng.ird_file_no}</td>
                        <td>
                          <div style={{ fontSize: 12 }}>{eng.year_ended}</div>
                          <div style={{ fontSize: 10.5, color: '#64748b' }}>{eng.tax_code || 'D-Code'}</div>
                        </td>
                        <td>
                          <span className={`status-pill ${eng.has_connected_s1 ? 'high' : 'pass'}`}>
                            {eng.has_connected_s1 ? '16.5% (S1)' : '8.25% / 16.5%'}
                          </span>
                        </td>
                        <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                          <div style={{ display: 'inline-flex', gap: 5 }}>
                            <button
                              type="button"
                              className={`btn btn-sm ${isActive ? 'btn-emerald' : 'btn-primary'}`}
                              onClick={() => onSelectEngagement(eng.id)}
                            >
                              <FolderOpen size={12} /> {isActive ? 'Active' : 'Open'}
                            </button>
                            <a
                              className="btn btn-outline btn-sm"
                              href={`/?eng=${encodeURIComponent(eng.id)}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              title="Open this entity side-by-side in a new browser tab"
                            >
                              <ExternalLink size={12} />
                            </a>
                            {!isSub && (
                              <button
                                type="button"
                                className="btn btn-outline btn-sm"
                                onClick={() => onAddSubsidiary(eng)}
                                title="Add a subsidiary or associate under this parent entity"
                              >
                                <Plus size={12} /> Sub
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
