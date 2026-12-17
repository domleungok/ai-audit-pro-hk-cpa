import React from 'react';
import { FileSearch, CheckCircle2, Clock, Plus } from 'lucide-react';
import { fmtHKD, fmtPct } from '../../api';
import WPHeader from './WPHeader';

export default function RA1Vouching({
  engagement,
  onUpdateData,
  selectedVouchRowId,
  onSelectVouchRow,
}) {
  const { data, computed } = engagement;
  const ra1 = computed.ra_1;

  const salesRows = ra1.rows.filter((r) => r.test_type === 'Sales');
  const purchRows = ra1.rows.filter((r) => r.test_type !== 'Sales');

  const toggleCheck = (rowId, field) => {
    onUpdateData((draft) => {
      const target = draft.ra_1.rows.find((r) => r.id === rowId);
      if (target) target[field] = !target[field];
    });
  };

  const addSample = (testType) => {
    onUpdateData((draft) => {
      draft.ra_1.rows.push({
        id: `v-${Date.now()}`,
        test_type: testType,
        date: data.meta.fye_iso || '2026-03-31',
        counterparty: testType === 'Sales' ? 'Customer A (HK E-Commerce Ltd) [Redacted]' : 'Supplier A (International Corp.) [Redacted]',
        invoice_no: testType === 'Sales' ? 'INV-S-099' : 'INV-P-099',
        ccy: 'USD',
        orig_amount: 100000,
        fx_rate: 7.8052,
        vouch_inv: false,
        vouch_settle: false,
        vouch_gl: true,
        evidence_id: null,
      });
    });
  };

  const renderSection = (rows, typeLabel, totalVal, covPct, allPassed) => (
    <>
      <div className="section-bar" style={{ marginTop: typeLabel === 'Purchase' ? 22 : 0 }}>
        <h2>
          {typeLabel} Substantive Vouching Sample ({rows.length} Vouchers · Coverage {fmtPct(covPct)})
        </h2>
        <button type="button" className="btn btn-outline btn-sm" onClick={() => addSample(typeLabel)}>
          <Plus size={12} /> Add {typeLabel} Sample
        </button>
      </div>

      <div className="ledger-table-wrap">
        <table className="ledger-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Counterparty</th>
              <th>Invoice No.</th>
              <th>CCY</th>
              <th className="num">Orig. Amount</th>
              <th className="num">FX Rate</th>
              <th className="num">HKD Amount</th>
              <th>3-Way Match (Inv / Settle / GL)</th>
              <th>PDF Evidence</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => {
              const isSelected = selectedVouchRowId === row.id;
              return (
                <tr
                  key={row.id}
                  id={`ra1-row-${row.invoice_no}`}
                  className={`clickable-row ${isSelected ? 'selected-row' : ''}`}
                  onClick={() => onSelectVouchRow('RA-1', row)}
                >
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{row.date}</td>
                  <td style={{ fontWeight: 600 }}>{row.counterparty}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#0f2537' }}>
                    {row.invoice_no}
                  </td>
                  <td>{row.ccy}</td>
                  <td className="num">{fmtHKD(row.orig_amount)}</td>
                  <td className="num">{Number(row.fx_rate).toFixed(4)}</td>
                  <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(row.hkd_amount)}</td>
                  <td onClick={(e) => e.stopPropagation()}>
                    <div style={{ display: 'inline-flex', gap: 4 }}>
                      {[
                        { f: 'vouch_inv', lbl: 'Inv' },
                        { f: 'vouch_settle', lbl: 'Settle' },
                        { f: 'vouch_gl', lbl: 'GL' },
                      ].map((chk) => (
                        <button
                          key={chk.f}
                          type="button"
                          className={`pill ${row[chk.f] ? 'pass' : 'warn'}`}
                          style={{ cursor: 'pointer' }}
                          onClick={() => toggleCheck(row.id, chk.f)}
                          title={`Toggle ${chk.lbl} vouching check`}
                        >
                          {row[chk.f] ? 'Yes' : 'No'}
                        </button>
                      ))}
                    </div>
                  </td>
                  <td>
                    <button
                      type="button"
                      className={`pill ${row.all_yes ? 'pass' : 'info'}`}
                      style={{ cursor: 'pointer' }}
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectVouchRow('RA-1', row);
                      }}
                    >
                      {row.all_yes ? <CheckCircle2 size={11} /> : <Clock size={11} />}
                      {row.all_yes ? 'Yes / Yes / Yes' : 'Vouch PDF'}
                    </button>
                  </td>
                </tr>
              );
            })}
            <tr className="total-row">
              <td colSpan={6}>
                {typeLabel} Sample Total ({fmtPct(covPct)} of Audited {typeLabel === 'Sales' ? 'Turnover' : 'Purchases'})
              </td>
              <td className="num">{fmtHKD(totalVal)}</td>
              <td colSpan={2}>
                <span className={`pill ${allPassed ? 'pass' : 'warn'}`}>
                  {allPassed ? 'PASSED — 100% VOUCHED' : 'PENDING VOUCHING'}
                </span>
              </td>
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
        wpId="RA-1"
        subject="Sales & Purchases Substantive 3-Way Vouching Table"
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="alert-banner info">
          <div className="alert-banner-left">
            <FileSearch size={17} style={{ flexShrink: 0, marginTop: 1 }} />
            <div>
              <strong>Split-Screen PDF Evidence Vouching Active</strong>
              Click any Sales or Purchase invoice row below to open its source PDF in the right-hand panel with highlighted{' '}
              <strong>Date, Counterparty, Currency, FX Rate, and Amount</strong> and auto-populate{' '}
              <strong>Yes / Yes / Yes</strong> 3-way vouching checks.
            </div>
          </div>
        </div>

        {renderSection(salesRows, 'Sales', ra1.sales_sample_total, ra1.sales_coverage_pct, ra1.sales_all_vouched)}
        {renderSection(purchRows, 'Purchase', ra1.purch_sample_total, ra1.purch_coverage_pct, ra1.purch_all_vouched)}
      </div>
    </div>
  );
}
