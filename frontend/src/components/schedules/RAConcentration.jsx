import React from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { fmtHKD, fmtPct } from '../../api';
import WPHeader from './WPHeader';

export default function RAConcentration({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const ra = computed.ra;

  const updateList = (listKey, idx, field, val) => {
    onUpdateData((draft) => {
      draft.ra[listKey][idx][field] = val;
      if (field === 'orig_amount' || field === 'fx_rate') {
        draft.ra[listKey][idx].hkd_override = null;
      }
    });
  };

  const addItem = (listKey) => {
    onUpdateData((draft) => {
      draft.ra[listKey].push({
        id: `${listKey}-${Date.now()}`,
        name: listKey === 'customers' ? 'New E-Commerce Customer' : 'New Nutrition Supplier',
        ccy: 'USD',
        orig_amount: 0,
        fx_rate: 7.8052,
        hkd_override: null,
        rpt_status: 'Non-Related',
      });
    });
  };

  const removeItem = (listKey, idx) => {
    onUpdateData((draft) => {
      draft.ra[listKey].splice(idx, 1);
    });
  };

  const renderTable = (listKey, items, totalVal, title, linkTarget) => (
    <>
      <div className="section-bar" style={{ marginTop: listKey === 'suppliers' ? 24 : 0 }}>
        <h2>
          {title} ({items.length} Counterparties · Total HK${fmtHKD(totalVal)})
        </h2>
        <div style={{ display: 'flex', gap: 6 }}>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => onJumpWP('RA-1')}>
            Open RA-1 Vouching
          </button>
          <button type="button" className="btn btn-primary btn-sm" onClick={() => addItem(listKey)}>
            <Plus size={12} /> Add {listKey === 'customers' ? 'Customer' : 'Supplier'}
          </button>
        </div>
      </div>

      <div className="ledger-table-wrap">
        <table className="ledger-table">
          <thead>
            <tr>
              <th>{listKey === 'customers' ? 'Customer Name' : 'Supplier Name'}</th>
              <th>CCY</th>
              <th className="num">Orig. Amount</th>
              <th className="num">FX Rate</th>
              <th className="num">HKD Equivalent</th>
              <th>% Concentration</th>
              <th>RPT Status</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {items.map((item, idx) => {
              const highConc = item.share_pct >= 25;
              return (
                <tr key={item.id}>
                  <td>
                    <input
                      className="cell-input"
                      style={{ fontWeight: highConc ? 700 : 500 }}
                      value={item.name}
                      onChange={(e) => updateList(listKey, idx, 'name', e.target.value)}
                    />
                  </td>
                  <td style={{ width: 68 }}>
                    <select
                      className="cell-input"
                      value={item.ccy}
                      onChange={(e) => updateList(listKey, idx, 'ccy', e.target.value)}
                    >
                      <option value="USD">USD</option>
                      <option value="HKD">HKD</option>
                      <option value="CNY">CNY</option>
                      <option value="EUR">EUR</option>
                    </select>
                  </td>
                  <td className="num" style={{ width: 124 }}>
                    <input
                      type="number"
                      step="0.01"
                      className="cell-input num"
                      value={item.orig_amount}
                      onChange={(e) => updateList(listKey, idx, 'orig_amount', Number(e.target.value))}
                    />
                  </td>
                  <td className="num" style={{ width: 82 }}>
                    <input
                      type="number"
                      step="0.0001"
                      className="cell-input num"
                      value={item.fx_rate}
                      onChange={(e) => updateList(listKey, idx, 'fx_rate', Number(e.target.value))}
                    />
                  </td>
                  <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(item.hkd_amount)}</td>
                  <td style={{ width: 155 }}>
                    <div className="share-bar-wrap">
                      <div className="share-bar-track">
                        <div
                          className={`share-bar-fill ${highConc ? 'high-conc' : ''}`}
                          style={{ width: `${Math.min(100, item.share_pct)}%` }}
                        />
                      </div>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: 11.5,
                          fontWeight: highConc ? 800 : 500,
                          color: highConc ? '#b45309' : '#334155',
                        }}
                      >
                        {fmtPct(item.share_pct)}
                      </span>
                    </div>
                  </td>
                  <td style={{ width: 132 }}>
                    <select
                      className="cell-input"
                      value={item.rpt_status}
                      onChange={(e) => updateList(listKey, idx, 'rpt_status', e.target.value)}
                    >
                      <option value="Non-Related">Non-Related</option>
                      <option value="Related Party">Related Party</option>
                    </select>
                  </td>
                  <td>
                    <button
                      type="button"
                      className="btn btn-ghost btn-sm"
                      onClick={() => removeItem(listKey, idx)}
                    >
                      <Trash2 size={12} color="#be123c" />
                    </button>
                  </td>
                </tr>
              );
            })}
            <tr className="total-row">
              <td colSpan={4}>Total {linkTarget} &lt;A4-1&gt;</td>
              <td className="num">{fmtHKD(totalVal)}</td>
              <td style={{ fontFamily: 'var(--font-mono)' }}>100.00%</td>
              <td colSpan={2} />
            </tr>
          </tbody>
        </table>
      </div>
    </>
  );

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="RA"
        subject="Revenue & Purchases Counterparty Concentration Analysis"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Total FY2026 Turnover</div>
            <div className="summary-tile-val">HK${fmtHKD(ra.total_turnover, { decimals: 0 })}</div>
            <div className="summary-tile-sub">{ra.customers.length} active customers</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Top Customer Share</div>
            <div className="summary-tile-val" style={{ color: '#b45309' }}>
              {fmtPct(ra.top_customer?.share_pct || 0)}
            </div>
            <div className="summary-tile-sub">{ra.top_customer?.name?.slice(0, 28) || '—'}</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Total FY2026 Purchases</div>
            <div className="summary-tile-val">HK${fmtHKD(ra.total_purchases, { decimals: 0 })}</div>
            <div className="summary-tile-sub">{ra.suppliers.length} suppliers</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">Top Supplier Share</div>
            <div className="summary-tile-val" style={{ color: '#b45309' }}>
              {fmtPct(ra.top_supplier?.share_pct || 0)}
            </div>
            <div className="summary-tile-sub">{ra.top_supplier?.name?.slice(0, 28) || '—'}</div>
          </div>
        </div>

        {renderTable('customers', ra.customers, ra.total_turnover, '1. Revenue Breakdown by Customer', 'Turnover')}
        {renderTable('suppliers', ra.suppliers, ra.total_purchases, '2. Purchases Breakdown by Supplier', 'Purchases')}
      </div>
    </div>
  );
}
