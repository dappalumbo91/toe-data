"use strict";

const state = {
  board: null,
  galaxies: null,
  curve: null,
  mode: "dials",
  filter: "all",
  selected: null,
  galaxy: null,
  playhead: 0,
  playing: true,
  orbit: true,
  yaw: 0.62,
  pitch: 0.48,
  dist: 34,
  walking: false,
  look: [8, 0.2, 10],
  shape: null,
  pull: false,
  particles: null,
  track: null,
  shapeScale: null,
  flyText: "",
};

// The outside leaves of lean_more.py. V_cd moved inside (Damian, Dec 9, 2026); Delta m^2_3l moved inside under the
// Delta m^2_32 reading (Damian, Dec 9, 2026); D/H is stored and flagged outside.
const WALK = [
  ["H0", "planck_2018_lcdm"],
  ["H0", "h0dn_2026_local"],
  ["Vud", "pdg_2026_magnitude"],
  ["sin2_23", "with_SK_NO"],
  ["D_H", "pdg_2026_recommended"],
];

const view = document.getElementById("view");
const gl = view.getContext("webgl", { antialias: true, alpha: false });
if (!gl) {
  document.getElementById("hint").textContent = "This browser has no WebGL context.";
}

const program = gl && makeProgram(gl);
const loc = program && {
  mvp: gl.getUniformLocation(program, "uMVP"),
  alpha: gl.getUniformLocation(program, "uAlpha"),
};
let lines = null;
let tris = null;
let bodies = null;
let placed = [];
let dragging = false;
let fittedFor = "";

function esc(value) {
  return String(value ?? "").replace(/[&<>"]/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
  }[ch]));
}

function keyOf(dial) {
  return `${dial.observable_id}|${dial.variant || ""}`;
}

function fmt(value) {
  if (value == null || Number.isNaN(value)) return "—";
  const abs = Math.abs(value);
  if (abs !== 0 && (abs >= 1e5 || abs < 1e-3)) return value.toExponential(4);
  return value.toPrecision(6);
}

function statusWord(status) {
  if (status === "inside") return "Inside the bar";
  if (status === "replay_outside") return "Outside. Not stored";
  if (status === "outside") return "Outside the bar";
  return "No leaf stored";
}

async function load() {
  const [board, galaxies, shape] = await Promise.all([
    fetch("/api/board").then((res) => res.json()),
    fetch("/api/galaxies").then((res) => res.json()),
    fetch("/api/shape").then((res) => res.json()),
  ]);
  state.board = board;
  state.galaxies = galaxies;
  state.shape = shape;
  state.galaxy = galaxies.suggested;
  const pin = (board.run.pin || "").slice(0, 12);
  document.getElementById("run").textContent = `${board.run.name} · ${pin}`;
  const misses = board.dials.filter((dial) => dial.status === "replay_outside").length;
  const inside = board.dials.filter((dial) => dial.status === "inside").length;
  document.getElementById("counts").textContent =
    `${inside} stored inside · ${misses} recomputed misses · held-out ${board.held_out}`;
  applyHash();
  if (!state.selected) {
    const first = board.dials.find((dial) => dial.observable_id === "alpha") || board.dials[0];
    state.selected = keyOf(first);
  }
  renderFaces();
  renderList();
  renderDetail();
  if (state.mode === "galaxy" || state.mode === "shape") await loadGalaxy(state.galaxy);
  rebuild();
}

