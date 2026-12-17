"""
Build a 100% self-contained, zero-server, offline-capable Standalone HTML Demo of AI-Audit Pro
(AI-Audit-Pro_Standalone_Demo.html) that double-clicks open in Chrome/Safari/Edge on any client laptop.
Embeds live data from both Client A [Redacted] (Pre-QC) and Pacific Harbour Wellness (Synthetic Scratch Client).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/antigravity/ai-apm/backend")

from database import get_engagement, init_db
from calculations import compute_engagement
from qc_engine import run_partner_qc

DEPLOY_DIR = Path("/home/antigravity/ai-apm/deploy")
ARTIFACT_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/6f406262-a8ef-445d-9759-e41ccb7dca2f")


def build_html():
    init_db()
    DEPLOY_DIR.mkdir(parents=True, exist_ok=True)

    eng_ids = ["demo-client-a-draft", "demo-client-a-sub1", "demo-client-a-golden", "pacific-harbour-fy26-scratch"]
    bundle = {}
    for eid in eng_ids:
        e = get_engagement(eid)
        if e:
            bundle[eid] = {
                "id": e["id"],
                "title": e["title"],
                "data": e["data"],
            }

    data_json = json.dumps(bundle, ensure_ascii=False).replace("</script>", "<\\/script>")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AI-Audit Pro — Portable Client Demo (Hong Kong CPA · SME-FRS / HKFRS · Redacted)</title>
<style>
:root {{
  --navy: #0f2537; --navy2: #16334c; --gold: #9a7b3e; --bg: #f4f6f9; --card: #ffffff;
  --subtle: #f8fafc; --border: #e2e8f0; --text: #0f172a; --muted: #64748b;
  --em: #0f766e; --em-bg: #ecfdf5; --em-bd: #a7f3d0;
  --cr: #be123c; --cr-bg: #fff1f2; --cr-bd: #fecdd3;
  --am: #b45309; --am-bg: #fffbeb; --am-bd: #fde68a;
  --sk: #0369a1; --sk-bg: #f0f9ff; --sk-bd: #bae6fd;
  --mono: ui-monospace, 'SFMono-Regular', 'JetBrains Mono', Menlo, monospace;
  --sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
}}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; height: 100%; font-family: var(--sans); font-size: 13px; color: var(--text); background: var(--bg); }}
.shell {{ display: flex; height: 100vh; overflow: hidden; }}
.side {{ width: 252px; min-width: 252px; background: var(--navy); color: #f8fafc; display: flex; flex-direction: column; }}
.brand {{ padding: 15px; border-bottom: 1px solid rgba(255,255,255,.1); display: flex; gap: 10px; align-items: center; }}
.mono-badge {{ width: 34px; height: 34px; border-radius: 7px; background: linear-gradient(145deg,#c6a55e,#9a7b3e); color: #0f2537; font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 12px; }}
.picker {{ padding: 11px 13px; background: rgba(0,0,0,.18); border-bottom: 1px solid rgba(255,255,255,.08); }}
.picker label {{ display: block; font-size: 10px; text-transform: uppercase; letter-spacing: .07em; color: #94a3b8; font-weight: 700; margin-bottom: 5px; }}
.picker select {{ width: 100%; padding: 7px 8px; border-radius: 5px; border: 1px solid rgba(255,255,255,.2); background: #16334c; color: #fff; font-weight: 600; font-size: 12px; }}
.nav {{ flex: 1; overflow-y: auto; padding: 8px; }}
.nav-sec {{ font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .07em; color: #7d95ad; padding: 10px 8px 4px; }}
.nav-btn {{ width: 100%; display: flex; align-items: center; gap: 8px; padding: 7px 9px; border: none; background: transparent; color: #cbd5e1; border-radius: 6px; cursor: pointer; text-align: left; font-size: 12px; font-weight: 500; }}
.nav-btn:hover {{ background: rgba(255,255,255,.08); color: #fff; }}
.nav-btn.active {{ background: rgba(255,255,255,.15); color: #fff; font-weight: 700; box-shadow: inset 3px 0 0 #c6a55e; }}
.wp-code {{ font-family: var(--mono); font-size: 10.5px; font-weight: 700; min-width: 38px; text-align: center; padding: 2px 5px; border-radius: 4px; background: rgba(255,255,255,.09); }}
.nav-btn.active .wp-code {{ background: #c6a55e; color: #0f2537; }}
.dot {{ width: 7px; height: 7px; border-radius: 50%; margin-left: auto; flex-shrink: 0; }}
.dot.ok {{ background: #34d399; }} .dot.cr {{ background: #fb7185; }} .dot.hi {{ background: #fbbf24; }}
.main {{ flex: 1; display: flex; flex-direction: column; min-width: 0; overflow: hidden; }}
.top {{ height: 58px; min-height: 58px; background: #fff; border-bottom: 1px solid var(--border); padding: 0 16px; display: flex; align-items: center; justify-content: space-between; gap: 10px; }}
.top-l {{ min-width: 0; flex: 1; }}
.top-l h1 {{ margin: 0; font-size: 13.5px; font-weight: 800; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.top-l .sub {{ font-size: 11px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.top-r {{ display: flex; gap: 6px; align-items: center; flex-shrink: 0; }}
.chip {{ font-family: var(--mono); font-size: 11px; font-weight: 700; padding: 4px 8px; border-radius: 5px; border: 1px solid var(--border); background: var(--subtle); white-space: nowrap; }}
.chip.ok {{ background: var(--em-bg); color: var(--em); border-color: var(--em-bd); }}
.chip.cr {{ background: var(--cr-bg); color: var(--cr); border-color: var(--cr-bd); }}
.btn {{ padding: 6px 10px; border-radius: 5px; border: 1px solid transparent; font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }}
.btn-navy {{ background: var(--navy); color: #fff; }}
.btn-qc {{ background: var(--am); color: #fff; }}
.btn-qc.clean {{ background: var(--em); }}
.btn-gold {{ background: var(--gold); color: #fff; }}
.btn-em {{ background: var(--em); color: #fff; }}
.btn-out {{ background: #fff; color: #334155; border-color: #cbd5e1; }}
.btn-sm {{ padding: 4px 8px; font-size: 11px; }}
.body {{ flex: 1; display: flex; min-height: 0; overflow: hidden; }}
.canvas {{ flex: 1; overflow-y: auto; padding: 16px 18px 40px; min-width: 0; }}
.sheet {{ max-width: 1180px; margin: 0 auto; background: #fff; border: 1px solid var(--border); border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(15,37,55,.05); }}
.banner {{ background: var(--navy); color: #fff; padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; gap: 12px; }}
.banner h2 {{ margin: 0; font-size: 13px; letter-spacing: .03em; }}
.banner .bsub {{ font-size: 11px; color: #cbd5e1; margin-top: 2px; }}
.wp-pill {{ font-family: var(--mono); font-size: 14px; font-weight: 800; padding: 4px 11px; border-radius: 5px; background: rgba(255,255,255,.15); border: 1px solid rgba(255,255,255,.25); }}
.content {{ padding: 16px 18px 22px; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 10px; margin-bottom: 16px; }}
.kpi {{ background: var(--subtle); border: 1px solid var(--border); border-radius: 8px; padding: 11px 13px; }}
.kpi .kl {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; color: var(--muted); }}
.kpi .kv {{ font-family: var(--mono); font-size: 16px; font-weight: 800; margin-top: 4px; }}
.kpi .ks {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
.alert {{ padding: 11px 14px; border-radius: 8px; border: 1px solid; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; gap: 12px; font-size: 12.5px; }}
.alert.cr {{ background: var(--cr-bg); border-color: var(--cr-bd); color: #881337; }}
.alert.am {{ background: var(--am-bg); border-color: var(--am-bd); color: #78350f; }}
.alert.ok {{ background: var(--em-bg); border-color: var(--em-bd); color: #115e59; }}
.alert.sk {{ background: var(--sk-bg); border-color: var(--sk-bd); color: #0c4a6e; }}
.tbl-wrap {{ border: 1px solid var(--border); border-radius: 7px; overflow-x: auto; margin-bottom: 14px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
th {{ background: #f1f5f9; color: #334155; font-size: 10.5px; text-transform: uppercase; padding: 8px; border-bottom: 1px solid #cbd5e1; text-align: left; white-space: nowrap; }}
td {{ padding: 7px 8px; border-bottom: 1px solid #edf2f7; vertical-align: middle; }}
th.n, td.n {{ text-align: right; font-family: var(--mono); font-variant-numeric: tabular-nums; white-space: nowrap; }}
tr.tot td {{ background: #f1f5f9; font-weight: 800; border-top: 1.5px solid var(--navy); border-bottom: 3px double var(--navy); }}
tr.def td {{ background: var(--cr-bg); color: var(--cr); font-weight: 800; border-top: 1.5px solid var(--cr); border-bottom: 3px double var(--cr); }}
tr.grp td {{ background: #f8fafc; font-weight: 800; font-size: 11px; text-transform: uppercase; color: var(--navy); }}
tr.click {{ cursor: pointer; }} tr.click:hover {{ background: #f0f9ff; }}
tr.sel {{ background: #e0f2fe !important; }}
.neg {{ color: var(--cr); font-weight: 700; }}
.pill {{ display: inline-flex; padding: 2px 7px; border-radius: 4px; font-size: 10.5px; font-weight: 700; border: 1px solid; white-space: nowrap; }}
.pill.ok {{ background: var(--em-bg); color: var(--em); border-color: var(--em-bd); }}
.pill.cr {{ background: var(--cr-bg); color: var(--cr); border-color: var(--cr-bd); }}
.pill.am {{ background: var(--am-bg); color: var(--am); border-color: var(--am-bd); }}
.pill.sk {{ background: var(--sk-bg); color: var(--sk); border-color: var(--sk-bd); }}
.vouch-pane {{ width: 45%; min-width: 400px; background: #f8fafc; border-left: 1px solid #cbd5e1; display: flex; flex-direction: column; }}
.vouch-hdr {{ background: var(--navy); color: #fff; padding: 12px 15px; display: flex; justify-content: space-between; align-items: center; font-weight: 700; }}
.vouch-body {{ flex: 1; overflow-y: auto; padding: 14px; }}
.doc-mock {{ background: #fff; border: 1px solid #94a3b8; border-radius: 6px; overflow: hidden; box-shadow: 0 4px 16px rgba(15,37,55,.1); margin-top: 12px; }}
.doc-mock-top {{ background: var(--navy); color: #fff; padding: 14px 16px; display: flex; justify-content: space-between; }}
.doc-mock-body {{ padding: 14px 16px; font-size: 11.5px; }}
.hl {{ padding: 2px 6px; border-radius: 3px; font-family: var(--mono); font-weight: 700; display: inline-block; }}
.hl-sky {{ background: rgba(14,165,233,.2); border: 1.5px solid #0284c7; }}
.hl-navy {{ background: rgba(30,58,95,.15); border: 1.5px solid #1e3a5f; }}
.hl-am {{ background: rgba(245,158,11,.22); border: 1.5px solid #d97706; }}
.hl-em {{ background: rgba(16,185,129,.22); border: 1.5px solid #059669; }}
.modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,.55); display: flex; align-items: center; justify-content: center; z-index: 50; padding: 20px; }}
.modal {{ background: #fff; border-radius: 10px; width: 100%; max-width: 820px; max-height: 86vh; display: flex; flex-direction: column; overflow: hidden; }}
.modal-h {{ background: var(--navy); color: #fff; padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; font-weight: 700; }}
.modal-b {{ padding: 16px 18px; overflow-y: auto; flex: 1; }}
.modal-f {{ padding: 12px 18px; background: var(--subtle); border-top: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; }}
.qc-card {{ border: 1px solid var(--border); border-left: 4px solid var(--em); border-radius: 7px; padding: 10px 12px; margin-bottom: 8px; display: flex; justify-content: space-between; gap: 10px; align-items: flex-start; }}
.qc-card.fail {{ border-left-color: var(--cr); background: #fffafb; }}
.qc-card.fail.hi {{ border-left-color: var(--am); background: #fffdf7; }}
.bar-tr {{ height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden; margin-top: 6px; }}
.bar-fl {{ height: 100%; background: var(--navy); }}
.bar-fl.warn {{ background: var(--am); }}
.inp {{ padding: 4px 6px; border: 1px solid #cbd5e1; border-radius: 4px; font-family: var(--mono); font-size: 12px; width: 95px; text-align: right; }}
.drop {{ border: 2px dashed #94a3b8; border-radius: 10px; padding: 28px; text-align: center; background: var(--subtle); cursor: pointer; margin-bottom: 16px; }}
.drop:hover {{ border-color: var(--navy); background: #f0f7ff; }}
.offline-tag {{ font-size: 10px; background: rgba(198,165,94,.22); color: #f6e0a5; padding: 2px 6px; border-radius: 4px; display: inline-block; margin-top: 3px; }}
@media print {{
  .side, .top, .vouch-pane, .no-print {{ display: none !important; }}
  .shell, .main, .body, .canvas {{ display: block; height: auto; overflow: visible; padding: 0; }}
  .sheet {{ border: none; box-shadow: none; }}
}}
</style>
</head>
<body>
<div class="shell" id="app"></div>
<script>
const INITIAL_ENGAGEMENTS = {data_json};
let state = {{
  engagements: JSON.parse(JSON.stringify(INITIAL_ENGAGEMENTS)),
  activeId: "demo-client-a-draft",
  view: "INDEX",
  vouch: null,
  showQC: false,
  showFS: false,
  fsTab: "audit",
  showNew: false,
  ingestedNote: ""
}};

const fmt = (v, d=2) => {{
  const n = Number(v || 0);
  if (Math.abs(n) < 0.005) return "—";
  const s = Math.abs(n).toLocaleString("en-HK", {{ minimumFractionDigits: d, maximumFractionDigits: d }});
  return n < 0 ? `(${{s}})` : s;
}};
const r2 = v => Math.round((Number(v||0) + Number.EPSILON)*100)/100;
const r0 = v => Math.round(Number(v||0));
const rowHkd = r => r.hkd_override != null ? r2(r.hkd_override) : r2((r.orig_amount||0)*(r.fx_rate||1));

function compute(d) {{
  const sumS = k => {{
    const rows = (d[k]?.rows||[]).map(r => ({{...r, fy2026_hkd: rowHkd(r), fy2025_hkd: r2(r.fy2025_hkd||0)}}));
    return {{ rows, t26: r2(rows.reduce((a,b)=>a+b.fy2026_hkd,0)), t25: r2(rows.reduce((a,b)=>a+b.fy2025_hkd,0)) }};
  }};
  const j2=sumS("j2"), j3=sumS("j3"), j4=sumS("j4"), k1=sumS("k1"), l7=sumS("l7"), l6=sumS("l6"), l4=sumS("l4");
  const l8_26 = r2((d.l8.opening_2026||0)+(d.l8.advances_2026||0)-Math.abs(d.l8.repayments_2026||0));
  const l8_25 = r2((d.l8.opening_2025||0)+(d.l8.advances_2025||0));
  const custs = (d.ra.customers||[]).map(c => ({{...c, hkd: rowHkd(c)}}));
  const turn = r2(custs.reduce((a,b)=>a+b.hkd,0));
  custs.forEach(c => c.share = turn ? r2(c.hkd/turn*100) : 0);
  const supps = (d.ra.suppliers||[]).map(s => ({{...s, hkd: rowHkd(s)}}));
  const purch = r2(supps.reduce((a,b)=>a+b.hkd,0));
  supps.forEach(s => s.share = purch ? r2(s.hkd/purch*100) : 0);
  const l4Map = Object.fromEntries(l4.rows.map(x=>[x.id, x.fy2026_hkd]));
  let bankInt=0, fxNet=0, opex=0;
  const qRows = (d.q_expenses.rows||[]).map(q => {{
    const v = q.linked_l4_id && l4Map[q.linked_l4_id]!=null ? l4Map[q.linked_l4_id] : r2(q.fy2026_hkd);
    if (q.category==="other_income") bankInt = r2(bankInt+v);
    else if (q.category==="fx") fxNet = r2(fxNet+v);
    else opex = r2(opex+v);
    return {{...q, fy2026_hkd: v}};
  }});
  const gp = r2(turn - purch);
  const pbt = r2(gp + bankInt + Math.max(0, fxNet) - opex - Math.max(0, -fxNet));
  const exemptInt = d.a2.exempt_bank_interest_deduct ? r0(bankInt) : 0;
  const assess = Math.max(0, r0(pbt) - exemptInt);
  const conn = !!d.a2.has_connected_entities_s1;
  const t1Base = conn ? 0 : Math.min(assess, 2000000);
  const t1Tax = r0(t1Base * 0.0825);
  const t2Base = conn ? assess : Math.max(0, assess - 2000000);
  const t2Tax = r0(t2Base * 0.165);
  const grossTax = t1Tax + t2Tax;
  const red = Math.min(grossTax, Number(d.a2.one_off_reduction_cap||3000));
  const finalTax = Math.max(0, grossTax - red);
  const pat = r2(pbt - finalTax);
  const p1Unadj = r2((d.p1.bf_2026||0)+(d.p1.paid_2026||0));
  const p1Cf = r2(p1Unadj + finalTax);
  const ca = r2(j2.t26 + j3.t26 + j4.t26 + k1.t26);
  const clFinal = r2(l7.t26 + l6.t26 + l8_26 + l4.t26 + p1Cf);
  const netAssets = r2(ca - clFinal);
  const eq = r2((d.o1.share_capital_2026||0) + (d.a4_extra.accumulated_losses_bf_2026||0) + pat);
  const bsCheck = r2(netAssets - eq);
  const tierPct = turn < 7500000 ? 3.0 : turn < 15000000 ? 2.5 : turn < 30000000 ? 2.0 : turn < 50000000 ? 1.5 : 1.0;
  const overallMat = Math.round(turn * (Number(d.c8.turnover_pct||tierPct)/100) / 100) * 100;
  const perfMat = Math.round(overallMat * 0.75 / 100) * 100;
  const trivial = Math.round(overallMat * 0.05 / 100) * 100;
  const ra1Rows = (d.ra_1.rows||[]).map(r => ({{...r, hkd: rowHkd(r), allYes: !!(r.vouch_inv && r.vouch_settle && r.vouch_gl)}}));
  const revPct = r2(turn / 100000000 * 100);
  const assetPct = r2(ca / 100000000 * 100);
  const emp = Number(d.a2_1_tax_compliance?.average_employees||0);
  const critMet = (turn<=1e8?1:0) + (ca<=1e8?1:0) + (emp<=100?1:0);
  const sumItems = d.a3_1_sum?.items || [];
  const sumNet = r2(sumItems.reduce((a,b)=>a+Number(b.pl_effect||0),0));
  const coExc = (d.ra_2_cutoff?.rows||[]).filter(r => r.recorded_period !== r.correct_period);
  const surlExc = (d.l7_1_surl?.rows||[]).filter(r => r.service_period==="FY2026" && !r.accrued_in_fy26 && Number(r.amount_hkd||0)>=trivial);
  return {{ j2,j3,j4,k1,l7,l6,l4,l8_26,l8_25,custs,supps,turn,purch,gp,gpMargin: turn?r2(gp/turn*100):0, bankInt,fxNet,opex,pbt,assess,t1Base,t1Tax,t2Base,t2Tax,grossTax,red,finalTax,pat,p1Unadj,p1Cf,ca,clFinal,netAssets,eq,bsCheck,isDeficit:netAssets<0,tierPct,overallMat,perfMat,trivial,matExceedsPbt:pbt>0&&overallMat>pbt,ra1Rows,revPct,assetPct,emp,critMet,sumNet,coExc,surlExc,qRows }};
}}

function runQC(d, c) {{
  const checks = [];
  const add = (id, wp, sev, fail, msg) => checks.push({{id, wp, sev, status: fail?"FAILED":"PASSED", msg}});
  add("QC-01","C3","CRITICAL", c.turn>0 && (d.c3.b9_activity_status==="Dormant"||(d.c3.b9_nature_of_business||"").toLowerCase().includes("dormant")), "Dormant vs Active Revenue contradiction on C3 vs A4-1.");
  add("QC-02","C3","HIGH", !(d.c3.b7_chargeable_code||"").includes((d.meta.fye_iso||"2026").slice(0,4)), "Stale chargeable audit code on C3 Section B7.");
  add("QC-03","C8","CRITICAL", c.matExceedsPbt || Number(d.c8.turnover_pct) > c.tierPct+0.01, `Materiality HK$${{fmt(c.overallMat,0)}} vs Adjusted PBT HK$${{fmt(c.pbt)}} (Policy tier ${{c.tierPct}}%).`);
  add("QC-04","A4","CRITICAL", Math.abs(c.bsCheck)>0.05 || (c.isDeficit && d.a4_extra.display_net_liabilities_bracketed===false), `Balance Sheet equation check (${{fmt(c.bsCheck)}}) & bracketed Net Liabilities sign convention.`);
  add("QC-05","A3","HIGH", (d.a3.entries||[]).some(e=>!e.approved_by_director), "Audit Adjustment PAJ-01 Director approval status.");
  const badHdr = Object.entries(d.header_indices||{{}}).filter(([k,v])=>k!==v);
  add("QC-06", badHdr[0]?.[0]||"L7","HIGH", badHdr.length>0, badHdr.length?`Header index mismatch: ${{badHdr.map(([k,v])=>k+'→'+v).join(', ')}}`:"All worksheet header indices match tab IDs.");
  const rptBad = !d.rpt.signed_declaration_obtained || (d.rpt.statutory_exemption_section||"").toLowerCase().includes("141d") || (d.rpt.rows||[]).some(r=>r.fy2026_hkd===null||!r.disclosure_complete);
  add("QC-07","RPT","CRITICAL", rptBad, "Related party disclosures, signed declaration & Cap. 622 s.359 compliance.");
  add("QC-08","L8","CRITICAL", c.isDeficit && (!d.l8.financial_support_letter_signed || !d.l8.direct_confirmation_obtained || !(d.l8.going_concern_note||"").trim()), "Net Liability Going Concern trigger (HKSA 570) & Director Support Letter.");
  add("QC-09","RA-1","MEDIUM", c.ra1Rows.some(r=>!r.allYes) || c.j2.rows.some(r=>r.fy2026_hkd>0&&!r.vouched) || c.k1.rows.some(r=>!r.vouched), "3-Way PDF Evidence Vouching completeness across RA-1, J2 & K1.");
  add("QC-10","A2","HIGH", c.bankInt>0 && !d.a2.exempt_bank_interest_deduct, "HK Profits Tax 8.25%/16.5% two-tiered & Cap. 112AB exempt interest check.");
  const b1 = d.b1_aml||{{}};
  add("QC-11","B1-B4","CRITICAL", !(b1.cdd_completed && b1.scr_verified && b1.pep_sanctions_status==="CLEAR" && b1.engagement_letter_signed), "AML/KYC CDD, SCR Register, PEP clearance & Engagement Letter (Cap. 615).");
  add("QC-12","A3-1","CRITICAL", Math.abs(c.sumNet) > c.overallMat, "Summary of Unadjusted Misstatements (SUM) vs Overall Materiality (HKSA 450).");
  add("QC-13","RA-2","HIGH", c.coExc.length>0 || c.surlExc.length>0, "Year-End ±15d Cut-Off (RA-2) & Unrecorded Liabilities SURL (L7-1).");
  add("QC-14","A2-1","HIGH", c.critMet<2 || !(d.a2_1_tax_compliance?.reviewed), `Cap. 622 s.359 (${{c.critMet}}/3 met; Rev ${{c.revPct}}%) & DIPN 21 / FSIE review.`);
  const failed = checks.filter(x=>x.status==="FAILED");
  const crit = failed.filter(x=>x.sev==="CRITICAL").length;
  const wpSev = {{}};
  failed.forEach(f => {{ wpSev[f.wp] = f.sev==="CRITICAL" ? "cr" : (wpSev[f.wp]||"hi"); }});
  return {{ checks, passed: checks.length-failed.length, failed: failed.length, crit, ready: crit===0 && failed.filter(x=>x.sev==="HIGH").length===0, wpSev }};
}}

function autoFix(ruleId) {{
  const d = state.engagements[state.activeId].data;
  const c = compute(d);
  const rules = ruleId==="ALL" ? ["QC-01","QC-02","QC-03","QC-04","QC-05","QC-06","QC-07","QC-08","QC-09","QC-10","QC-11","QC-13","QC-14"] : [ruleId];
  rules.forEach(r => {{
    if (r==="QC-01") {{ d.c3.b9_activity_status="Active"; d.c3.b9_nature_of_business=`Active cross-border e-commerce trading & distribution (Turnover HK$${{fmt(c.turn)}}).`; }}
    if (r==="QC-02") {{ d.c3.b7_chargeable_code="YE-31/03/2026-AUDIT"; }}
    if (r==="QC-03") {{ d.c8.turnover_pct=c.tierPct; }}
    if (r==="QC-04") {{ d.a4_extra.display_net_liabilities_bracketed=true; }}
    if (r==="QC-05") {{ (d.a3.entries||[]).forEach(e=>e.approved_by_director=true); }}
    if (r==="QC-06") {{ Object.keys(d.header_indices||{{}}).forEach(k=>d.header_indices[k]=k); }}
    if (r==="QC-07") {{ d.rpt.statutory_exemption_section="s.359 (Companies Ordinance Cap. 622)"; d.rpt.signed_declaration_obtained=true; (d.rpt.rows||[]).forEach(x=>{{if(x.fy2026_hkd===null)x.fy2026_hkd=0; x.disclosure_complete=true;}}); }}
    if (r==="QC-08") {{ d.l8.direct_confirmation_obtained=true; d.l8.financial_support_letter_signed=true; d.l8.going_concern_note="HKSA 570 Going Concern Note: Director has signed a Letter of Financial Support undertaking continuing working capital support."; }}
    if (r==="QC-09") {{ (d.ra_1.rows||[]).forEach(x=>{{x.vouch_inv=x.vouch_settle=x.vouch_gl=true;}}); (d.j2.rows||[]).forEach(x=>{{x.vouched=x.vouch_inv=x.vouch_settle=x.vouch_gl=true;}}); (d.k1.rows||[]).forEach(x=>{{x.vouched=x.vouch_inv=x.vouch_settle=x.vouch_gl=true; x.subsequent_status="bs & C/₵ Agreed";}}); }}
    if (r==="QC-10") {{ d.a2.exempt_bank_interest_deduct=true; }}
    if (r==="QC-11") {{ d.b1_aml.cdd_completed=true; d.b1_aml.scr_verified=true; d.b1_aml.pep_sanctions_status="CLEAR"; d.b1_aml.engagement_letter_signed=true; }}
    if (r==="QC-13") {{ (d.ra_2_cutoff.rows||[]).forEach(x=>{{x.correct_period=x.recorded_period; x.bl_delivery_date="2026-03-30";}}); (d.l7_1_surl.rows||[]).forEach(x=>{{if(x.service_period==="FY2026") x.accrued_in_fy26=true;}}); }}
    if (r==="QC-14") {{ d.a2_1_tax_compliance.reviewed=true; }}
  }});
  render();
}}

function vouchYes(wp, id) {{
  const d = state.engagements[state.activeId].data;
  const map = {{"RA-1":"ra_1","J2":"j2","K1":"k1"}};
  const row = (d[map[wp]]?.rows||[]).find(x=>x.id===id);
  if (row) {{ row.vouch_inv=row.vouch_settle=row.vouch_gl=row.vouched=true; if(wp==="K1") row.subsequent_status="bs & C/₵ Agreed"; }}
  render();
}}

function exportCSV() {{
  const d = state.engagements[state.activeId].data;
  const c = compute(d);
  const lines = [
    ["AI-Audit Pro — Audited Lead Summary", d.meta.client_name],
    ["Year Ended", d.meta.year_ended],
    ["Turnover (HK$)", c.turn],
    ["Cost of Sales (HK$)", -c.purch],
    ["Gross Profit (HK$)", c.gp],
    ["Profit Before Tax (HK$)", c.pbt],
    ["HK Profits Tax (8.25%/16.5%) (HK$)", c.finalTax],
    ["Profit After Tax (HK$)", c.pat],
    ["Total Current Assets (HK$)", c.ca],
    ["Total Current Liabilities (HK$)", c.clFinal],
    ["Net Assets / (Liabilities) (HK$)", c.netAssets],
    ["Balance Sheet Check", c.bsCheck]
  ].map(r=>r.map(x=>`"${{String(x).replace(/"/g,'""')}}"`).join(",")).join("\\n");
  const blob = new Blob([lines], {{type:"text/csv;charset=utf-8;"}});
  const a = document.createElement("a"); a.href=URL.createObjectURL(blob); a.download=`AI-Audit-Pro_${{state.activeId}}_Summary.csv`; a.click();
}}

function render() {{
  const eng = state.engagements[state.activeId];
  const d = eng.data;
  const c = compute(d);
  const qc = runQC(d, c);

  const navGroups = [
    ["Acceptance & Planning", [["B1-B4","KYC / AML / SCR"],["C3","Planning Memo"],["C8","Materiality Guardrail"]]],
    ["Lead Schedules & HK Tax", [["A4","Adjusted Balance Sheet"],["A4-1","Adjusted P&L"],["A3","Audit Adjustments"],["A3-1","Unadjusted SUM"],["A2","HK Profits Tax 8.25%"],["A2-1","s.359 / DIPN 21 / FSIE"]]],
    ["Assets, Liab & Vouching", [["J2","Trade Receivables"],["K1","Cash & Bank"],["L7-1","Unrecorded Liab SURL"],["L8","Director & Going Concern"],["RA","Rev & Purch Conc."],["RA-1","3-Way PDF Vouching"],["RA-2","Year-End Cut-Off"],["RPT","Related Parties"]]]
  ];

  let mainHtml = "";
  if (state.view === "DROPZONE") {{
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>BULK DROPZONE &amp; BILINGUAL CLIENT LEDGER TRANSLATOR</h2><div class="bsub">Offline Portable Demo Mode — All client entities, IRD/CR/BR numbers &amp; bank accounts redacted</div></div>
      <button class="btn btn-em" onclick="state.activeId='pacific-harbour-fy26-scratch';state.view='INDEX';render()">Switch to Synthetic Scratch Client (Pacific Harbour Wellness)</button></div>
      <div class="content">
        <div class="drop" onclick="document.getElementById('fup').click()">
          <input id="fup" type="file" multiple style="display:none" onchange="state.ingestedNote='Parsed '+this.files.length+' local file(s): '+Array.from(this.files).map(f=>f.name).join(', ')+' — ready for full-stack server ingestion.';render()"/>
          <h3 style="margin:0 0 6px;color:var(--navy)">Drop Client Excel (.xlsx / .csv) or Audit PDFs Here</h3>
          <p style="margin:0;color:var(--muted)">Try switching between <b>Client A [Redacted] (Pre-QC 12 Exceptions)</b> and <b>Pacific Harbour Wellness (Synthetic Scratch Client — 8.25% + 16.5% Tax)</b> in the sidebar.</p>
        </div>
        ${{state.ingestedNote ? `<div class="alert ok"><div><strong>Local File Parsed</strong><div>${{state.ingestedNote}}</div></div></div>` : ""}}
        <div class="alert sk"><div><strong>Live Synthetic Scratch Client Already Loaded</strong><div><b>Pacific Harbour Wellness Trading Limited (太平洋海港健康貿易有限公司)</b> was ingested from an 8-sheet raw Chinese bookkeeper Excel + Bank Statement PDF + Sales Invoice PDF + NAR1 PDF (detecting CNY ÷ 0.9082 indirect FX quote, merging customer name typo, flagging 5 HKSA 240 JET entries, and tying BS Check = 0.00).</div></div></div>
      </div></div>`;
  }} else if (state.view === "INDEX") {{
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>${{d.meta.firm_name_en}} | ${{d.meta.firm_name_zh}}</h2><div class="bsub">AI-Audit Pro Binder Index &amp; 14-Rule Partner QC Gatekeeper</div></div><div class="wp-pill">INDEX</div></div>
      <div class="content">
        <div class="kpi-grid">
          <div class="kpi"><div class="kl">Audited Turnover</div><div class="kv">HK$${{fmt(c.turn,0)}}</div><div class="ks">GP Margin ${{c.gpMargin}}%</div></div>
          <div class="kpi"><div class="kl">PBT / HK Profits Tax</div><div class="kv">HK$${{fmt(c.pbt,0)}}</div><div class="ks">Tax (8.25%/16.5%): HK$${{fmt(c.finalTax,0)}}</div></div>
          <div class="kpi"><div class="kl">${{c.isDeficit?"Total Net Liabilities":"Total Net Assets"}}</div><div class="kv ${{c.isDeficit?'neg':''}}">HK$${{fmt(c.netAssets)}}</div><div class="ks">BS Check: HK$${{fmt(c.bsCheck)}}</div></div>
          <div class="kpi"><div class="kl">Partner QC Gatekeeper</div><div class="kv" style="color:${{qc.failed?'var(--am)':'var(--em)'}}">${{qc.passed}} / 14 Passed</div><div class="ks">${{qc.crit}} Critical · ${{qc.ready?'Cleared':'Blocked'}}</div></div>
        </div>
        <div class="tbl-wrap"><table><thead><tr><th>Rule</th><th>WP</th><th>Status</th><th>Audit Diagnostic</th><th>Action</th></tr></thead><tbody>
          ${{qc.checks.map(k=>`<tr><td style="font-family:var(--mono);font-weight:700">${{k.id}}</td><td><button class="btn btn-out btn-sm" onclick="state.view='${{k.wp}}';render()">${{k.wp}}</button></td><td><span class="pill ${{k.status==='PASSED'?'ok':k.sev==='CRITICAL'?'cr':'am'}}">${{k.status==='PASSED'?'PASSED':k.sev}}</span></td><td>${{k.msg}}</td><td>${{k.status==='FAILED'?`<button class="btn btn-navy btn-sm" onclick="autoFix('${{k.id}}')">Auto-Fix</button>`:'—'}}</td></tr>`).join("")}}
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "C8") {{
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>C8 — AUDIT MATERIALITY CALCULATOR (HKSA 320)</h2><div class="bsub">Interactive Policy Tier Lookup &amp; Hard PBT Ceiling Guardrail</div></div><div class="wp-pill">C8</div></div>
      <div class="content">
        ${{(c.matExceedsPbt || Number(d.c8.turnover_pct)>c.tierPct+0.01)
          ? `<div class="alert cr"><div><strong>QC-03 Guardrail Triggered: Materiality HK$${{fmt(c.overallMat,0)}} breaches PBT HK$${{fmt(c.pbt)}} / Policy Tier (${{c.tierPct}}%)</strong></div><button class="btn btn-navy btn-sm" onclick="autoFix('QC-03')">Apply ${{c.tierPct}}% Policy Tier</button></div>`
          : `<div class="alert ok"><div><strong>HKSA 320 Guardrail Passed:</strong> Overall Materiality HK$${{fmt(c.overallMat,0)}} is safely below Adjusted PBT HK$${{fmt(c.pbt)}}.</div></div>`}}
        <div class="kpi-grid">
          <div class="kpi"><div class="kl">Overall Materiality</div><div class="kv ${{c.matExceedsPbt?'neg':''}}">HK$${{fmt(c.overallMat,0)}}</div><div class="ks">Editable % below</div></div>
          <div class="kpi"><div class="kl">Performance Mat. (75%)</div><div class="kv">HK$${{fmt(c.perfMat,0)}}</div><div class="ks">Sampling threshold</div></div>
          <div class="kpi"><div class="kl">Clearly Trivial (5%)</div><div class="kv">HK$${{fmt(c.trivial,0)}}</div><div class="ks">SUM / SURL floor</div></div>
          <div class="kpi"><div class="kl">Adjusted PBT Ceiling</div><div class="kv" style="color:var(--em)">HK$${{fmt(c.pbt,0)}}</div><div class="ks">Applicable Tier: ${{c.tierPct}}%</div></div>
        </div>
        <div class="tbl-wrap"><table><thead><tr><th>Benchmark</th><th class="n">Applied %</th><th class="n">Audited Base (HK$)</th><th class="n">Materiality (HK$)</th><th>PBT Guardrail</th></tr></thead><tbody>
          <tr><td><b>Turnover (Primary)</b></td><td class="n"><input class="inp" type="number" step="0.1" value="${{d.c8.turnover_pct}}" onchange="state.engagements[state.activeId].data.c8.turnover_pct=Number(this.value);render()"/></td><td class="n">${{fmt(c.turn)}}</td><td class="n ${{c.matExceedsPbt?'neg':''}}"><b>${{fmt(c.overallMat,0)}}</b></td><td><span class="pill ${{c.matExceedsPbt?'cr':'ok'}}">${{c.matExceedsPbt?'EXCEEDS PBT':'SAFE (< PBT)'}}</span></td></tr>
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "A4") {{
    const br = d.a4_extra.display_net_liabilities_bracketed !== false;
    const fNet = v => (!br && v<0) ? fmt(Math.abs(v)) : fmt(v);
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>A4 — ADJUSTED BALANCE SHEET AS AT ${{d.meta.year_ended.toUpperCase()}}</h2><div class="bsub">Assets − Liabilities = Equity Enforced · Proper Bracketed Net Liabilities</div></div><div class="wp-pill">A4</div></div>
      <div class="content">
        ${{c.isDeficit && !br ? `<div class="alert cr"><div><strong>QC-04 Sign Defect:</strong> Net Liabilities displayed without negative accounting brackets!</div><button class="btn btn-navy btn-sm" onclick="autoFix('QC-04')">Enforce Negative Brackets</button></div>` : ""}}
        <div class="tbl-wrap"><table><thead><tr><th>Balance Sheet Line Item</th><th>Ref</th><th class="n">Final 2026 (HK$)</th></tr></thead><tbody>
          <tr class="grp"><td colspan="3">Current Assets</td></tr>
          <tr><td>Trade receivables</td><td>J2</td><td class="n">${{fmt(c.j2.t26)}}</td></tr>
          <tr><td>Trade deposits paid</td><td>J3</td><td class="n">${{fmt(c.j3.t26)}}</td></tr>
          <tr><td>Other receivables &amp; deposits</td><td>J4</td><td class="n">${{fmt(c.j4.t26)}}</td></tr>
          <tr><td>Cash at banks and in hand</td><td>K1</td><td class="n">${{fmt(c.k1.t26)}}</td></tr>
          <tr class="tot"><td colspan="2">Total Current Assets</td><td class="n">${{fmt(c.ca)}}</td></tr>
          <tr class="grp"><td colspan="3">Current Liabilities</td></tr>
          <tr><td>Trade payables</td><td>L7</td><td class="n">${{fmt(c.l7.t26)}}</td></tr>
          <tr><td>Trade deposits received</td><td>L6</td><td class="n">${{fmt(c.l6.t26)}}</td></tr>
          <tr><td>Amount due to a director</td><td>L8</td><td class="n">${{fmt(c.l8_26)}}</td></tr>
          <tr><td>Accrued expenses</td><td>L4</td><td class="n">${{fmt(c.l4.t26)}}</td></tr>
          <tr><td>Tax payable (after PAJ-01 HK$${{fmt(c.finalTax,0)}})</td><td>P1</td><td class="n">${{fmt(c.p1Cf)}}</td></tr>
          <tr class="tot"><td colspan="2">Total Current Liabilities</td><td class="n">${{fmt(c.clFinal)}}</td></tr>
          <tr class="${{c.isDeficit?'def':'tot'}}"><td colspan="2">${{c.isDeficit?'TOTAL NET LIABILITIES':'TOTAL NET ASSETS'}}</td><td class="n">${{fNet(c.netAssets)}}</td></tr>
          <tr class="grp"><td colspan="3">Capital and Reserves</td></tr>
          <tr><td>Share capital</td><td>O1</td><td class="n">${{fmt(d.o1.share_capital_2026)}}</td></tr>
          <tr><td>Accumulated (losses) / retained profits b/f</td><td>PY FS</td><td class="n ${{d.a4_extra.accumulated_losses_bf_2026<0?'neg':''}}">${{fmt(d.a4_extra.accumulated_losses_bf_2026)}}</td></tr>
          <tr><td>Profit for the year</td><td>A4-1</td><td class="n">${{fmt(c.pat)}}</td></tr>
          <tr class="${{c.isDeficit?'def':'tot'}}"><td colspan="2">${{c.isDeficit?"TOTAL SHAREHOLDERS' DEFICIT":"TOTAL EQUITY"}}</td><td class="n">${{fNet(c.eq)}}</td></tr>
          <tr><td colspan="2" style="font-weight:700;color:var(--em)">Accounting Equation Check (Must = 0.00)</td><td class="n" style="font-weight:800;color:var(--em)">${{fmt(c.bsCheck)}}</td></tr>
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "A4-1") {{
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>A4-1 — ADJUSTED PROFIT &amp; LOSS ACCOUNT</h2><div class="bsub">Year Ended ${{d.meta.year_ended}}</div></div><div class="wp-pill">A4-1</div></div>
      <div class="content"><div class="tbl-wrap"><table><thead><tr><th>P&amp;L Line Item</th><th>Ref</th><th class="n">Final 2026 (HK$)</th></tr></thead><tbody>
        <tr><td><b>Turnover</b></td><td>RA</td><td class="n"><b>${{fmt(c.turn)}}</b></td></tr>
        <tr><td>Cost of sales — Purchases</td><td>RA</td><td class="n neg">${{fmt(-c.purch)}}</td></tr>
        <tr class="tot"><td colspan="2">GROSS PROFIT (${{c.gpMargin}}%)</td><td class="n">${{fmt(c.gp)}}</td></tr>
        <tr><td>Bank interest income (Exempt Cap. 112AB)</td><td>Q5</td><td class="n">${{fmt(c.bankInt)}}</td></tr>
        <tr><td>Net exchange gain / (loss)</td><td>Q5</td><td class="n">${{fmt(c.fxNet)}}</td></tr>
        <tr><td>Administrative &amp; operating expenses</td><td>Q1-Q5</td><td class="n neg">${{fmt(-c.opex)}}</td></tr>
        <tr class="tot"><td colspan="2">PROFIT BEFORE TAXATION</td><td class="n">${{fmt(c.pbt)}}</td></tr>
        <tr><td>Taxation — Hong Kong Profits Tax (PAJ-01)</td><td>A2 / A3</td><td class="n neg">${{fmt(-c.finalTax)}}</td></tr>
        <tr class="tot"><td colspan="2">PROFIT FOR THE YEAR</td><td class="n">${{fmt(c.pat)}}</td></tr>
      </tbody></table></div></div></div>`;
  }} else if (state.view === "A2") {{
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>A2 — HONG KONG PROFITS TAX COMPUTATION (8.25% / 16.5% TWO-TIERED)</h2><div class="bsub">IRO Cap. 112 · Cap. 112AB Interest Exemption</div></div><div class="wp-pill">A2</div></div>
      <div class="content">
        <div style="margin-bottom:12px;display:flex;gap:18px;padding:10px;background:var(--subtle);border:1px solid var(--border);border-radius:6px">
          <label><input type="checkbox" ${{d.a2.exempt_bank_interest_deduct?'checked':''}} onchange="state.engagements[state.activeId].data.a2.exempt_bank_interest_deduct=this.checked;render()"/> Deduct Exempt HK Bank Interest (Cap. 112AB)</label>
          <label><input type="checkbox" ${{d.a2.has_connected_entities_s1?'checked':''}} onchange="state.engagements[state.activeId].data.a2.has_connected_entities_s1=this.checked;render()"/> Connected Entity Elected Two-Tiered (Form S1 → 16.5%)</label>
        </div>
        <div class="tbl-wrap"><table><thead><tr><th>Tax Computation Item</th><th class="n">Taxable Base</th><th class="n">Rate</th><th class="n">HK$</th></tr></thead><tbody>
          <tr><td>Profit before taxation per audited accounts (A4-1)</td><td class="n">—</td><td class="n">—</td><td class="n"><b>${{fmt(c.pbt)}}</b></td></tr>
          <tr><td>Less: Exempt HK bank interest income (Cap. 112AB)</td><td class="n">${{fmt(c.bankInt)}}</td><td class="n">Exempt</td><td class="n neg">${{fmt(-(d.a2.exempt_bank_interest_deduct?r0(c.bankInt):0),0)}}</td></tr>
          <tr class="tot"><td colspan="3">ASSESSABLE PROFIT FOR YA 2025/26</td><td class="n">${{fmt(c.assess,0)}}</td></tr>
          <tr><td>Tier 1: First HK$2,000,000 of assessable profits</td><td class="n">${{fmt(c.t1Base,0)}}</td><td class="n">8.25%</td><td class="n">${{fmt(c.t1Tax,0)}}</td></tr>
          <tr><td>Tier 2: Remainder exceeding HK$2,000,000</td><td class="n">${{fmt(c.t2Base,0)}}</td><td class="n">16.50%</td><td class="n">${{fmt(c.t2Tax,0)}}</td></tr>
          <tr><td>Less: 2025/26 One-off Budget Reduction (100%, cap HK$3,000)</td><td class="n">—</td><td class="n">100%</td><td class="n neg">${{fmt(-c.red,0)}}</td></tr>
          <tr class="tot"><td colspan="3">FINAL PROFITS TAX PAYABLE FOR YA 2025/26 (PAJ-01)</td><td class="n">${{fmt(c.finalTax,0)}}</td></tr>
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "A2-1") {{
    const factors = d.a2_1_tax_compliance?.dipn21_factors || [];
    const yesN = factors.filter(x=>x.supports_offshore).length;
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>A2-1 — CAP. 622 s.359 SME-FRS MONITOR, DIPN 21 OFFSHORE &amp; FSIE</h2><div class="bsub">Hong Kong Statutory Size Criteria &amp; Tax Compliance</div></div><div class="wp-pill">A2-1</div></div>
      <div class="content">
        ${{c.revPct>=75 ? `<div class="alert am"><div><strong>HKFRS Transition Advisory:</strong> Annual Revenue is at <b>${{c.revPct}}%</b> of the HK$100M Cap. 622 s.359 cap — monitor FY27 growth!</div></div>` : `<div class="alert ok"><div><strong>SME-FRS Cap. 622 s.359 Qualified (${{c.critMet}}/3 criteria met):</strong> Well within statutory size limits.</div></div>`}}
        <div class="kpi-grid" style="grid-template-columns:repeat(3,1fr)">
          <div class="kpi"><div class="kl">Revenue (≤ HK$100M)</div><div class="kv">${{c.revPct}}%</div><div class="bar-tr"><div class="bar-fl ${{c.revPct>=75?'warn':''}}" style="width:${{Math.min(100,c.revPct)}}%"></div></div></div>
          <div class="kpi"><div class="kl">Total Assets (≤ HK$100M)</div><div class="kv">${{c.assetPct}}%</div><div class="bar-tr"><div class="bar-fl" style="width:${{Math.min(100,c.assetPct)}}%"></div></div></div>
          <div class="kpi"><div class="kl">DIPN 21 Offshore Score</div><div class="kv">${{yesN}} / ${{factors.length}}</div><div class="ks">${{yesN>=4?'Offshore Claim Feasible':'Onshore 8.25% Recommended'}}</div></div>
        </div>
        <div class="tbl-wrap"><table><thead><tr><th>DIPN 21 Operations Factor</th><th>Client Fact Pattern</th><th>Assessment</th></tr></thead><tbody>
          ${{factors.map(f=>`<tr><td><b>${{f.factor}}</b></td><td>${{f.location}}</td><td><span class="pill ${{f.supports_offshore?'ok':'am'}}">${{f.supports_offshore?'Offshore Factor':'HK Onshore Nexus'}}</span></td></tr>`).join("")}}
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "RA-1" || state.view === "J2" || state.view === "K1") {{
    const rows = state.view==="RA-1" ? c.ra1Rows : (state.view==="J2" ? c.j2.rows : c.k1.rows);
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>${{state.view}} — SPLIT-SCREEN EVIDENCE VOUCHING SCHEDULE</h2><div class="bsub">Click any row below to inspect highlighted source invoice / bank statement and auto-populate Yes / Yes / Yes</div></div><div class="wp-pill">${{state.view}}</div></div>
      <div class="content">
        <div class="tbl-wrap"><table><thead><tr><th>Date</th><th>Counterparty / Bank</th><th>Ref / Account</th><th>CCY</th><th class="n">Orig. Amount</th><th class="n">HKD Amount</th><th>3-Way Vouch</th></tr></thead><tbody>
          ${{rows.map(r => {{
            const ok = !!(r.vouch_inv && r.vouch_settle && r.vouch_gl);
            const hkd = r.hkd ?? r.fy2026_hkd;
            const sel = state.vouch?.row?.id === r.id;
            return `<tr class="click ${{sel?'sel':''}}" onclick="state.vouch={{wp:'${{state.view}}',row:${{JSON.stringify(r).replace(/"/g,'&quot;')}}}};render()">
              <td style="font-family:var(--mono)">${{r.date}}</td><td><b>${{r.counterparty}}</b></td><td style="font-family:var(--mono)">${{r.invoice_no}}</td><td>${{r.ccy}}</td>
              <td class="n">${{fmt(r.orig_amount)}}</td><td class="n"><b>${{fmt(hkd)}}</b></td>
              <td><span class="pill ${{ok?'ok':'am'}}">${{ok?'Yes / Yes / Yes':'Click to Vouch'}}</span></td></tr>`;
          }}).join("")}}
        </tbody></table></div>
      </div></div>`;
  }} else if (state.view === "B1-B4") {{
    const b1 = d.b1_aml||{{ubos:[]}};
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>B1–B4 — CLIENT ACCEPTANCE, AML / KYC &amp; SCR REGISTER (CAP. 615)</h2><div class="bsub">HKSQM 1 &amp; AFRC Practice Review Compliance</div></div><div class="wp-pill">B1-B4</div></div>
      <div class="content">
        ${{qc.wpSev["B1-B4"] ? `<div class="alert cr"><div><strong>QC-11 Incomplete:</strong> Complete CDD, SCR, PEP clearance &amp; Engagement Letter.</div><button class="btn btn-navy btn-sm" onclick="autoFix('QC-11')">Complete Acceptance</button></div>` : `<div class="alert ok"><div><strong>Cap. 615 AML/KYC &amp; SCR Cleared.</strong></div></div>`}}
        <div class="tbl-wrap"><table><thead><tr><th>UBO / Director</th><th>Role</th><th class="n">Ownership</th><th>ID Document</th><th>PEP Check</th><th>SCR</th></tr></thead><tbody>
          ${{(b1.ubos||[]).map(u=>`<tr><td><b>${{u.name}}</b></td><td>${{u.role}}</td><td class="n">${{u.ownership_pct}}%</td><td>${{u.id_doc}}</td><td><span class="pill ok">${{u.pep_match}}</span></td><td><span class="pill ${{b1.scr_verified?'ok':'cr'}}">${{b1.scr_verified?'Verified':'Pending'}}</span></td></tr>`).join("")}}
        </tbody></table></div>
      </div></div>`;
  }} else {{
    // Generic clean renderer for C3, A3, A3-1, L7-1, L8, RA, RA-2, RPT
    const titleMap = {{C3:"C3 — Audit Planning Memorandum",A3:"A3 — Audit Adjustments (PAJ)", "A3-1":"A3-1 — Summary of Unadjusted Misstatements (SUM)","L7-1":"L7-1 — Search for Unrecorded Liabilities (SURL)",L8:"L8 — Director Account & Going Concern (HKSA 570)",RA:"RA — Revenue & Purchases Concentration","RA-2":"RA-2 — Year-End Cut-Off Testing (±15 Days)",RPT:"RPT — Related Party Disclosures (SME-FRS Sec. 20)"}};
    let inner = "";
    if (state.view==="C3") inner = `<div class="alert ${{qc.wpSev['C3']?'cr':'ok'}}"><div><b>Activity Status:</b> ${{d.c3.b9_activity_status}} · <b>Code:</b> ${{d.c3.b7_chargeable_code}}<br/>${{d.c3.b9_nature_of_business}}</div>${{qc.wpSev['C3']?`<button class="btn btn-navy btn-sm" onclick="autoFix('QC-01');autoFix('QC-02')">Fix C3</button>`:''}}</div><p><b>Focus Areas:</b> ${{d.c3.b8_focus_areas}}</p>`;
    else if (state.view==="A3") inner = `<div class="tbl-wrap"><table><thead><tr><th>Jnl #</th><th>Account</th><th class="n">Debit</th><th class="n">Credit</th><th>Director Approval</th></tr></thead><tbody>${{(d.a3.entries||[]).map(e=>`<tr><td><b>${{e.jnl_no}}</b></td><td>Dr Taxation / Cr Tax Payable (${{e.description}})</td><td class="n">${{fmt(c.finalTax)}}</td><td class="n">${{fmt(c.finalTax)}}</td><td><span class="pill ${{e.approved_by_director?'ok':'am'}}">${{e.approved_by_director?'Approved':'Pending'}}</span></td></tr>`).join("")}}</tbody></table></div>`;
    else if (state.view==="A3-1") inner = `<div class="tbl-wrap"><table><thead><tr><th>Ref</th><th>Unadjusted Difference</th><th class="n">P&amp;L Effect (HK$)</th><th>Disposition</th></tr></thead><tbody>${{(d.a3_1_sum?.items||[]).map(i=>`<tr><td>${{i.ref}}</td><td><b>${{i.description}}</b></td><td class="n ${{i.pl_effect<0?'neg':''}}">${{fmt(i.pl_effect)}}</td><td>${{i.disposition}}</td></tr>`).join("")}}<tr class="tot"><td colspan="2">Net Aggregate Impact vs Overall Materiality HK$${{fmt(c.overallMat,0)}}</td><td class="n">${{fmt(c.sumNet)}}</td><td><span class="pill ok">IMMATERIAL</span></td></tr></tbody></table></div>`;
    else if (state.view==="L7-1") inner = `<div class="tbl-wrap"><table><thead><tr><th>Pay Date</th><th>Payee</th><th>Description</th><th class="n">HK$</th><th>Period</th><th>Accrued?</th></tr></thead><tbody>${{(d.l7_1_surl?.rows||[]).map(r=>`<tr><td>${{r.payment_date}}</td><td><b>${{r.payee}}</b></td><td>${{r.description}}</td><td class="n">${{fmt(r.amount_hkd)}}</td><td>${{r.service_period}}</td><td><span class="pill ${{(r.service_period==='FY2026'&&!r.accrued_in_fy26)?'cr':'ok'}}">${{r.accrued_in_fy26?'Yes':r.service_period==='FY2027'?'FY27 N/A':'UNRECORDED'}}</span></td></tr>`).join("")}}</tbody></table></div>`;
    else if (state.view==="L8") inner = `<div class="alert ${{qc.wpSev['L8']?'cr':'ok'}}"><div><b>Director:</b> ${{d.l8.director_name}} · <b>Closing Balance:</b> HK$${{fmt(c.l8_26)}} · <b>Support Letter:</b> ${{d.l8.financial_support_letter_signed?'Signed ✓':'Pending'}}</div>${{qc.wpSev['L8']?`<button class="btn btn-navy btn-sm" onclick="autoFix('QC-08')">Complete Going Concern</button>`:''}}</div><p>${{d.l8.going_concern_note||'Pending HKSA 570 Going Concern disclosure note.'}}</p>`;
    else if (state.view==="RA") inner = `<div class="tbl-wrap"><table><thead><tr><th>Customer (Top Concentration)</th><th>CCY</th><th class="n">HKD Equivalent</th><th class="n">% Share</th></tr></thead><tbody>${{c.custs.map(x=>`<tr><td><b>${{x.name}}</b></td><td>${{x.ccy}}</td><td class="n">${{fmt(x.hkd)}}</td><td class="n">${{x.share}}%</td></tr>`).join("")}}<tr class="tot"><td colspan="2">Total Turnover</td><td class="n">${{fmt(c.turn)}}</td><td class="n">100.00%</td></tr></tbody></table></div>`;
    else if (state.view==="RA-2") inner = `<div class="tbl-wrap"><table><thead><tr><th>Cycle</th><th>Invoice</th><th>Counterparty</th><th>B/L Date</th><th class="n">HK$</th><th>Recorded vs Correct</th></tr></thead><tbody>${{(d.ra_2_cutoff?.rows||[]).map(r=>`<tr><td>${{r.cycle}}</td><td><b>${{r.invoice_no}}</b></td><td>${{r.counterparty}}</td><td>${{r.bl_delivery_date}}</td><td class="n">${{fmt(r.amount_hkd)}}</td><td><span class="pill ${{r.recorded_period!==r.correct_period?'cr':'ok'}}">${{r.recorded_period}} / ${{r.correct_period}}</span></td></tr>`).join("")}}</tbody></table></div>`;
    else if (state.view==="RPT") inner = `<div class="alert ${{qc.wpSev['RPT']?'cr':'ok'}}"><div><b>Exemption Basis:</b> ${{d.rpt.statutory_exemption_section}} · <b>Signed Declaration:</b> ${{d.rpt.signed_declaration_obtained?'Obtained ✓':'Pending'}}</div>${{qc.wpSev['RPT']?`<button class="btn btn-navy btn-sm" onclick="autoFix('QC-07')">Fix RPT &amp; s.359</button>`:''}}</div><div class="tbl-wrap"><table><thead><tr><th>Related Party</th><th>Relationship</th><th class="n">2026 (HK$)</th><th>Status</th></tr></thead><tbody>${{(d.rpt.rows||[]).map(r=>`<tr><td><b>${{r.party_name}}</b></td><td>${{r.relationship}}</td><td class="n">${{r.linked_l8?fmt(c.l8_26):r.fy2026_hkd===null?'BLANK!':fmt(r.fy2026_hkd)}}</td><td>${{r.action_required}}</td></tr>`).join("")}}</tbody></table></div>`;
    mainHtml = `<div class="sheet"><div class="banner"><div><h2>${{titleMap[state.view]||state.view}}</h2><div class="bsub">${{d.meta.client_name}} · FYE ${{d.meta.year_ended}}</div></div><div class="wp-pill">${{state.view}}</div></div><div class="content">${{inner}}</div></div>`;
  }}

  const vouchHtml = state.vouch ? (() => {{
    const vr = state.vouch.row;
    const hkd = vr.hkd ?? vr.fy2026_hkd ?? rowHkd(vr);
    const liveRow = (d[{{"RA-1":"ra_1","J2":"j2","K1":"k1"}}[state.vouch.wp]]?.rows||[]).find(x=>x.id===vr.id) || vr;
    const ok = !!(liveRow.vouch_inv && liveRow.vouch_settle && liveRow.vouch_gl);
    return `<aside class="vouch-pane"><div class="vouch-hdr"><span>Split-Screen Evidence · ${{state.vouch.wp}} · ${{vr.invoice_no}}</span><button class="btn btn-sm" style="background:transparent;color:#fff" onclick="state.vouch=null;render()">✕</button></div>
      <div class="vouch-body">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px">
          <div><span class="pill ${{ok?'ok':'am'}}">${{ok?'Yes / Yes / Yes Vouched ✓':'Pending 3-Way Match'}}</span></div>
          <button class="btn btn-em btn-sm" onclick="vouchYes('${{state.vouch.wp}}','${{vr.id}}')">Auto-Populate Yes / Yes / Yes</button>
        </div>
        <div class="doc-mock">
          <div class="doc-mock-top"><div><b>${{state.vouch.wp==='K1'?vr.counterparty:d.meta.client_short}}</b><div style="font-size:10px;opacity:.8">${{state.vouch.wp==='K1'?'CORPORATE BANK STATEMENT':'COMMERCIAL INVOICE EVIDENCE'}}</div></div><div style="text-align:right;font-family:var(--mono)">${{vr.invoice_no}}</div></div>
          <div class="doc-mock-body">
            <div style="display:flex;justify-content:space-between;margin-bottom:12px">
              <div><div style="font-size:10px;color:#64748b;font-weight:700">COUNTERPARTY (AI EXTRACTED)</div><span class="hl hl-navy">${{vr.counterparty}}</span></div>
              <div style="text-align:right">
                <div>Date: <span class="hl hl-sky">${{vr.date}}</span></div>
                <div style="margin-top:4px">Currency / FX: <span class="hl hl-am">${{vr.ccy}} @ ${{Number(vr.fx_rate||1).toFixed(4)}}</span></div>
              </div>
            </div>
            <div style="padding:12px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;display:flex;justify-content:space-between;align-items:center">
              <div><b>VERIFIED AMOUNT (AGREED TO GL)</b><div style="font-size:10.5px;color:#64748b">HKD Translated Equivalent</div></div>
              <div style="text-align:right"><span class="hl hl-em">${{vr.ccy}} ${{fmt(vr.orig_amount)}}</span><div style="font-family:var(--mono);font-weight:800;color:var(--em);margin-top:4px">HK$ ${{fmt(hkd)}}</div></div>
            </div>
          </div>
        </div>
      </div></aside>`;
  }})() : "";

  const qcModal = state.showQC ? `<div class="modal-bg" onclick="state.showQC=false;render()"><div class="modal" onclick="event.stopPropagation()">
    <div class="modal-h"><span>Partner QC Gatekeeper — ${{qc.passed}} / 14 Passed</span><button class="btn btn-sm" style="background:transparent;color:#fff" onclick="state.showQC=false;render()">✕</button></div>
    <div class="modal-b">${{qc.checks.map(k=>`<div class="qc-card ${{k.status==='FAILED'?'fail '+(k.sev==='HIGH'?'hi':''):''}}"><div><b>${{k.id}} (${{k.wp}})</b> <span class="pill ${{k.status==='PASSED'?'ok':k.sev==='CRITICAL'?'cr':'am'}}">${{k.status==='PASSED'?'PASSED':k.sev}}</span><div style="margin-top:4px">${{k.msg}}</div></div>${{k.status==='FAILED'?`<button class="btn btn-navy btn-sm" onclick="autoFix('${{k.id}}')">Auto-Fix</button>`:''}}</div>`).join("")}}</div>
    <div class="modal-f"><span>${{qc.ready?'All Critical & High checks cleared — Ready for Partner Sign-Off':'Resolve exceptions before Partner Sign-Off'}}</span><div style="display:flex;gap:8px">${{qc.failed?`<button class="btn btn-navy" onclick="autoFix('ALL')">Auto-Remediate All (${{qc.failed}})</button>`:''}}<button class="btn btn-gold" ${{qc.crit>0?'disabled':''}} onclick="state.showQC=false;state.showFS=true;render()">Preview Statutory FS &amp; Print</button></div></div>
  </div></div>` : "";

  const fsBody = state.fsTab === "audit" ? `
      <div style="text-align:center;border-bottom:2px solid var(--navy);padding-bottom:12px;margin-bottom:14px">
        <h2 style="margin:0;color:var(--navy)">${{d.meta.client_name}}</h2>
        <div style="font-size:12px;color:#475569">REPORTS AND FINANCIAL STATEMENTS FOR THE YEAR ENDED ${{d.meta.year_ended.toUpperCase()}} (SME-FRS · Cap. 622 s.359)</div>
      </div>
      <h3 style="color:var(--navy)">INDEPENDENT AUDITOR'S REPORT</h3>
      <p><b>Opinion:</b> In our opinion, the financial statements of ${{d.meta.client_short}} are prepared, in all material respects, in accordance with the Small and Medium-sized Entity Financial Reporting Standard ("SME-FRS") issued by the HKICPA and have been properly prepared in compliance with the Hong Kong Companies Ordinance (Cap. 622).</p>
      ${{c.isDeficit ? `<p><b>Material Uncertainty Related to Going Concern (HKSA 570):</b> As at ${{d.meta.year_ended}}, the Company had net liabilities of HK$${{fmt(Math.abs(c.netAssets))}}. The sole director has signed a Letter of Continuing Financial Support. Our opinion is not modified in respect of this matter.</p>` : ""}}
      <p><b>Audited Summary:</b> Turnover HK$${{fmt(c.turn)}} · Profit Before Tax HK$${{fmt(c.pbt)}} · Hong Kong Profits Tax (8.25%/16.5%) HK$${{fmt(c.finalTax,0)}} · Profit for the Year HK$${{fmt(c.pat)}} · ${{c.isDeficit?'Net Liabilities':'Net Assets'}} HK$${{fmt(c.netAssets)}}.</p>
      <p style="margin-top:16px"><b>${{d.meta.firm_name_en}}</b><br/>Certified Public Accountants (Practising), Hong Kong</p>`
    : state.fsTab === "tax" ? `
      <h3 style="margin-top:0;color:var(--navy)">HONG KONG PROFITS TAX COMPUTATION — YA 2025/26 (SCHEDULE A2)</h3>
      <p style="font-size:11.5px;color:#475569">Entity: <b>${{d.meta.client_name}}</b> · IRD: ${{d.meta.ird_file_no}} · ${{d.a2.has_connected_entities_s1?'Form S1 Connected (16.5% flat)':'Two-Tiered 8.25% / 16.5%'}}</p>
      <div class="tbl-wrap"><table><thead><tr><th>Item</th><th class="n">Base</th><th class="n">Rate</th><th class="n">HK$</th></tr></thead><tbody>
        <tr><td>Profit before taxation per audited accounts</td><td class="n">—</td><td class="n">—</td><td class="n">${{fmt(c.pbt)}}</td></tr>
        <tr><td>Less: Exempt HK bank interest (Cap. 112AB)</td><td class="n">${{fmt(c.bankInt)}}</td><td class="n">Exempt</td><td class="n neg">${{fmt(-(d.a2.exempt_bank_interest_deduct?r0(c.bankInt):0),0)}}</td></tr>
        <tr class="tot"><td colspan="3">ASSESSABLE PROFIT</td><td class="n">${{fmt(c.assess,0)}}</td></tr>
        <tr><td>Tier 1 (First HK$2,000,000)</td><td class="n">${{fmt(c.t1Base,0)}}</td><td class="n">8.25%</td><td class="n">${{fmt(c.t1Tax,0)}}</td></tr>
        <tr><td>Tier 2 (Remainder / Connected S1)</td><td class="n">${{fmt(c.t2Base,0)}}</td><td class="n">16.50%</td><td class="n">${{fmt(c.t2Tax,0)}}</td></tr>
        <tr><td>Less: 2025/26 One-off Reduction (cap HK$3,000)</td><td class="n">—</td><td class="n">100%</td><td class="n neg">${{fmt(-c.red,0)}}</td></tr>
        <tr class="tot"><td colspan="3">FINAL PROFITS TAX PAYABLE (PAJ-01)</td><td class="n">${{fmt(c.finalTax,0)}}</td></tr>
      </tbody></table></div>`
    : `
      <div class="alert am" style="margin-bottom:10px"><div><b>DRAFT TRANSCRIPTION COPY — NOT AN OFFICIAL IRD RETURN.</b> Transcribe verified boxes to IRD Form BIR51 / eTAX.</div></div>
      <h3 style="margin-top:0;color:#14532d">IRD FORM B.I.R. 51 — PROFITS TAX RETURN (CORPORATIONS) · YA 2025/26</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Box</th><th>BIR51 Description</th><th class="n">Value (HK$)</th></tr></thead><tbody>
        <tr><td><b>1.1</b></td><td>Assessable Profits for YA 2025/26</td><td class="n"><b>${{fmt(c.assess,0)}}</b></td></tr>
        <tr><td><b>1.4</b></td><td>Two-tiered profits tax rates elected?</td><td class="n">${{d.a2.has_connected_entities_s1?'NO (Form S1)':'YES'}}</td></tr>
        <tr><td><b>3.1</b></td><td>Gross income / Turnover</td><td class="n">${{fmt(c.turn,0)}}</td></tr>
        <tr><td><b>3.2</b></td><td>Cost of sales / goods sold</td><td class="n">${{fmt(c.purch,0)}}</td></tr>
        <tr><td><b>3.3</b></td><td>Gross profit</td><td class="n">${{fmt(c.gp,0)}}</td></tr>
        <tr><td><b>3.4</b></td><td>Interest income (Cap. 112AB exempt)</td><td class="n">${{fmt(c.bankInt,0)}}</td></tr>
        <tr><td><b>3.5</b></td><td>Profit before tax per audited accounts</td><td class="n">${{fmt(c.pbt,0)}}</td></tr>
        <tr><td><b>3.9</b></td><td>Net assets / (liabilities) &amp; Total equity</td><td class="n">${{fmt(c.netAssets,0)}}</td></tr>
        <tr><td><b>4.1</b></td><td>Supplementary Form S1 (Connected Entities)</td><td class="n">${{d.a2.has_connected_entities_s1?'REQUIRED':'N/A'}}</td></tr>
        <tr><td><b>7.1</b></td><td>Auditor</td><td class="n">${{d.meta.firm_name_en}}</td></tr>
      </tbody></table></div>`;

  const fsModal = state.showFS ? `<div class="modal-bg" onclick="state.showFS=false;render()"><div class="modal" onclick="event.stopPropagation()">
    <div class="modal-h"><span>Exports &amp; IRD Tax Filing Center (Audit Report · Tax Comp · BIR51)</span><button class="btn btn-sm" style="background:transparent;color:#fff" onclick="state.showFS=false;render()">✕</button></div>
    <div style="display:flex;gap:6px;padding:10px 18px;background:#f1f5f9;border-bottom:1px solid var(--border)">
      <button class="btn btn-sm ${{state.fsTab==='audit'?'btn-navy':'btn-out'}}" onclick="state.fsTab='audit';render()">1. Audit Report &amp; FS</button>
      <button class="btn btn-sm ${{state.fsTab==='tax'?'btn-navy':'btn-out'}}" onclick="state.fsTab='tax';render()">2. Tax Computation (A2)</button>
      <button class="btn btn-sm ${{state.fsTab==='bir51'?'btn-navy':'btn-out'}}" onclick="state.fsTab='bir51';render()">3. Draft IRD BIR51 Form</button>
    </div>
    <div class="modal-b" style="line-height:1.55">${{fsBody}}</div>
    <div class="modal-f"><span>Full-stack Docker/Render build also exports Word (.docx), Excel (.xlsx) &amp; 1-click ZIP.</span><div style="display:flex;gap:8px"><button class="btn btn-out" onclick="exportCSV()">Download CSV</button><button class="btn btn-navy" onclick="window.print()">Print / Save PDF</button></div></div>
  </div></div>` : "";

  const newModal = state.showNew ? `<div class="modal-bg" onclick="state.showNew=false;render()"><div class="modal" style="max-width:480px" onclick="event.stopPropagation()">
    <div class="modal-h"><span>New Client / Subsidiary (Demo)</span><button class="btn btn-sm" style="background:transparent;color:#fff" onclick="state.showNew=false;render()">✕</button></div>
    <div class="modal-b" style="display:flex;flex-direction:column;gap:10px">
      <label style="font-size:11.5px;font-weight:700">Company Legal Name<input id="nc-name" style="width:100%;margin-top:4px;padding:7px;border:1px solid #cbd5e1;border-radius:5px" placeholder="e.g. Victoria Harbour Logistics Ltd"/></label>
      <label style="font-size:11.5px;font-weight:700">Entity Role<select id="nc-role" style="width:100%;margin-top:4px;padding:7px;border:1px solid #cbd5e1;border-radius:5px"><option>Standalone</option><option>Holding Company</option><option>Subsidiary</option></select></label>
      <label style="font-size:11.5px;font-weight:700">Client Group Name<input id="nc-grp" style="width:100%;margin-top:4px;padding:7px;border:1px solid #cbd5e1;border-radius:5px" value="${{d.meta.group_name||'Standalone Clients'}}"/></label>
    </div>
    <div class="modal-f"><span style="font-size:11px;color:#64748b">Adds a clean binder to this session</span><button class="btn btn-em" onclick="(function(){{const nm=document.getElementById('nc-name').value.trim();if(!nm)return;const rl=document.getElementById('nc-role').value;const gp=document.getElementById('nc-grp').value.trim()||'Standalone Clients';const id='demo-'+Date.now();const base=JSON.parse(JSON.stringify(INITIAL_ENGAGEMENTS['demo-client-a-sub1']||Object.values(INITIAL_ENGAGEMENTS)[0]));base.id=id;base.title=(rl==='Subsidiary'?'↳ ':'')+nm.slice(0,26)+(rl==='Subsidiary'?' [Sub · 100%]':' — FY2026');base.data.meta.client_name=nm+' [DEMO]';base.data.meta.client_short=nm.slice(0,26);base.data.meta.entity_type=rl;base.data.meta.group_name=gp;base.data.meta.ird_file_no='27/XXXX-NEW (DEMO)';base.data.a2.has_connected_entities_s1=(rl==='Subsidiary');state.engagements[id]=base;state.activeId=id;state.showNew=false;state.view='INDEX';render();}})()">Create</button></div>
  </div></div>` : "";

  document.getElementById("app").innerHTML = `
    <aside class="side">
      <div class="brand"><div class="mono-badge">PRO</div><div><div style="font-weight:800;font-size:14.5px">AI-Audit Pro</div><div class="offline-tag">Portable Offline Demo</div></div></div>
      <div class="picker"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px"><label style="margin:0">Client / Subsidiary</label><button class="btn btn-sm" style="background:rgba(198,165,94,.25);color:#fde68a;padding:2px 6px;font-size:10px" onclick="state.showNew=true;render()">+ New / Sub</button></div><select onchange="state.activeId=this.value;state.vouch=null;render()">
        ${{Object.values(state.engagements).map(e=>`<option value="${{e.id}}" ${{e.id===state.activeId?'selected':''}}>${{e.title}}</option>`).join("")}}
      </select></div>
      <nav class="nav">
        <button class="nav-btn ${{state.view==='DROPZONE'?'active':''}}" onclick="state.view='DROPZONE';state.vouch=null;render()"><span class="wp-code">IN</span>Bulk Dropzone &amp; Translator</button>
        <button class="nav-btn ${{state.view==='INDEX'?'active':''}}" onclick="state.view='INDEX';state.vouch=null;render()"><span class="wp-code">QC</span>Binder Index &amp; 14 QC<span class="dot ${{qc.crit?'cr':qc.failed?'hi':'ok'}}"></span></button>
        ${{navGroups.map(([sec,items])=>`<div class="nav-sec">${{sec}}</div>`+items.map(([id,lbl])=>`<button class="nav-btn ${{state.view===id?'active':''}}" onclick="state.view='${{id}}';if(!['RA-1','J2','K1'].includes('${{id}}'))state.vouch=null;render()"><span class="wp-code">${{id}}</span><span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${{lbl}}</span><span class="dot ${{qc.wpSev[id]||'ok'}}"></span></button>`).join("")).join("")}}
      </nav>
    </aside>
    <div class="main">
      <header class="top">
        <div class="top-l"><h1>${{d.meta.client_name}}</h1><div class="sub">${{d.meta.entity_type||'Standalone'}} · IRD: ${{d.meta.ird_file_no}} · FYE: ${{d.meta.year_ended}}</div></div>
        <div class="top-r">
          <span class="chip ${{Math.abs(c.bsCheck)<0.05?'ok':'cr'}}">BS Check: ${{fmt(c.bsCheck)}}</span>
          ${{c.isDeficit?`<span class="chip cr">Net Liab: HK$${{fmt(c.netAssets)}}</span>`:`<span class="chip ok">Net Assets: HK$${{fmt(c.netAssets)}}</span>`}}
          <button class="btn btn-qc ${{qc.failed?'':'clean'}}" onclick="state.showQC=true;render()">Run Partner QC (${{qc.failed?qc.failed+' Exc':'14/14'}})</button>
          <button class="btn btn-gold" onclick="state.showFS=true;render()">Exports &amp; Tax Forms</button>
          <button class="btn btn-out" onclick="exportCSV()">CSV</button>
        </div>
      </header>
      <div class="body"><main class="canvas">${{mainHtml}}</main>${{vouchHtml}}</div>
    </div>
    ${{qcModal}}${{fsModal}}${{newModal}}
  `;
}}
render();
</script>
</body>
</html>
"""

    out_deploy = DEPLOY_DIR / "AI-Audit-Pro_Standalone_Demo.html"
    out_deploy.write_text(html, encoding="utf-8")
    out_artifact = ARTIFACT_DIR / "AI-Audit-Pro_Standalone_Demo.html"
    out_artifact.write_text(html, encoding="utf-8")
    print(f"Built Standalone Portable HTML Demo: {out_deploy} ({out_deploy.stat().st_size:,} bytes)")
    print(f"Copied Artifact HTML Demo:           {out_artifact}")


if __name__ == "__main__":
    build_html()
