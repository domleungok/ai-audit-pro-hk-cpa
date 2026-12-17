import React, { useMemo } from 'react';
import { UploadCloud, ShieldCheck, Plus, Building2, Download } from 'lucide-react';

const NAV_GROUPS = [
  {
    label: 'Acceptance, AML & Planning',
    items: [
      { id: 'B1-B4', title: 'KYC / AML / SCR & Accept.' },
      { id: 'C3', title: 'Planning Memorandum' },
      { id: 'C8', title: 'Materiality Calculator' },
    ],
  },
  {
    label: 'Lead Schedules & HK Tax',
    items: [
      { id: 'A4', title: 'Adjusted Balance Sheet' },
      { id: 'A4-1', title: 'Adjusted Profit & Loss' },
      { id: 'A3', title: 'Audit Adjustments (PAJ)' },
      { id: 'A3-1', title: 'Unadjusted SUM (HKSA 450)' },
      { id: 'A2', title: 'HK Profits Tax (8.25%)' },
      { id: 'A2-1', title: 's.359 / DIPN 21 / FSIE' },
    ],
  },
  {
    label: 'Assets & Bank',
    items: [
      { id: 'J2', title: 'Trade Receivables' },
      { id: 'J3', title: 'Trade Deposits Paid' },
      { id: 'J4', title: 'Other Receivables' },
      { id: 'K1', title: 'Cash & Bank Balances' },
    ],
  },
  {
    label: 'Liabilities & Statutory',
    items: [
      { id: 'L7', title: 'Trade Payables' },
      { id: 'L7-1', title: 'Unrecorded Liab. (SURL)' },
      { id: 'L6', title: 'Trade Deposits Rec.' },
      { id: 'L8', title: 'Director Account & GC' },
      { id: 'L4', title: 'Accrued Expenses' },
      { id: 'P1', title: 'Profits Tax Payable' },
      { id: 'O1', title: 'Capital & Statutory' },
    ],
  },
  {
    label: 'Revenue, Cut-Off & RPT',
    items: [
      { id: 'RA', title: 'Revenue & Purchases' },
      { id: 'RA-1', title: '3-Way Vouching Table' },
      { id: 'RA-2', title: 'Year-End Cut-Off (±15d)' },
      { id: 'Q1-Q5', title: 'Expenses, FX & Interest' },
      { id: 'RPT', title: 'Related Parties (RPT)' },
    ],
  },
];

export default function Sidebar({
  engagements,
  activeEngId,
  onSelectEngagement,
  onOpenNewModal,
  onOpenOutputs,
  activeView,
  onSelectView,
  qc,
}) {
  const schedStatus = qc?.schedule_status || {};

  const groupedEngagements = useMemo(() => {
    const map = new Map();
    for (const eng of engagements || []) {
      const g = eng.group_name || 'Standalone Clients';
      if (!map.has(g)) map.set(g, []);
      map.get(g).push(eng);
    }
    return Array.from(map.entries());
  }, [engagements]);

  const dotClass = (wpId) => {
    const sev = schedStatus[wpId];
    if (sev === 'CRITICAL') return 'critical';
    if (sev === 'HIGH') return 'high';
    if (sev === 'MEDIUM') return 'medium';
    return 'pass';
  };

  return (
    <aside className="sidebar" aria-label="Working Paper Binder Navigation">
      <div className="sidebar-brand">
        <div className="brand-top">
          <div className="brand-monogram">APM</div>
          <div>
            <div className="brand-title">AI-Audit Pro</div>
            <div className="brand-sub">HK CPA · SME-FRS / HKFRS</div>
          </div>
        </div>
      </div>

      <div className="engagement-picker">
        <div className="picker-label">
          <span>Client / Subsidiary</span>
          <button
            id="btn-new-engagement"
            type="button"
            className="btn-new-eng"
            onClick={onOpenNewModal}
          >
            <Plus size={12} /> New
          </button>
        </div>
        <select
          id="engagement-selector"
          className="picker-select"
          value={activeEngId}
          onChange={(e) => onSelectEngagement(e.target.value)}
        >
          {groupedEngagements.map(([gName, items]) => (
            <optgroup key={gName} label={gName}>
              {items.map((eng) => (
                <option key={eng.id} value={eng.id}>
                  {eng.title}
                </option>
              ))}
            </optgroup>
          ))}
        </select>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-primary-actions">
          <button
            id="nav-clients"
            type="button"
            className={`nav-item ${activeView === 'CLIENTS' ? 'active' : ''}`}
            onClick={() => onSelectView('CLIENTS')}
          >
            <Building2 size={15} />
            <span className="nav-title">Clients &amp; Subsidiaries</span>
            <span className="nav-code" style={{ marginLeft: 'auto', minWidth: 22 }}>{(engagements || []).length}</span>
          </button>
          <button
            id="nav-dropzone"
            type="button"
            className={`nav-item ${activeView === 'DROPZONE' ? 'active' : ''}`}
            onClick={() => onSelectView('DROPZONE')}
          >
            <UploadCloud size={15} />
            <span className="nav-title">Bulk Dropzone Ingestion</span>
          </button>
          <button
            id="nav-index"
            type="button"
            className={`nav-item ${activeView === 'INDEX' ? 'active' : ''}`}
            onClick={() => onSelectView('INDEX')}
          >
            <ShieldCheck size={15} />
            <span className="nav-title">Binder Index &amp; Partner QC</span>
            <span
              className={`status-dot ${
                qc?.critical_count > 0 ? 'critical' : qc?.failed_count > 0 ? 'high' : 'pass'
              }`}
            />
          </button>
          <button
            id="nav-outputs"
            type="button"
            className="nav-item"
            onClick={onOpenOutputs}
          >
            <Download size={15} />
            <span className="nav-title">Audit Report &amp; Tax Forms</span>
          </button>
        </div>

        {NAV_GROUPS.map((group) => (
          <div key={group.label}>
            <div className="nav-section-label">{group.label}</div>
            {group.items.map((item) => (
              <button
                key={item.id}
                id={`nav-wp-${item.id}`}
                type="button"
                className={`nav-item ${activeView === item.id ? 'active' : ''}`}
                onClick={() => onSelectView(item.id)}
              >
                <span className="nav-code">{item.id}</span>
                <span className="nav-title">{item.title}</span>
                <span className={`status-dot ${dotClass(item.id)}`} title={schedStatus[item.id] || 'PASSED'} />
              </button>
            ))}
          </div>
        ))}
      </nav>
    </aside>
  );
}