function applyHash() {
  const raw = location.hash.replace(/^#/, "");
  if (!raw) return;
  const [mode, id, variant] = raw.split("/");
  if (mode === "galaxy" || mode === "shape") {
    state.mode = mode;
    if (id) state.galaxy = decodeURIComponent(id);
    syncModeButtons();
    return;
  }
  if (mode === "dial" && id) {
    state.mode = "dials";
    state.selected = `${id}|${variant || ""}`;
    syncModeButtons();
  }
}

function setHash() {
  if ((state.mode === "galaxy" || state.mode === "shape") && state.galaxy) {
    history.replaceState(null, "", `#${state.mode}/${encodeURIComponent(state.galaxy)}`);
    return;
  }
  if (state.selected) {
    const [id, variant] = state.selected.split("|");
    history.replaceState(null, "", `#dial/${id}/${variant || ""}`);
  }
}

function visibleDials() {
  return state.board.dials.filter((dial) => {
    if (state.filter === "inside") return dial.status === "inside";
    if (state.filter === "miss") return dial.status === "replay_outside" || dial.status === "outside";
    if (state.filter === "open") return dial.status === "unscored";
    return true;
  });
}

function renderFaces() {
  const host = document.getElementById("faces");
  const faces = state.board.faces.filter((face) => face.kind === "face");
  host.innerHTML = `<div class="face-row">${faces.map((face) => {
    const dial = state.board.dials.find((item) =>
      item.observable_id === face.observable_id && (item.variant || "") === (face.variant || ""));
    const status = dial ? dial.status : "unscored";
    const label = faceLabel(face);
    return `<button type="button" class="face" data-face="${esc(face.id)}">
      <i class="dot ${esc(status)}"></i> ${esc(label)}
    </button>`;
  }).join("")}</div>`;
  host.querySelectorAll("[data-face]").forEach((button) => {
    button.addEventListener("click", () => openFace(button.dataset.face));
  });
}

function faceLabel(face) {
  const names = {
    "face-h0-planck": "H0 Planck",
    "face-h0-local": "H0 local",
    "face-lithium": "lithium",
    "face-sparc": "SPARC",
    "face-goroff": "209/2880",
  };
  return names[face.id] || face.observable_id || face.failure_id;
}

function openFace(id) {
  const face = state.board.faces.find((item) => item.id === id);
  if (!face) return;
  if (face.id === "face-sparc") {
    setMode("galaxy");
    return;
  }
  if (face.observable_id) {
    setMode("dials");
    const dial = state.board.dials.find((item) =>
      item.observable_id === face.observable_id && (item.variant || "") === (face.variant || ""));
    if (dial) selectKey(keyOf(dial));
    return;
  }
  state.selected = `face|${face.id}`;
  state.mode = "dials";
  syncModeButtons();
  renderList();
  renderDetail();
  setHash();
}

function renderList() {
  const host = document.getElementById("list");
  if (state.mode === "galaxy" || state.mode === "shape") {
    const rows = state.galaxies.galaxies;
    const title = state.mode === "shape"
      ? "Science sample · the bowl is this galaxy's missing speed"
      : "Science sample · outermost ratio V_bar / V_obs";
    host.innerHTML = `<div class="domain">${title}</div>` +
      rows.map((row) => `<button type="button" class="item${row.galaxy === state.galaxy ? " on" : ""}" data-galaxy="${esc(row.galaxy)}">
        <i class="dot miss"></i><span>${esc(row.galaxy)}</span><em>${row.ratio.toFixed(2)}</em>
      </button>`).join("");
    host.querySelectorAll("[data-galaxy]").forEach((button) => {
      button.addEventListener("click", () => loadGalaxy(button.dataset.galaxy));
    });
    return;
  }
  const groups = new Map();
  for (const dial of visibleDials()) {
    if (!groups.has(dial.domain_id)) groups.set(dial.domain_id, []);
    groups.get(dial.domain_id).push(dial);
  }
  let html = "";
  for (const domain of state.board.domains) {
    const rows = groups.get(domain.id) || [];
    if (!rows.length) continue;
    html += `<div class="domain">${esc(domain.name)}</div>`;
    for (const dial of rows) {
      const z = dial.z == null ? "" : (dial.z >= 0 ? "+" : "") + dial.z.toFixed(2);
      html += `<button type="button" class="item${keyOf(dial) === state.selected ? " on" : ""}" data-key="${esc(keyOf(dial))}">
        <i class="dot ${esc(dial.status)}"></i>
        <span>${esc(dial.symbol || dial.observable_id)}${dial.variant ? ` · ${esc(dial.variant)}` : ""}</span>
        <em>${esc(z)}</em>
      </button>`;
    }
  }
  host.innerHTML = html;
  host.querySelectorAll("[data-key]").forEach((button) => {
    button.addEventListener("click", () => selectKey(button.dataset.key));
  });
}

function selectKey(key) {
  state.selected = key;
  state.mode = "dials";
  syncModeButtons();
  renderList();
  renderDetail();
  rebuild();
  setHash();
}

async function loadGalaxy(name) {
  if (state.mode !== "shape") state.mode = "galaxy";
  state.galaxy = name;
  state.playhead = 0;
  syncModeButtons();
  const payload = await fetch(`/api/galaxy?name=${encodeURIComponent(name)}`).then((res) => res.json());
  state.curve = payload;
  if (state.mode === "shape") resetParticles();
  renderList();
  renderDetail();
  rebuild();
  setHash();
}

function selectedDial() {
  return state.board.dials.find((dial) => keyOf(dial) === state.selected) || null;
}

function renderDetail() {
  const host = document.getElementById("detail");
  if (state.mode === "galaxy") {
    host.innerHTML = galaxyDetail();
    paintChart();
    return;
  }
  if (state.mode === "shape") {
    host.innerHTML = shapeDetail();
    bindShape();
    paintChart();
    return;
  }
  const face = state.selected && state.selected.startsWith("face|")
    ? state.board.faces.find((item) => item.id === state.selected.slice(5))
    : null;
  const dial = selectedDial();
  if (!dial && face) {
    host.innerHTML = faceDetail(face);
    return;
  }
  if (!dial) {
    host.innerHTML = `<p class="muted">Select a dial.</p>`;
    return;
  }
  host.innerHTML = dialDetail(dial);
  paintChart();
}

function faceDetail(face) {
  return `<h2>${esc(face.failure_id || face.id)}</h2>
    <p>${esc(face.statement)}</p>
    <p class="nums">${esc(face.degree_text || "")}</p>
    <h3>Would pass if</h3>
    <p>${esc(face.would_pass_if || "")}</p>
    <h3>Formula on the failure row</h3>
    <div class="expr">${esc(face.formula || "")}</div>`;
}

function dialDetail(dial) {
  const stored = dial.stored ? "Stored leaf" : (dial.predicted == null ? "Nothing stored" : "Recomputed on the pinned engine. Not a prediction row.");
  const z = dial.z == null ? "—" : ((dial.z >= 0 ? "+" : "") + dial.z.toFixed(4));
  const face = state.board.faces.find((item) =>
    item.kind === "face" && item.observable_id === dial.observable_id && (item.variant || "") === (dial.variant || ""));
  return `<h2>${esc(dial.symbol || dial.name)}</h2>
    <p>${esc(dial.name)}</p>
    <p><span class="pill ${esc(dial.status)}">${esc(statusWord(dial.status))}</span></p>
    <p class="nums">Measured ${esc(dial.value_text)} ${esc(dial.unit || "")}</p>
    <p class="nums">Center ${fmt(dial.value_real)} · +${fmt(dial.unc_plus)} / −${fmt(dial.unc_minus)}</p>
    <p class="nums">${esc(stored)}${dial.predicted == null ? "" : ` · ${fmt(dial.predicted)} · z = ${z}`}</p>
    ${dial.limit_kind ? `<p>Limit: ${esc(dial.limit_kind)}. No z is drawn.</p>` : ""}
    <canvas id="chart" width="680" height="320"></canvas>
    <h3>Expression</h3>
    <div class="expr">${esc(dial.stored_expression || "No expression is stored for this bar.")}</div>
    ${dial.hypothesis_name ? `<h3>${esc(dial.hypothesis_name)}</h3>
      <p><strong>Dropped.</strong> ${esc(dial.assumption_dropped)}</p>
      <p><strong>Used.</strong> ${esc(dial.assumption_used)}</p>
      <div class="notes">${esc(dial.hypothesis_notes || "")}</div>` : ""}
    ${face ? `<h3>Score-card face</h3><p>${esc(face.statement)}</p>` : ""}`;
}

function galaxyDetail() {
  const curve = state.curve;
  if (!curve) return `<p class="muted">Loading the curve…</p>`;
  const meta = curve.galaxy;
  const failure = state.galaxies.failure;
  const point = curve.points[state.playhead] || curve.points[0];
  const ups = curve.points[0] || {};
  return `<h2>${esc(meta.galaxy)}</h2>
    <p class="nums">Distance ${fmt(meta.distance_mpc)} Mpc · inclination ${fmt(meta.inclination_deg)}° · quality ${esc(meta.quality)} · method ${esc(meta.distance_method)}</p>
    <p>Υ_disk = ${fmt(ups.upsilon_disk)} · Υ_bul = ${fmt(ups.upsilon_bulge)}. The disk is the stored curve, spun so the gap can be watched. No halo is fit.</p>
    ${phiNote()}
    <p class="nums" id="play-readout">${pointReadout(point)}</p>
    <canvas id="chart" width="680" height="360"></canvas>
    <h3>Outermost fraction on the failure row</h3>
    <p class="nums">${fmt(failure.degree_value)} ${esc(failure.degree_unit || "")}</p>
    <div class="notes">${esc(failure.formula || "")}</div>
    <h3>Would pass if</h3>
    <p>${esc(failure.would_pass_if || "")}</p>`;
}

function pointReadout(point) {
  if (!point) return "";
  const gap = point.v_bar == null ? "no V_bar" : `V_obs − V_bar = ${fmt(point.v_obs - point.v_bar)}`;
  const phase = point.v_phi == null ? "" : ` · V_phase ${fmt(point.v_phi)}`;
  return `r = ${fmt(point.radius_kpc)} kpc · V_obs ${fmt(point.v_obs)} ± ${fmt(point.v_obs_err)} · V_gas ${fmt(point.v_gas)} · V_disk ${fmt(point.v_disk)} · V_bul ${fmt(point.v_bulge)} · V_bar ${fmt(point.v_bar)}${phase} · ${gap}${point.shortfall ? " · short of the error" : ""}${point.outermost ? " · outermost" : ""}`;
}

function phiNote() {
  const test = state.shape && state.shape.phi_test;
  if (!test) return "";
  const held = test.test;
  return `<p>The blue curve is one phase response, Φ(g_bar), with its three numbers fixed on the even half of the galaxy names. On the odd half, the outermost points land inside the tabulated error on ${held.outer_inside} of ${held.outer_n}. ${held.outer_short} stay short and ${held.outer_over} run too fast. Median |z| is ${held.median_abs_z.toFixed(2)}. That check does not pass, and the curve is not a stored prediction.</p>`;
}

function shapeDetail() {
  const curve = state.curve;
  if (!curve) return `<p class="muted">Loading the curve…</p>`;
  const meta = curve.galaxy;
  const statements = (state.shape && state.shape.statements) || [];
  const pullLabel = state.pull ? "Missing pull on" : "Baryons only";
  return `<h2>${esc(meta.galaxy)}</h2>
    <p>The bowl is the quadrature remainder sqrt(max(V_obs² − V_bar², 0)). Its height is that missing speed. The ticks point inward. Their length is the missing acceleration (V_obs² − V_bar²)/r. The faint rings in the plane are the baryon disk. Particles start on the measured radii at V_obs.</p>
    <p>
      <button type="button" id="pull" class="${state.pull ? "on" : ""}">${esc(pullLabel)}</button>
      <button type="button" id="reset-orbits">Reset orbits</button>
    </p>
    <p class="nums" id="fly-note"></p>
    ${phiNote()}
    <canvas id="chart" width="680" height="360"></canvas>
    ${statements.map((line) => `<p>${esc(line)}</p>`).join("")}`;
}

function bindShape() {
  const pull = document.getElementById("pull");
  const reset = document.getElementById("reset-orbits");
  if (pull) {
    pull.addEventListener("click", () => {
      state.pull = !state.pull;
      state.flyText = "";
      resetParticles();
      renderDetail();
      rebuildParticles();
    });
  }
  if (reset) {
    reset.addEventListener("click", () => {
      state.flyText = "";
      resetParticles();
      rebuildParticles();
      setFlyNote(state.pull
        ? "Orbits reset on the measured curve. The missing pull is g_obs, so a start at V_obs stays. That is the stored curve, restated."
        : "Orbits reset on V_obs. The pull is baryons only. Watch them leave the measured curve.");
    });
  }
}

function trackedPoints() {
  return (state.curve && state.curve.points || []).filter((point) =>
    point.v_obs > 0 && point.radius_kpc > 0 && point.g_bar_dyn != null && point.g_obs_dyn != null);
}

function resetParticles() {
  const points = trackedPoints();
  state.track = points;
  state.particles = [];
  if (!points.length || !state.shape) return;
  const stride = Math.max(1, Math.floor(points.length / 12));
  const chosen = [];
  for (let i = 0; i < points.length; i += stride) chosen.push(points[i]);
  if (chosen[chosen.length - 1] !== points[points.length - 1]) chosen.push(points[points.length - 1]);
  const scale = state.shape.km_s_to_kpc_myr;
  for (const point of chosen) {
    const speed = point.v_obs * scale;
    for (let k = 0; k < 8; k++) {
      state.particles.push({
        r: point.radius_kpc,
        theta: (k / 8) * Math.PI * 2,
        L: point.radius_kpc * speed,
        vr: 0,
        escaped: false,
      });
    }
  }
}

function accelAt(r) {
  const points = state.track || [];
  if (!points.length) return 0;
  const key = state.pull ? "g_obs_dyn" : "g_bar_dyn";
  if (r <= points[0].radius_kpc) return points[0][key];
  const last = points[points.length - 1];
  if (r >= last.radius_kpc) return last[key];
  for (let i = 1; i < points.length; i++) {
    const right = points[i];
    if (r <= right.radius_kpc) {
      const left = points[i - 1];
      const span = right.radius_kpc - left.radius_kpc;
      const t = span > 0 ? (r - left.radius_kpc) / span : 0;
      return left[key] + t * (right[key] - left[key]);
    }
  }
  return last[key];
}

function setFlyNote(text) {
  if (state.flyText === text) return;
  state.flyText = text;
  const note = document.getElementById("fly-note");
  if (note) note.textContent = text;
}

function stepParticles() {
  const points = state.track;
  if (!points || !points.length || !state.particles) return;
  const dt = 1.2;
  const limit = 1.35 * points[points.length - 1].radius_kpc;
  let left = 0;
  for (const body of state.particles) {
    if (body.escaped) {
      left += 1;
      continue;
    }
    const r = Math.max(body.r, 0.3);
    const ar = (body.L * body.L) / (r * r * r) - accelAt(r);
    body.vr += ar * dt;
    body.r += body.vr * dt;
    if (body.r < 0.3) {
      body.r = 0.3;
      body.vr = 0;
    }
    if (body.r > limit) {
      body.escaped = true;
      body.r = limit;
      body.vr = 0;
      left += 1;
    }
    body.theta += (body.L / (body.r * body.r)) * dt;
  }
  if (state.pull) {
    setFlyNote("Missing pull is the measured g_obs. Orbits that started at V_obs stay on the measured curve. That is the stored curve, restated.");
  } else {
    setFlyNote(`${left} of ${state.particles.length} have left the measured curve. Baryons alone do not hold a speed of V_obs.`);
  }
}

function mapRadius(radius) {
  const rMax = state.shapeScale ? state.shapeScale.rMax : 1;
  return (radius / rMax) * 5;
}

function rebuildParticles() {
  if (!gl || !state.particles) return;
  const data = [];
  const color = state.pull ? [0.75, 0.86, 0.9] : [0.86, 0.55, 0.22];
  for (const body of state.particles) {
    const radius = mapRadius(body.r);
    bead(data, [radius * Math.cos(body.theta), 0.08, radius * Math.sin(body.theta)], 0.07, color);
  }
  bodies = upload(gl.TRIANGLES, data, bodies);
}

function paintChart() {
  const canvas = document.getElementById("chart");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#10151c";
  ctx.fillRect(0, 0, w, h);
  if (state.mode === "galaxy" && state.curve) paintGalaxyChart(ctx, w, h);
  else if (state.mode === "shape" && state.shape) paintShapeChart(ctx, w, h);
  else if (selectedDial()) paintDialChart(ctx, w, h, selectedDial());
}

function paintShapeChart(ctx, w, h) {
  const bins = state.shape.gbar_bins || [];
  ctx.fillStyle = "#93a0ae";
  ctx.font = "20px Segoe UI";
  ctx.fillText("Median V_obs² / V_bar² by decade of baryonic acceleration. The line is 1.", 24, 28);
  if (!bins.length) return;
  const maxRatio = Math.max(1.2, ...bins.map((bin) => bin.g_obs_over_g_bar || 0));
  const slot = (w - 80) / bins.length;
  const yOf = (ratio) => h - 40 - (ratio / maxRatio) * (h - 88);
  const floor = yOf(0);
  ctx.strokeStyle = "#d7e2ea";
  ctx.beginPath();
  ctx.moveTo(40, yOf(1));
  ctx.lineTo(w - 16, yOf(1));
  ctx.stroke();
  bins.forEach((bin, index) => {
    const x = 48 + index * slot;
    const top = yOf(bin.g_obs_over_g_bar || 0);
    ctx.fillStyle = "#e07a52";
    ctx.fillRect(x, top, Math.max(8, slot * 0.62), Math.max(1, floor - top));
    ctx.fillStyle = "#93a0ae";
    ctx.font = "16px Segoe UI";
    ctx.fillText(String(bin.lo), x, h - 14);
  });
}

function paintDialChart(ctx, w, h, dial) {
  if (dial.observable_id === "H0") {
    paintHubble(ctx, w, h);
    return;
  }
  if (dial.value_real == null || dial.limit_kind) {
    ctx.fillStyle = "#93a0ae";
    ctx.font = "22px Segoe UI";
    ctx.fillText("This row has no ±1σ center to draw.", 24, h / 2);
    return;
  }
  const pred = dial.predicted;
  const lo = Math.min(dial.value_real - (dial.unc_minus || 0), pred ?? dial.value_real);
  const hi = Math.max(dial.value_real + (dial.unc_plus || 0), pred ?? dial.value_real);
  const pad = (hi - lo) * 0.2 || Math.abs(dial.value_real) * 0.05 || 1;
  const x = (value) => 40 + (value - (lo - pad)) / ((hi + pad) - (lo - pad)) * (w - 80);
  const mid = h / 2;
  ctx.strokeStyle = "#2a3340";
  ctx.beginPath();
  ctx.moveTo(30, mid);
  ctx.lineTo(w - 20, mid);
  ctx.stroke();
  ctx.fillStyle = "#2faf7833";
  const x0 = x(dial.value_real - (dial.unc_minus || 0));
  const x1 = x(dial.value_real + (dial.unc_plus || 0));
  ctx.fillRect(x0, mid - 28, x1 - x0, 56);
  ctx.fillStyle = "#d7e2ea";
  ctx.fillRect(x(dial.value_real) - 1, mid - 36, 2, 72);
  if (pred != null) {
    ctx.fillStyle = dial.status === "inside" ? "#2faf78" : "#d79a3a";
    ctx.beginPath();
    ctx.arc(x(pred), mid, 8, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = "#93a0ae";
  ctx.font = "20px Segoe UI";
  ctx.fillText("Published interval and the leaf, in the measured unit.", 24, 32);
}

function paintHubble(ctx, w, h) {
  const rows = state.board.dials.filter((dial) => dial.observable_id === "H0");
  const seed = rows.find((dial) => dial.predicted != null);
  const values = rows.flatMap((dial) => [dial.value_real - dial.unc_minus, dial.value_real + dial.unc_plus]);
  if (seed) values.push(seed.predicted);
  const lo = Math.min(...values) - 0.6;
  const hi = Math.max(...values) + 0.6;
  const x = (value) => 40 + (value - lo) / (hi - lo) * (w - 80);
  const mid = h / 2;
  ctx.strokeStyle = "#2a3340";
  ctx.beginPath();
  ctx.moveTo(30, mid);
  ctx.lineTo(w - 20, mid);
  ctx.stroke();
  for (const dial of rows) {
    ctx.fillStyle = "#7f8ea333";
    ctx.fillRect(x(dial.value_real - dial.unc_minus), mid - 22, x(dial.value_real + dial.unc_plus) - x(dial.value_real - dial.unc_minus), 44);
    ctx.fillStyle = "#d7e2ea";
    ctx.fillRect(x(dial.value_real) - 1, mid - 30, 2, 60);
  }
  if (seed) {
    ctx.fillStyle = "#d79a3a";
    ctx.beginPath();
    ctx.arc(x(seed.predicted), mid, 8, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = "#93a0ae";
  ctx.font = "20px Segoe UI";
  ctx.fillText("Two Hubble bars, unaveraged. The seed sits between them.", 24, 32);
}

function paintGalaxyChart(ctx, w, h) {
  const points = state.curve.points;
  const rMax = Math.max(...points.map((point) => point.radius_kpc));
  const vMax = Math.max(...points.map((point) => Math.max(point.v_obs + point.v_obs_err, point.v_bar || 0, point.v_phi || 0)));
  const x = (r) => 48 + (r / rMax) * (w - 72);
  const y = (v) => h - 28 - (v / vMax) * (h - 64);
  ctx.strokeStyle = "#8fb4c8";
  ctx.lineWidth = 2;
  ctx.beginPath();
  points.forEach((point, index) => {
    const px = x(point.radius_kpc);
    const py = y(point.v_obs);
    if (index === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  });
  ctx.stroke();
  ctx.strokeStyle = "#d79a3a";
  ctx.beginPath();
  let started = false;
  for (const point of points) {
    if (point.v_bar == null) continue;
    const px = x(point.radius_kpc);
    const py = y(point.v_bar);
    if (!started) { ctx.moveTo(px, py); started = true; }
    else ctx.lineTo(px, py);
  }
  ctx.stroke();
  ctx.strokeStyle = "#6b9ed4";
  ctx.beginPath();
  started = false;
  for (const point of points) {
    if (point.v_phi == null) continue;
    const px = x(point.radius_kpc);
    const py = y(point.v_phi);
    if (!started) { ctx.moveTo(px, py); started = true; }
    else ctx.lineTo(px, py);
  }
  ctx.stroke();
  const cursor = points[state.playhead];
  if (cursor) {
    ctx.strokeStyle = "#e6ebf1";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x(cursor.radius_kpc), 20);
    ctx.lineTo(x(cursor.radius_kpc), h - 20);
    ctx.stroke();
  }
  ctx.fillStyle = "#93a0ae";
  ctx.font = "20px Segoe UI";
  ctx.fillText("V_obs pale · V_bar amber · phase test blue", 24, 28);
}

function setMode(mode) {
  state.mode = mode;
  fittedFor = "";
  state.flyText = "";
  syncModeButtons();
  if ((mode === "galaxy" || mode === "shape") && !state.curve) {
    loadGalaxy(state.galaxy);
    return;
  }
  if (mode === "shape") resetParticles();
  renderList();
  renderDetail();
  rebuild();
  setHash();
}

function syncModeButtons() {
  document.getElementById("mode-dials").classList.toggle("on", state.mode === "dials");
  document.getElementById("mode-galaxy").classList.toggle("on", state.mode === "galaxy");
  document.getElementById("mode-shape").classList.toggle("on", state.mode === "shape");
  document.getElementById("orbit").classList.toggle("on", state.orbit);
  document.getElementById("walk").classList.toggle("on", state.walking);
  const hint = document.getElementById("hint");
  if (state.mode === "shape") {
    hint.textContent = "The bowl is the quadrature remainder. Ticks are the inward missing acceleration. Particles start at V_obs. Baryons alone do not hold them. Turning the missing pull on uses the measured g_obs and they stay. No halo is fit.";
  } else if (state.mode === "galaxy") {
    hint.textContent = "The pale surface is V_obs. The amber surface is V_bar. The blue surface is the phase test Φ(g_bar). That test did not put the held-out galaxies inside the tabulated errors. No halo is fit.";
  } else {
    hint.textContent = "Drag to look. Scroll to zoom. The glass column is the published ±1σ bar, in z. A bead above or below that glass is outside the bar.";
  }
}

document.getElementById("mode-dials").addEventListener("click", () => setMode("dials"));
document.getElementById("mode-galaxy").addEventListener("click", () => setMode("galaxy"));
document.getElementById("mode-shape").addEventListener("click", () => setMode("shape"));
document.getElementById("orbit").addEventListener("click", () => {
  state.orbit = !state.orbit;
  syncModeButtons();
});
document.getElementById("walk").addEventListener("click", () => {
  state.walking = !state.walking;
  state.walkAt = performance.now();
  state.walkIndex = 0;
  syncModeButtons();
  if (state.walking) selectKey(keyOf(findDial(WALK[0][0], WALK[0][1])));
});
document.querySelectorAll("[data-filter]").forEach((button) => {
  button.addEventListener("click", () => {
    state.filter = button.dataset.filter;
    fittedFor = "";
    document.querySelectorAll("[data-filter]").forEach((item) => item.classList.toggle("on", item === button));
    if (state.mode === "dials") {
      renderList();
      rebuild();
    }
  });
});

function findDial(id, variant) {
  return state.board.dials.find((dial) => dial.observable_id === id && dial.variant === variant);
}

function layoutDials(dials) {
  const groups = new Map();
  for (const dial of dials) {
    if (!groups.has(dial.domain_id)) groups.set(dial.domain_id, []);
    groups.get(dial.domain_id).push(dial);
  }
  const out = [];
  let lane = 0;
  for (const domain of state.board.domains) {
    const rows = groups.get(domain.id) || [];
    rows.forEach((dial, index) => {
      out.push({
        dial,
        x: (index % 12) * 1.7,
        z: lane * 8 + Math.floor(index / 12) * 3.6,
      });
    });
    if (rows.length) lane += 1;
  }
  return out;
}

function pushLine(data, a, b, color) {
  data.push(a[0], a[1], a[2], color[0], color[1], color[2], b[0], b[1], b[2], color[0], color[1], color[2]);
}

function box(data, x, z, y0, y1, sx, color) {
  const s = sx;
  const c = [
    [x - s, y0, z - s], [x + s, y0, z - s], [x + s, y0, z + s], [x - s, y0, z + s],
    [x - s, y1, z - s], [x + s, y1, z - s], [x + s, y1, z + s], [x - s, y1, z + s],
  ];
  const edges = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (const [i, j] of edges) pushLine(data, c[i], c[j], color);
}

function bead(data, center, radius, color) {
  const stacks = 3;
  const slices = 5;
  for (let i = 0; i < stacks; i++) {
    const v0 = (i / stacks) * Math.PI;
    const v1 = ((i + 1) / stacks) * Math.PI;
    for (let j = 0; j < slices; j++) {
      const u0 = (j / slices) * Math.PI * 2;
      const u1 = ((j + 1) / slices) * Math.PI * 2;
      const at = (v, u) => [
        center[0] + radius * Math.sin(v) * Math.cos(u),
        center[1] + radius * Math.cos(v),
        center[2] + radius * Math.sin(v) * Math.sin(u),
      ];
      const a = at(v0, u0);
      const b = at(v1, u0);
      const d = at(v0, u1);
      const e = at(v1, u1);
      data.push(...a, ...color, ...b, ...color, ...e, ...color, ...a, ...color, ...e, ...color, ...d, ...color);
    }
  }
}

function sphere(data, center, radius, color) {
  const stacks = 7;
  const slices = 10;
  for (let i = 0; i < stacks; i++) {
    const v0 = (i / stacks) * Math.PI;
    const v1 = ((i + 1) / stacks) * Math.PI;
    for (let j = 0; j < slices; j++) {
      const u0 = (j / slices) * Math.PI * 2;
      const u1 = ((j + 1) / slices) * Math.PI * 2;
      const at = (v, u) => [
        center[0] + radius * Math.sin(v) * Math.cos(u),
        center[1] + radius * Math.cos(v),
        center[2] + radius * Math.sin(v) * Math.sin(u),
      ];
      const a = at(v0, u0);
      const b = at(v1, u0);
      const d = at(v0, u1);
      const e = at(v1, u1);
      data.push(...a, ...color, ...b, ...color, ...e, ...color, ...a, ...color, ...e, ...color, ...d, ...color);
    }
  }
}

function colorFor(status) {
  if (status === "inside") return [0.18, 0.69, 0.47];
  if (status === "replay_outside" || status === "outside") return [0.84, 0.60, 0.22];
  return [0.45, 0.50, 0.56];
}

function rebuild() {
  if (!gl) return;
  const lineData = [];
  const triData = [];
  if (state.mode === "galaxy" && state.curve) buildGalaxy(lineData);
  else if (state.mode === "shape" && state.curve) buildShape(lineData);
  else buildDials(lineData, triData);
  lines = upload(gl.LINES, lineData, lines);
  tris = upload(gl.TRIANGLES, triData, tris);
  if (state.mode === "shape") rebuildParticles();
}

function buildShape(lineData) {
  const points = state.track && state.track.length ? state.track : trackedPoints();
  if (!points.length) return;
  const rMax = Math.max(...points.map((point) => point.radius_kpc), 1);
  const vMax = Math.max(...points.map((point) => point.v_miss || 0), 1);
  const gMax = Math.max(...points.map((point) => Math.max(point.g_miss || 0, 0)), 1e-30);
  state.shapeScale = { rMax, vMax };
  const ring = (radius) => (radius / rMax) * 5;
  const height = (speed) => ((speed || 0) / vMax) * 3.2;
  const shell = [0.90, 0.42, 0.28];
  const disk = [0.35, 0.28, 0.16];
  const tick = [0.95, 0.55, 0.35];
  const meridian = [0.95, 0.75, 0.55];
  const angles = 48;
  for (let a = 0; a < angles; a++) {
    const t0 = (a / angles) * Math.PI * 2;
    const t1 = ((a + 1) / angles) * Math.PI * 2;
    for (const point of points) {
      const radius = ring(point.radius_kpc);
      const y = height(point.v_miss);
      pushLine(lineData,
        [radius * Math.cos(t0), y, radius * Math.sin(t0)],
        [radius * Math.cos(t1), y, radius * Math.sin(t1)],
        shell);
      pushLine(lineData,
        [radius * Math.cos(t0), 0, radius * Math.sin(t0)],
        [radius * Math.cos(t1), 0, radius * Math.sin(t1)],
        disk);
    }
  }
  for (let i = 0; i < points.length - 1; i++) {
    const left = points[i];
    const right = points[i + 1];
    pushLine(lineData,
      [ring(left.radius_kpc), height(left.v_miss), 0],
      [ring(right.radius_kpc), height(right.v_miss), 0],
      meridian);
  }
  for (const point of points) {
    const length = 0.15 + 0.9 * (Math.max(point.g_miss || 0, 0) / gMax);
    const radius = ring(point.radius_kpc);
    const y = height(point.v_miss);
    for (let k = 0; k < 4; k++) {
      const angle = (k / 4) * Math.PI * 2;
      const outerX = radius * Math.cos(angle);
      const outerZ = radius * Math.sin(angle);
      const inner = Math.max(0, radius - length);
      pushLine(lineData, [outerX, y, outerZ], [inner * Math.cos(angle), y, inner * Math.sin(angle)], tick);
    }
  }
  state.look = [0, 1.2, 0];
  fitOnce(`shape:${state.galaxy}`, 12);
}

function buildDials(lineData, triData) {
  placed = layoutDials(visibleDials());
  if (!placed.length) {
    state.look = [0, 0, 0];
    return;
  }
  let sx = 0;
  let sz = 0;
  for (const item of placed) {
    sx += item.x;
    sz += item.z;
    const dial = item.dial;
    const color = colorFor(dial.status);
    const selected = keyOf(dial) === state.selected;
    if (!dial.limit_kind && dial.unc_plus != null && dial.unc_minus != null) {
      box(lineData, item.x, item.z, -1, 1, selected ? 0.34 : 0.26, color);
      pushLine(lineData, [item.x - 0.26, 0, item.z], [item.x + 0.26, 0, item.z], [0.7, 0.76, 0.82]);
    } else {
      pushLine(lineData, [item.x, 0, item.z - 0.2], [item.x, 0, item.z + 0.2], color);
    }
    if (dial.z != null && !dial.limit_kind) {
      const y = Math.max(-8, Math.min(8, dial.z));
      sphere(triData, [item.x, y, item.z], selected ? 0.2 : 0.13, color);
      pushLine(lineData, [item.x, 0, item.z], [item.x, y, item.z], color);
    }
  }
  state.look = [sx / placed.length, 0.4, sz / placed.length];
  const span = Math.max(...placed.map((item) => Math.hypot(item.x - state.look[0], item.z - state.look[2])));
  fitOnce(`dials:${state.filter}`, Math.max(18, span * 1.35));
}

function fitOnce(token, dist) {
  if (fittedFor === token) return;
  fittedFor = token;
  state.dist = dist;
}

function buildGalaxy(lineData) {
  const points = state.curve.points;
  placed = [];
  const rMax = Math.max(...points.map((point) => point.radius_kpc), 1);
  const vMax = Math.max(...points.map((point) => Math.max(point.v_obs, point.v_bar || 0, point.v_phi || 0)), 1);
  const radiusOf = (value) => (value / rMax) * 5;
  const speedOf = (value) => (value / vMax) * 3.2;
  const obs = [0.72, 0.82, 0.88];
  const bar = [0.84, 0.6, 0.22];
  const phase = [0.42, 0.62, 0.86];
  const angles = 40;
  for (let a = 0; a < angles; a++) {
    const t0 = (a / angles) * Math.PI * 2;
    const t1 = ((a + 1) / angles) * Math.PI * 2;
    for (let i = 0; i < points.length; i++) {
      const point = points[i];
      const r = radiusOf(point.radius_kpc);
      const yObs = speedOf(point.v_obs);
      pushLine(lineData,
        [r * Math.cos(t0), yObs, r * Math.sin(t0)],
        [r * Math.cos(t1), yObs, r * Math.sin(t1)],
        obs);
      if (point.v_bar != null) {
        const yBar = speedOf(point.v_bar);
        pushLine(lineData,
          [r * Math.cos(t0), yBar, r * Math.sin(t0)],
          [r * Math.cos(t1), yBar, r * Math.sin(t1)],
          bar);
      }
      if (point.v_phi != null) {
        const yPhi = speedOf(point.v_phi);
        pushLine(lineData,
          [r * Math.cos(t0), yPhi, r * Math.sin(t0)],
          [r * Math.cos(t1), yPhi, r * Math.sin(t1)],
          phase);
      }
    }
  }
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i];
    const b = points[i + 1];
    const r0 = radiusOf(a.radius_kpc);
    const r1 = radiusOf(b.radius_kpc);
    pushLine(lineData, [r0, speedOf(a.v_obs), 0], [r1, speedOf(b.v_obs), 0], obs);
    if (a.v_bar != null && b.v_bar != null) {
      pushLine(lineData, [r0, speedOf(a.v_bar), 0], [r1, speedOf(b.v_bar), 0], bar);
    }
    if (a.v_phi != null && b.v_phi != null) {
      pushLine(lineData, [r0, speedOf(a.v_phi), 0], [r1, speedOf(b.v_phi), 0], phase);
    }
    const mark = a.shortfall ? [0.86, 0.32, 0.28] : [0.18, 0.69, 0.47];
    if (a.v_bar != null) pushLine(lineData, [r0, speedOf(a.v_obs), 0], [r0, speedOf(a.v_bar), 0], mark);
  }
  const cursor = points[state.playhead];
  if (cursor) {
    const r = radiusOf(cursor.radius_kpc);
    pushLine(lineData, [r, speedOf(cursor.v_obs + cursor.v_obs_err), 0], [r, speedOf(Math.max(0, cursor.v_obs - cursor.v_obs_err)), 0], [0.95, 0.95, 0.95]);
  }
  state.look = [0, 1.3, 0];
  fitOnce(`galaxy:${state.galaxy}`, 11);
}

function upload(mode, data, previous) {
  if (previous && previous.buffer) gl.deleteBuffer(previous.buffer);
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW);
  return { buffer, mode, count: data.length / 6 };
}

function drawMesh(mesh, alpha) {
  if (!mesh || mesh.count === 0) return;
  gl.bindBuffer(gl.ARRAY_BUFFER, mesh.buffer);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0);
  gl.enableVertexAttribArray(1);
  gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
  gl.uniform1f(loc.alpha, alpha);
  gl.drawArrays(mesh.mode, 0, mesh.count);
}

function frame(now) {
  requestAnimationFrame(frame);
  if (!gl || !state.board) return;
  if (state.orbit && !dragging) state.yaw += (state.mode === "galaxy" || state.mode === "shape") ? 0.004 : 0.0016;
  if (state.mode === "shape" && state.particles) {
    stepParticles();
    rebuildParticles();
  }
  if (state.playing && state.mode === "galaxy" && state.curve && now - (state.playStamp || 0) > 700) {
    state.playStamp = now;
    state.playhead = (state.playhead + 1) % state.curve.points.length;
    const readout = document.getElementById("play-readout");
    if (readout) readout.textContent = pointReadout(state.curve.points[state.playhead]);
    paintChart();
    rebuild();
  }
  if (state.walking && state.mode === "dials" && now - (state.walkAt || 0) > 4500) {
    state.walkAt = now;
    state.walkIndex = (state.walkIndex + 1) % (WALK.length + 1);
    if (state.walkIndex === WALK.length) setMode("galaxy");
    else {
      const dial = findDial(WALK[state.walkIndex][0], WALK[state.walkIndex][1]);
      if (dial) selectKey(keyOf(dial));
    }
  }
  resize();
  gl.viewport(0, 0, view.width, view.height);
  gl.clearColor(0.07, 0.08, 0.1, 1);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  gl.useProgram(program);
  const aspect = view.width / Math.max(1, view.height);
  const eye = eyeFromOrbit();
  const mvp = mul(perspective(0.7, aspect, 0.05, 200), lookAt(eye, state.look, [0, 1, 0]));
  gl.uniformMatrix4fv(loc.mvp, false, mvp);
  drawMesh(lines, 1);
  drawMesh(tris, 1);
  if (state.mode === "shape") drawMesh(bodies, 1);
  placeLabel();
}

function eyeFromOrbit() {
  const cp = Math.cos(state.pitch);
  return [
    state.look[0] + state.dist * cp * Math.sin(state.yaw),
    state.look[1] + state.dist * Math.sin(state.pitch),
    state.look[2] + state.dist * cp * Math.cos(state.yaw),
  ];
}

function resize() {
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = Math.max(1, Math.floor(view.clientWidth * dpr));
  const h = Math.max(1, Math.floor(view.clientHeight * dpr));
  if (view.width !== w || view.height !== h) {
    view.width = w;
    view.height = h;
  }
}

function project(point) {
  const aspect = view.width / Math.max(1, view.height);
  const mvp = mul(perspective(0.7, aspect, 0.05, 200), lookAt(eyeFromOrbit(), state.look, [0, 1, 0]));
  const x = mvp[0] * point[0] + mvp[4] * point[1] + mvp[8] * point[2] + mvp[12];
  const y = mvp[1] * point[0] + mvp[5] * point[1] + mvp[9] * point[2] + mvp[13];
  const w = mvp[3] * point[0] + mvp[7] * point[1] + mvp[11] * point[2] + mvp[15];
  if (w <= 0) return null;
  return {
    x: (x / w * 0.5 + 0.5) * view.clientWidth,
    y: (-y / w * 0.5 + 0.5) * view.clientHeight,
  };
}

function placeLabel() {
  const label = document.getElementById("float-label");
  let text = "";
  let point = null;
  if (state.mode === "dials") {
    const item = placed.find((entry) => keyOf(entry.dial) === state.selected);
    if (item) {
      const y = item.dial.z == null ? 1.4 : Math.max(-8, Math.min(8, item.dial.z));
      point = [item.x, y, item.z];
      text = item.dial.symbol || item.dial.observable_id;
    }
  } else if (state.curve) {
    text = state.curve.galaxy.galaxy;
    point = [0, 3.4, 0];
  }
  const screen = point && project(point);
  const inside = screen
    && screen.x > 12 && screen.x < view.clientWidth - 12
    && screen.y > 12 && screen.y < view.clientHeight - 12;
  if (!inside) {
    label.hidden = true;
    return;
  }
  label.hidden = false;
  label.textContent = text;
  label.style.left = `${screen.x}px`;
  label.style.top = `${screen.y}px`;
}

view.addEventListener("pointerdown", (event) => {
  dragging = true;
  state.orbit = false;
  syncModeButtons();
  view.setPointerCapture(event.pointerId);
  state.drag = { x: event.clientX, y: event.clientY, yaw: state.yaw, pitch: state.pitch };
});
view.addEventListener("pointermove", (event) => {
  if (!state.drag) return;
  state.yaw = state.drag.yaw + (event.clientX - state.drag.x) * 0.005;
  state.pitch = Math.max(-0.15, Math.min(1.15, state.drag.pitch + (event.clientY - state.drag.y) * 0.005));
});
view.addEventListener("pointerup", (event) => {
  const moved = state.drag && Math.hypot(event.clientX - state.drag.x, event.clientY - state.drag.y);
  state.drag = null;
  dragging = false;
  if (moved != null && moved < 4) pick(event);
});
view.addEventListener("wheel", (event) => {
  event.preventDefault();
  state.dist = Math.max(4, Math.min(90, state.dist * (event.deltaY > 0 ? 1.08 : 0.92)));
}, { passive: false });

function pick(event) {
  if (state.mode !== "dials") return;
  const rect = view.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;
  let best = null;
  let bestDist = 28;
  for (const item of placed) {
    const yWorld = item.dial.z == null ? 0 : Math.max(-8, Math.min(8, item.dial.z));
    const screen = project([item.x, yWorld, item.z]);
    if (!screen) continue;
    const dist = Math.hypot(screen.x - x, screen.y - y);
    if (dist < bestDist) {
      best = item;
      bestDist = dist;
    }
  }
  if (best) selectKey(keyOf(best.dial));
}

function perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2);
  const nf = 1 / (near - far);
  return new Float32Array([
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) * nf, -1,
    0, 0, 2 * far * near * nf, 0,
  ]);
}

