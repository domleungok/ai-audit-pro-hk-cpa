import React from 'react';
import { Plus, Trash2, Calculator } from 'lucide-react';
import { fmtHKD, fmtInt } from '../../api';
import WPHeader from './WPHeader';

export default function A2ProfitsTax({ engagement, onUpdateData, onJumpWP }) {
  const { data, computed } = engagement;
  const a2 = data.a2;
  const ca2 = computed.a2;

  const setField = (key, val) => {
    onUpdateData((draft) => {
      draft.a2[key] = val;
    });
  };

  const addTaxItem = (listKey) => {
    onUpdateData((draft) => {
      draft.a2[listKey].push({
        id: `${listKey}-${Date.now()}`,
        description: listKey === 'add_backs' ? 'Non-deductible expense (IRO s.17)' : 'Capital / Depreciation allowance',
        amount: 0,
      });
    });
  };

  const updateTaxItem = (listKey, idx, field, val) => {
    onUpdateData((draft) => {
      draft.a2[listKey][idx][field] = val;
    });
  };

  const removeTaxItem = (listKey, idx) => {
    onUpdateData((draft) => {
      draft.a2[listKey].splice(idx, 1);
    });
  };

  return (
    <div className="wp-sheet">
      <WPHeader
        data={data}
        wpId="A2"
        subject={`Hong Kong Profits Tax Computation — Year of Assessment ${a2.year_of_assessment} (IRO Cap. 112)`}
        onUpdateData={onUpdateData}
      />

      <div className="wp-content">
        <div className="summary-strip">
          <div className="summary-tile">
            <div className="summary-tile-label">Assessable Profit</div>
            <div className="summary-tile-val">HK${fmtInt(ca2.assessable_profit)}</div>
            <div className="summary-tile-sub">Basis: {a2.basis_period}</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">YA {a2.year_of_assessment} Final Tax</div>
            <div className="summary-tile-val" style={{ color: '#0f2537' }}>
              HK${fmtInt(ca2.final_tax_ya)}
            </div>
            <div className="summary-tile-sub">
              {a2.has_connected_entities_s1 ? '16.5% Standard Rate (Form S1)' : '8.25% Two-Tiered (1st HK$2M)'}
            </div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">YA {a2.next_ya_label} Provisional</div>
            <div className="summary-tile-val">HK${fmtInt(ca2.next_provisional_tax)}</div>
            <div className="summary-tile-sub">Before budget reduction</div>
          </div>
          <div className="summary-tile">
            <div className="summary-tile-label">IRD Demand Note Total</div>
            <div className="summary-tile-val" style={{ color: '#0f766e' }}>
              HK${fmtInt(ca2.total_demand_note)}
            </div>
            <div className="summary-tile-sub">Balance Final + Provisional</div>
          </div>
        </div>

        {/* Two-Tiered Rate Controls */}
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: 16,
            padding: '12px 14px',
            background: 'var(--bg-subtle)',
            border: '1px solid var(--border-light)',
            borderRadius: 'var(--radius-md)',
            marginBottom: 16,
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ display: 'flex', gap: 18, flexWrap: 'wrap', alignItems: 'center' }}>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, fontSize: 12.5, fontWeight: 600, cursor: 'pointer' }}>
              <input
                id="a2-exempt-interest"
                type="checkbox"
                checked={Boolean(a2.exempt_bank_interest_deduct)}
                onChange={(e) => setField('exempt_bank_interest_deduct', e.target.checked)}
              />
              Deduct Exempt HK Bank Interest Income (Cap. 112AB)
            </label>

            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 7, fontSize: 12.5, fontWeight: 600, cursor: 'pointer' }}>
              <input
                id="a2-connected-entities"
                type="checkbox"
                checked={Boolean(a2.has_connected_entities_s1)}
                onChange={(e) => setField('has_connected_entities_s1', e.target.checked)}
              />
              Connected Entity Elected Two-Tiered Rate (Form S1 → Apply 16.5%)
            </label>
          </div>

          <div style={{ display: 'flex', gap: 6 }}>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => addTaxItem('add_backs')}>
              <Plus size={12} /> Add-Back
            </button>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => addTaxItem('other_deductions')}>
              <Plus size={12} /> Deduction
            </button>
          </div>
        </div>

        <div className="ledger-table-wrap">
          <table className="ledger-table">
            <thead>
              <tr>
                <th>Tax Schedule Line Item</th>
                <th>Ref</th>
                <th>Statutory Basis / Note</th>
                <th className="num">Taxable Base (HK$)</th>
                <th className="num">Rate</th>
                <th className="num">Amount (HK$)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td style={{ fontWeight: 700 }}>Profit before taxation per audited accounts</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('A4-1')}>
                    A4-1
                  </button>
                </td>
                <td>Basis Period: {a2.basis_period}</td>
                <td className="num">—</td>
                <td className="num">—</td>
                <td className="num" style={{ fontWeight: 700 }}>{fmtHKD(ca2.pbt)}</td>
              </tr>

              {a2.add_backs.map((item, idx) => (
                <tr key={item.id}>
                  <td>
                    <input
                      className="cell-input"
                      value={item.description}
                      onChange={(e) => updateTaxItem('add_backs', idx, 'description', e.target.value)}
                    />
                  </td>
                  <td>IRO s.17</td>
                  <td>Add-back non-deductible item</td>
                  <td className="num">—</td>
                  <td className="num">—</td>
                  <td className="num" style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 4 }}>
                    <input
                      type="number"
                      className="cell-input num"
                      style={{ width: 110 }}
                      value={item.amount}
                      onChange={(e) => updateTaxItem('add_backs', idx, 'amount', Number(e.target.value))}
                    />
                    <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeTaxItem('add_backs', idx)}>
                      <Trash2 size={12} color="#be123c" />
                    </button>
                  </td>
                </tr>
              ))}

              <tr>
                <td>Less: Bank interest income exempted from profits tax</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('Q1-Q5')}>
                    Q5
                  </button>
                </td>
                <td>Exemption from Profits Tax (Interest Income) Order (Cap. 112AB)</td>
                <td className="num">{fmtHKD(computed.q_expenses.bank_interest_2026)}</td>
                <td className="num">Exempt</td>
                <td className="num num-neg">{fmtInt(-ca2.exempt_interest_ded)}</td>
              </tr>

              {a2.other_deductions.map((item, idx) => (
                <tr key={item.id}>
                  <td>
                    <input
                      className="cell-input"
                      value={item.description}
                      onChange={(e) => updateTaxItem('other_deductions', idx, 'description', e.target.value)}
                    />
                  </td>
                  <td>IRO s.16</td>
                  <td>Allowable tax deduction</td>
                  <td className="num">—</td>
                  <td className="num">—</td>
                  <td className="num" style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 4 }}>
                    <input
                      type="number"
                      className="cell-input num"
                      style={{ width: 110 }}
                      value={item.amount}
                      onChange={(e) => updateTaxItem('other_deductions', idx, 'amount', Number(e.target.value))}
                    />
                    <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeTaxItem('other_deductions', idx)}>
                      <Trash2 size={12} color="#be123c" />
                    </button>
                  </td>
                </tr>
              ))}

              <tr className="subtotal-row">
                <td colSpan={5}>ASSESSABLE PROFIT FOR YEAR OF ASSESSMENT {a2.year_of_assessment}</td>
                <td className="num">{fmtInt(ca2.assessable_profit)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={6}>
                  <Calculator size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                  Two-Tiered Profits Tax Calculation (YA {a2.year_of_assessment} Final Tax)
                </td>
              </tr>

              <tr>
                <td>Tier 1: First HK$2,000,000 of assessable profits</td>
                <td>IRO s.14</td>
                <td>{a2.has_connected_entities_s1 ? 'N/A — Connected entity elected Form S1' : 'No connected entities in HK (Form S1 N/A)'}</td>
                <td className="num">{fmtInt(ca2.tier1_base)}</td>
                <td className="num">8.25%</td>
                <td className="num">{fmtInt(ca2.tier1_tax)}</td>
              </tr>

              <tr>
                <td>Tier 2: Assessable profits exceeding HK$2,000,000</td>
                <td>IRO s.14</td>
                <td>Standard corporate profits tax rate</td>
                <td className="num">{fmtInt(ca2.tier2_base)}</td>
                <td className="num">16.50%</td>
                <td className="num">{fmtInt(ca2.tier2_tax)}</td>
              </tr>

              <tr>
                <td>Less: {a2.year_of_assessment} One-off Profits Tax Reduction (Budget Concession)</td>
                <td>Budget</td>
                <td>100% reduction capped at HK$</td>
                <td className="num">
                  <input
                    type="number"
                    className="cell-input num"
                    style={{ width: 95 }}
                    value={a2.one_off_reduction_cap}
                    onChange={(e) => setField('one_off_reduction_cap', Number(e.target.value))}
                  />
                </td>
                <td className="num">100%</td>
                <td className="num num-neg">{fmtInt(-ca2.one_off_reduction)}</td>
              </tr>

              <tr className="subtotal-row">
                <td>PROFITS TAX PAYABLE FOR YA {a2.year_of_assessment} (POSTED TO A3 &amp; P1)</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('A3')}>
                    PAJ-01
                  </button>
                </td>
                <td colSpan={3}>Auto-synced with A3 Audit Adjustments &amp; P1 Tax Payable</td>
                <td className="num">{fmtInt(ca2.final_tax_ya)}</td>
              </tr>

              <tr>
                <td>Less: {a2.year_of_assessment} Provisional Profits Tax already paid</td>
                <td>
                  <button type="button" className="wp-link" onClick={() => onJumpWP('P1')}>
                    P1
                  </button>
                </td>
                <td>Paid on {a2.provisional_paid_date}</td>
                <td className="num">—</td>
                <td className="num">—</td>
                <td className="num">
                  <input
                    type="number"
                    className="cell-input num"
                    style={{ width: 110 }}
                    value={a2.provisional_tax_paid}
                    onChange={(e) => setField('provisional_tax_paid', Number(e.target.value))}
                  />
                </td>
              </tr>

              <tr className="subtotal-row">
                <td colSpan={5}>Balance of {a2.year_of_assessment} Final Profits Tax Payable</td>
                <td className="num">{fmtInt(ca2.balance_final_tax)}</td>
              </tr>

              <tr className="group-header">
                <td colSpan={6}>Year of Assessment {a2.next_ya_label} (Provisional Profits Tax)</td>
              </tr>
              <tr>
                <td>Provisional Profits Tax on HK${fmtInt(ca2.assessable_profit)}</td>
                <td>IRO s.63C</td>
                <td>Two-tiered rate (8.25% / 16.5%)</td>
                <td className="num">{fmtInt(ca2.assessable_profit)}</td>
                <td className="num">{a2.has_connected_entities_s1 ? '16.50%' : '8.25%'}</td>
                <td className="num">{fmtInt(ca2.next_provisional_tax)}</td>
              </tr>

              <tr className="total-row">
                <td colSpan={5}>TOTAL PROFITS TAX PAYABLE (FINAL + PROVISIONAL IRD DEMAND NOTE)</td>
                <td className="num">{fmtInt(ca2.total_demand_note)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
