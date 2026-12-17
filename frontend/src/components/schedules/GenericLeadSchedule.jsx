import React from 'react';
import { Plus, Trash2, FileSearch, CheckCircle2, Clock } from 'lucide-react';
import { fmtHKD } from '../../api';
import WPHeader from './WPHeader';

const CONFIGS = {
  J2: {
    key: 'j2',
    subject: 'Trade Receivables & Subsequent Settlement Test',
    colParty: 'Customer / Debtor',
    colRef: 'Invoice Ref',
    colStatus: 'Subsequent Settlement',
    vouchable: true,
  },
  J3: {
    key: 'j3',
    subject: 'Trade Deposits Paid (E-Commerce Prepayments)',
    colParty: 'Platform / Vendor',
    colRef: 'Reference',
    colStatus: 'Status',
    vouchable: false,
  },
  J4: {
    key: 'j4',
    subject: 'Other Receivables & Platform Security Deposits',
    colParty: 'Counterparty / Deposit Description',
    colRef: 'Ref / Contract',
    colStatus: 'Audit Check',
    vouchable: false,
  },
  K1: {
    key: 'k1',
    subject: 'Cash and Bank Balances (Statements & Confirmations)',
    colParty: 'Bank Institution',
    colRef: 'Account Number / Type',
    colStatus: 'Confirmation (bs / C/₵)',
    vouchable: true,
  },
  L7: {
    key: 'l7',
    subject: 'Trade Payables & Subsequent Payment Test',
    colParty: 'Supplier / Creditor',
    colRef: 'Invoice Ref',
    colStatus: 'Subsequent Payment',
    vouchable: false,
  },
  L6: {
    key: 'l6',
    subject: 'Trade Deposits Received (Contract Liabilities)',
    colParty: 'Customer / Advance Description',
    colRef: 'Reference',
    colStatus: 'Subsequent Fulfillment',
    vouchable: false,
  },
  L4: {
    key: 'l4',
    subject: 'Accrued Expenses (Linked to Q2 Professional Fees)',
    colParty: 'Payee / Expense Nature',
    colRef: 'Period',
    colStatus: 'Audit Verification',
    vouchable: false,
  },
};