function lookAt(eye, target, up) {
  const z = norm([eye[0] - target[0], eye[1] - target[1], eye[2] - target[2]]);
  const x = norm(cross(up, z));
  const y = cross(z, x);
  return new Float32Array([
    x[0], y[0], z[0], 0,
    x[1], y[1], z[1], 0,
    x[2], y[2], z[2], 0,
    -dot(x, eye), -dot(y, eye), -dot(z, eye), 1,
  ]);
}

function mul(a, b) {
  const out = new Float32Array(16);
  for (let col = 0; col < 4; col++) {
    for (let row = 0; row < 4; row++) {
      out[col * 4 + row] =
        a[row] * b[col * 4] +
        a[4 + row] * b[col * 4 + 1] +
        a[8 + row] * b[col * 4 + 2] +
        a[12 + row] * b[col * 4 + 3];
    }
  }
  return out;
}

function cross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function norm(v) {
  const n = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
}

function makeProgram(context) {
  const vs = `attribute vec3 aPos; attribute vec3 aColor; uniform mat4 uMVP; varying vec3 vColor;
    void main() { vColor = aColor; gl_Position = uMVP * vec4(aPos, 1.0); }`;
  const fs = `precision mediump float; varying vec3 vColor; uniform float uAlpha;
    void main() { gl_FragColor = vec4(vColor, uAlpha); }`;
  function shader(type, source) {
    const handle = context.createShader(type);
    context.shaderSource(handle, source);
    context.compileShader(handle);
    if (!context.getShaderParameter(handle, context.COMPILE_STATUS)) {
      throw new Error(context.getShaderInfoLog(handle));
    }
    return handle;
  }
  const handle = context.createProgram();
  context.attachShader(handle, shader(context.VERTEX_SHADER, vs));
  context.attachShader(handle, shader(context.FRAGMENT_SHADER, fs));
  context.bindAttribLocation(handle, 0, "aPos");
  context.bindAttribLocation(handle, 1, "aColor");
  context.linkProgram(handle);
  if (!context.getProgramParameter(handle, context.LINK_STATUS)) {
    throw new Error(context.getProgramInfoLog(handle));
  }
  return handle;
}

requestAnimationFrame(frame);
load().catch((error) => {
  document.getElementById("run").textContent = String(error);
});
