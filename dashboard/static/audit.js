// Audit page: shows what toe-data holds. Read-only; nothing here scores or changes a value.
"use strict";
const esc = (s) => s === null || s === undefined ? "" : String(s).replace(/[&<>"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]));
const fz = (z) => z === null || z === undefined ? "—" : (z >= 0 ? "+" : "") + Number(z).toFixed(3);
const fv = (v) => v === null || v === undefined ? "—" : (typeof v === "number" ? Number(v.toPrecision(6)).toString() : esc(v));
function table(head, rows, cls) {
  return `<table${cls ? ` class="${cls}"` : ""}><thead><tr>${head.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
}
function badge(n) { return `<span class="badge" data-count="${n}">${n}</span>`; }
function setCount(id, n) { document.getElementById(id).dataset.count = n; }

function renderCounts(d) {
  const st = d.counts.stages || {};
  const t = d.counts.tables;
  const kv = (o) => Object.entries(o || {}).map(([k, v]) => `<div class="kv"><span>${esc(k)}</span><b>${typeof v === "object" ? esc(JSON.stringify(v)) : esc(v)}</b></div>`).join("");
  const repos = d.counts.records_by_repo;
  const nrec = Object.values(repos).reduce((a, b) => a + b, 0);
  document.getElementById("counts").innerHTML = `<h2>Record counts ${badge(nrec)}</h2>
    <div class="grid">
      <div class="card"><h3>Records by repo</h3>${kv(repos)}</div>
      <div class="card"><h3>Sources</h3>${kv(st.sources)}</div>
      <div class="card"><h3>Records</h3>${kv({active: st.records && st.records.active, discarded_records: st.records && st.records.discarded_records, replaced_ledger_prints: st.records && st.records.replaced_ledger_prints, replaced_pdg_particle_rows: st.records && st.records.replaced_pdg_particle_rows})}</div>
      <div class="card"><h3>Links / cross-reference</h3>${kv(st.links && st.links.xref_classes)}</div>
      <div class="card"><h3>Predictions</h3>${kv(st.predictions && st.predictions.store && st.predictions.store.compares_to)}${kv({v_score_rows: st.predictions && st.predictions.ledger_prediction_rows})}${kv(st.predictions && st.predictions.v_score_bars)}</div>
      <div class="card"><h3>toe.sqlite tables (${Object.keys(t).length})</h3>${kv(t)}</div>
    </div>`;
  setCount("counts", nrec);
}

function renderMapping(d) {
  const rows = d.label_mapping.map((r) => `<tr data-row="${r.row}"><td class="num">${r.row}</td><td>${esc(r.scope)}</td><td>${esc((r.source_ids || []).join(", ") || "any")}</td><td>${esc(r.label)}</td><td>${esc(JSON.stringify(r.when || {}))}</td><td><b>${esc(r.pgi_label)}</b></td><td>${esc(r.decision)}</td><td>${esc(r.approved)}</td></tr>`);
  document.getElementById("mapping").innerHTML = `<h2>Uncertainty-label mapping ${badge(rows.length)}</h2>
    <p class="muted">data/label_mapping.jsonl. Source label → PGI label. Changes need Damian's approval.</p>
    ${table(["row", "scope", "sources", "source label", "when", "PGI label", "decision", "approved"], rows)}`;
  setCount("mapping", rows.length);
}

function renderConflicts(d) {
  const groups = d.side_by_side.map((g) => `<div class="card" data-key="${esc(g.key)}"><h3>${esc(g.key)} <span class="muted">— values differ</span></h3><p class="muted">${esc(g.basis)}</p>
    ${table(["member", "printed value", "uncertainty", "unit", "label", "where"], g.members.map((m) => `<tr><td>${esc(m.who)}</td><td><b>${esc(m.value_text)}</b></td><td>${esc(m.unc)}</td><td>${esc(m.unit)}</td><td>${esc(m.label)}</td><td class="muted">${esc(m.where)}</td></tr>`))}</div>`);
  const conf = d.conflicts.map((c) => `<tr><td>${esc(c.id)}</td><td>${esc(c.title)}</td><td class="muted">${esc(c.file)}</td></tr>`);
  document.getElementById("conflicts").innerHTML = `<h2>Conflicts, side by side ${badge(groups.length)}</h2>
    <p class="muted">Cross-reference keys whose linked prints differ. Kept side by side; nothing is averaged or resolved.</p>${groups.join("")}
    <h3>Recorded conflicts (data/conflicts) ${badge(conf.length)}</h3>${table(["id", "title", "file"], conf)}`;
  setCount("conflicts", groups.length);
}

function renderDiscards(d) {
  const layers = {};
  d.discards.forEach((x) => { layers[x.layer] = (layers[x.layer] || 0) + 1; });
  const rows = d.discards.map((x) => `<tr data-layer="${esc(x.layer)}"><td>${esc(x.id)}</td><td>${esc(x.layer)}</td><td>${esc(x.group)}</td><td><b>${esc(x.value_text)}</b></td><td>${esc(x.source)}</td><td>${esc(typeof x.kept_instead === "object" ? JSON.stringify(x.kept_instead) : x.kept_instead)}</td><td class="muted">${esc(x.reason)}</td></tr>`);
  document.getElementById("discards").innerHTML = `<h2>Discard log ${badge(rows.length)}</h2>
    <p class="muted">reports/discarded.jsonl — ${Object.entries(layers).map(([k, v]) => `${esc(k)} ${v}`).join(", ")}. Superseded editions and mismatches, with what was kept instead.</p>
    ${table(["id", "layer", "group", "discarded print", "source as recorded", "kept instead", "reason"], rows)}`;
  setCount("discards", rows.length);
}

function renderResiduals(d) {
  const r = d.residuals || {};
  const eng = (r.engine || []).slice().sort((a, b) => Math.abs((b.z_new ?? 0) - (b.z_old ?? 0)) - Math.abs((a.z_new ?? 0) - (a.z_old ?? 0)));
  const erows = eng.map((e) => {
    const moved = e.z_old !== null && e.z_new !== null && Math.abs(e.z_new - e.z_old) > 5e-4;
    const flip = e.bar_old !== e.bar_new;
    return `<tr class="${moved ? "moved" : ""}${flip ? " flip" : ""}" data-obs="${esc(e.observable_id)}"><td>${esc(e.observable_id)}</td><td>${esc(e.variant)}</td><td class="num">${fv(e.predicted)}</td><td>${esc(e.measured_old)}</td><td>${esc(e.measured_new)}</td><td class="num z">${fz(e.z_old)}</td><td class="num z">${fz(e.z_new)}</td><td><span class="${e.bar_old}">${esc(e.bar_old)}</span> → <span class="${e.bar_new}">${esc(e.bar_new)}</span></td></tr>`;
  });
  const lrows = (r.ledger_predictions || []).map((e) => `<tr class="${e.bar_old !== e.bar_new ? "flip" : ""}"><td>${esc(e.prediction_id)}</td><td>${esc(e.observable_id)}</td><td class="num">${fv(e.predicted)}</td><td>${esc(e.measured_old)}</td><td>${esc(e.measured_new)}</td><td class="num z">${fz(e.z_old)}</td><td class="num z">${fz(e.z_new)}</td><td>${esc(e.bar_old)} → ${esc(e.bar_new)}</td></tr>`);
  const srows = (r.store_predictions || []).filter((e) => e.z_new !== null || e.moved_target).map((e) => `<tr><td>${esc(e.prediction_id)}</td><td class="num">${fv(e.predicted)}</td><td>${esc(e.compares_to_old)} → ${esc(e.compares_to_new)}</td><td>${esc(e.measured_old)} → ${esc(e.measured_new)}</td><td class="num z">${fz(e.z_old)}</td><td class="num z">${fz(e.z_new)}</td><td>${esc(e.bar_old)} → ${esc(e.bar_new)}</td></tr>`);
  const nmoved = eng.filter((e) => e.z_old !== null && e.z_new !== null && Math.abs(e.z_new - e.z_old) > 5e-4).length;
  const lith = (r.failures || []).map((f) => `<tr data-failure="${esc(f.id)}"><td>${esc(f.id)}</td><td>${esc(f.observable_id || "")}</td><td>${esc(f.kind)}</td><td class="num">${fv(f.old)}</td><td class="num">${fv(f.new)}</td><td class="muted">${esc(f.text_new)}</td></tr>`);
  document.getElementById("residuals").innerHTML = `<h2>Residuals, old (${esc(r.old_ref)}) vs new ${badge(eng.length)} <span class="muted">moved: <b id="moved-count">${nmoved}</b></span></h2>
    <p class="muted">Reporting only (reports/residuals.md). z = (predicted − center)/σ on the prediction's side, rules.py rule 4. Rows that changed bar are highlighted. No prediction, tolerance or gate is changed here.</p>
    <h3>Engine leaves (lean_more replay on the pinned engine)</h3>${table(["observable", "variant", "predicted", "measured old", "measured new", "z old", "z new", "bar"], erows)}
    ${lith.length ? `<h3>Ledger failure residuals</h3>${table(["failure", "observable", "kind", "old", "new", "text"], lith)}` : ""}
    <h3>Ledger prediction table (v_score) ${badge(lrows.length)}</h3>${table(["prediction", "observable", "predicted", "measured old", "measured new", "z old", "z new", "bar"], lrows)}
    <h3>Predictions store, targets moved by the sift ${badge(srows.length)}</h3>${table(["prediction", "predicted", "compares_to old → new", "value old → new", "z old", "z new", "bar"], srows)}`;
  setCount("residuals", eng.length);
}

function renderTrace(d) {
  const t = d.trace || {};
  const rows = (t.issues || []).map((i) => `<tr class="issue-${esc(i.severity)}"><td>${esc(i.stage)}</td><td>${esc(i.severity)}</td><td>${esc(i.what)}</td><td class="muted">${esc(i.fix)}</td></tr>`);
  document.getElementById("trace").innerHTML = `<h2>System trace ${badge(rows.length)} <span class="muted">open items</span></h2>
    ${table(["stage", "kind", "what", "what to do"], rows)}
    <h3>reports/system_trace.md</h3><pre>${esc(t.markdown)}</pre>`;
  setCount("trace", rows.length);
}

function show() {
  const id = (location.hash || "#counts").slice(1);
  if (id === "all") { document.body.classList.add("all"); return; }
  document.querySelectorAll("section").forEach((s) => s.classList.toggle("on", s.id === id));
  document.querySelectorAll("#tabs a").forEach((a) => a.classList.toggle("on", a.getAttribute("href") === "#" + id));
}

async function load() {
  let d = null;
  for (const url of ["api/audit", "audit.json"]) {
    try { const r = await fetch(url, {cache: "no-store"}); if (r.ok) { d = await r.json(); break; } } catch (e) { /* try the next */ }
  }
  if (!d) { document.getElementById("head").textContent = "Could not read the audit payload."; return; }
  document.getElementById("head").textContent = `toe-data ${d.head || ""}`;
  [renderCounts, renderMapping, renderConflicts, renderDiscards, renderResiduals, renderTrace].forEach((f) => f(d));
  document.body.dataset.ready = "1";
  show();
}
window.addEventListener("hashchange", show);
load();