export default function GenericLeadSchedule({
  wpId,
  engagement,
  onUpdateData,
  selectedVouchRowId,
  onSelectVouchRow,
}) {
  const cfg = CONFIGS[wpId];
  const { data, computed } = engagement;
  const rawSched = data[cfg.key];
  const compSched = computed[cfg.key];

  const updateRow = (idx, field, val) => {
    onUpdateData((draft) => {
      draft[cfg.key].rows[idx][field] = val;
    });
  };

  const addRow = () => {
    onUpdateData((draft) => {
      draft[cfg.key].rows.push({
        id: `${cfg.key}-${Date.now()}`,
        date: data.meta.fye_iso || '2026-03-31',
        counterparty: 'New Counterparty',
        invoice_no: 'REF-001',
        ccy: 'USD',
        fx_rate: 7.8052,
        orig_amount: 0,
        subsequent_status: 'Pending',
        fy2025_hkd: 0,
        vouched: false,
        vouch_inv: false,
        vouch_settle: false,
        vouch_gl: true,
        evidence_id: null,
      });
    });
  };

  const removeRow = (idx) => {
    onUpdateData((draft) => {
      draft[cfg.key].rows.splice(idx, 1);
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader data={data} wpId={wpId} subject={cfg.subject} onUpdateData={onUpdateData} />

      <div className="wp-content">
        {cfg.vouchable && (
          <div className="alert-banner info">
            <div className="alert-banner-left">
              <FileSearch size={17} style={{ flexShrink: 0, marginTop: 1 }} />
              <div>
                <strong>Split-Screen PDF Evidence Vouching Enabled on {wpId}</strong>
                Click any row below to inspect its source PDF {wpId === 'K1' ? 'bank statement' : 'sales invoice'} in the right-hand Split-Screen Viewer with AI-highlighted fields (Date, Counterparty, Currency, FX Rate, Amount) and one-click Yes/Yes/Yes vouching.
              </div>
            </div>
          </div>
        )}

        <div className="section-bar">
          <h2>
            {wpId} Schedule Breakdown ({compSched.rows.length} Items · Total HK${fmtHKD(compSched.total_2026)})
          </h2>
          <button type="button" className="btn btn-primary btn-sm" onClick={addRow}>
            <Plus size={13} /> Add Line
          </button>
        </div>

        <div className="ledger-table-wrap" style={{ marginBottom: 16 }}>
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>{cfg.colParty}</th>
                <th>{cfg.colRef}</th>
                <th>CCY</th>
                <th className="num">FX Rate</th>
                <th className="num">Orig. Amount</th>
                <th>{cfg.colStatus}</th>
                <th className="num">2026 (HK$)</th>
                <th className="num">2025 (HK$)</th>
                {cfg.vouchable && <th>Evidence</th>}
                <th />
              </tr>
            </thead>
            <tbody>
              {compSched.rows.map((row, idx) => {
                const isSelected = cfg.vouchable && selectedVouchRowId === row.id;
                const isVouched = Boolean(row.vouched || (row.vouch_inv && row.vouch_settle && row.vouch_gl));
                return (
                  <tr
                    key={row.id}
                    className={`${cfg.vouchable ? 'clickable-row' : ''} ${isSelected ? 'selected-row' : ''}`}
                    onClick={() => {
                      if (cfg.vouchable) onSelectVouchRow(wpId, row);
                    }}
                  >
                    <td style={{ width: 108 }}>
                      <input
                        className="cell-input"
                        style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}
                        value={row.date}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'date', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        className="cell-input"
                        style={{ fontWeight: 600 }}
                        value={row.counterparty}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'counterparty', e.target.value)}
                      />
                    </td>
                    <td style={{ width: 148 }}>
                      <input
                        className="cell-input"
                        style={{ fontFamily: 'var(--font-mono)', fontSize: 11.5 }}
                        value={row.invoice_no}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'invoice_no', e.target.value)}
                      />
                    </td>
                    <td style={{ width: 70 }}>
                      <select
                        className="cell-input"
                        value={row.ccy}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'ccy', e.target.value)}
                      >
                        <option value="USD">USD</option>
                        <option value="HKD">HKD</option>
                        <option value="CNY">CNY</option>
                        <option value="EUR">EUR</option>
                      </select>
                    </td>
                    <td className="num" style={{ width: 82 }}>
                      <input
                        type="number"
                        step="0.0001"
                        className="cell-input num"
                        value={row.fx_rate}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'fx_rate', Number(e.target.value))}
                      />
                    </td>
                    <td className="num" style={{ width: 116 }}>
                      <input
                        type="number"
                        step="0.01"
                        className="cell-input num"
                        value={row.orig_amount}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'orig_amount', Number(e.target.value))}
                      />
                    </td>
                    <td style={{ width: 148 }}>
                      <input
                        className="cell-input"
                        style={{ fontSize: 11.5 }}
                        value={row.subsequent_status}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'subsequent_status', e.target.value)}
                      />
                    </td>
                    <td className="num" style={{ fontWeight: 700 }}>
                      {fmtHKD(row.fy2026_hkd)}
                    </td>
                    <td className="num" style={{ width: 112 }}>
                      <input
                        type="number"
                        step="0.01"
                        className="cell-input num"
                        value={row.fy2025_hkd}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => updateRow(idx, 'fy2025_hkd', Number(e.target.value))}
                      />
                    </td>
                    {cfg.vouchable && (
                      <td>
                        <button
                          type="button"
                          className={`pill ${isVouched ? 'pass' : 'warn'}`}
                          style={{ cursor: 'pointer' }}
                          onClick={(e) => {
                            e.stopPropagation();
                            onSelectVouchRow(wpId, row);
                          }}
                        >
                          {isVouched ? <CheckCircle2 size={11} /> : <Clock size={11} />}
                          {isVouched ? 'Vouched' : 'Inspect PDF'}
                        </button>
                      </td>
                    )}
                    <td>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={(e) => {
                          e.stopPropagation();
                          removeRow(idx);
                        }}
                      >
                        <Trash2 size={12} color="#be123c" />
                      </button>
                    </td>
                  </tr>
                );
              })}
              <tr className="total-row">
                <td colSpan={7}>Total Balance per T/B &amp; Audited FS &lt;A4&gt;</td>
                <td className="num">{fmtHKD(compSched.total_2026)}</td>
                <td className="num">{fmtHKD(compSched.total_2025)}</td>
                {cfg.vouchable && <td />}
                <td />
              </tr>
            </tbody>
          </table>
        </div>

        <div className="form-group">
          <label>Audit Workdone &amp; Conclusion</label>
          <textarea
            className="field-textarea"
            style={{ minHeight: 56 }}
            value={rawSched.workdone}
            onChange={(e) =>
              onUpdateData((draft) => {
                draft[cfg.key].workdone = e.target.value;
              })
            }
          />
        </div>
      </div>
    </div>
  );
}
