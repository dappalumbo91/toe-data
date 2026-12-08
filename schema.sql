-- Reference ledger for dialing a theory of everything.
-- Published measurements are never updated to match a formula.
-- A candidate equation is written to theory_run and prediction.
-- v_score reads those tables. It does not write back.

PRAGMA foreign_keys = ON;

CREATE TABLE source (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  citation TEXT NOT NULL,
  url TEXT,
  version TEXT,
  published TEXT
);

CREATE TABLE domain (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  why TEXT NOT NULL,
  sort_order INTEGER NOT NULL
);

CREATE TABLE criterion (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  statement TEXT NOT NULL,
  failure_mode TEXT NOT NULL,
  sort_order INTEGER NOT NULL
);

CREATE TABLE dial_step (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  statement TEXT NOT NULL,
  sort_order INTEGER NOT NULL
);

CREATE TABLE limit_check (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  variable TEXT NOT NULL,
  limit_description TEXT NOT NULL,
  must_recover TEXT NOT NULL,
  criterion_id TEXT NOT NULL REFERENCES criterion(id)
);

CREATE TABLE correspondence (
  id TEXT PRIMARY KEY,
  regime TEXT NOT NULL,
  must_recover TEXT NOT NULL,
  breaks_if TEXT NOT NULL
);

CREATE TABLE observable (
  id TEXT PRIMARY KEY,
  domain_id TEXT NOT NULL REFERENCES domain(id),
  name TEXT NOT NULL,
  symbol TEXT,
  quantity_kind TEXT NOT NULL,
  dimensionless INTEGER NOT NULL DEFAULT 0,
  unit TEXT,
  why TEXT,
  required INTEGER NOT NULL DEFAULT 1,
  sort_order INTEGER NOT NULL
);

CREATE TABLE measurement (
  id INTEGER PRIMARY KEY,
  observable_id TEXT REFERENCES observable(id),
  source_id TEXT NOT NULL REFERENCES source(id),
  quantity TEXT NOT NULL,
  variant TEXT NOT NULL DEFAULT '',
  value_text TEXT NOT NULL,
  uncertainty_text TEXT,
  value_real REAL,
  unc_plus REAL,
  unc_minus REAL,
  range_low REAL,
  range_high REAL,
  unit TEXT,
  exact INTEGER NOT NULL DEFAULT 0,
  truncated INTEGER NOT NULL DEFAULT 0,
  limit_kind TEXT,
  confidence TEXT,
  bar_role TEXT NOT NULL,
  use_for_dial INTEGER NOT NULL DEFAULT 0,
  table_ref TEXT,
  notes TEXT
);

CREATE TABLE pdg_particle (
  id INTEGER PRIMARY KEY,
  pdg_ids TEXT NOT NULL,
  name TEXT NOT NULL,
  charges TEXT,
  mass_GeV REAL,
  mass_unc_plus REAL,
  mass_unc_minus REAL,
  width_GeV REAL,
  width_unc_plus REAL,
  width_unc_minus REAL,
  name_field TEXT NOT NULL
);

CREATE TABLE dataset (
  id TEXT PRIMARY KEY,
  domain_id TEXT NOT NULL REFERENCES domain(id),
  name TEXT NOT NULL,
  source_id TEXT NOT NULL REFERENCES source(id),
  url TEXT,
  what_it_supplies TEXT NOT NULL,
  status TEXT NOT NULL,
  local_path TEXT,
  notes TEXT
);

CREATE TABLE checklist (
  id TEXT PRIMARY KEY,
  section TEXT NOT NULL,
  item TEXT NOT NULL,
  status TEXT NOT NULL,
  detail TEXT NOT NULL
);

CREATE TABLE theory_run (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  pin TEXT,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE prediction (
  id INTEGER PRIMARY KEY,
  run_id INTEGER NOT NULL REFERENCES theory_run(id),
  observable_id TEXT NOT NULL REFERENCES observable(id),
  measurement_id INTEGER NOT NULL REFERENCES measurement(id),
  value_real REAL NOT NULL,
  expression TEXT,
  notes TEXT
);

CREATE INDEX ix_measurement_observable ON measurement(observable_id);
CREATE INDEX ix_measurement_quantity ON measurement(quantity);
CREATE INDEX ix_measurement_dial ON measurement(use_for_dial);
CREATE INDEX ix_pdg_name ON pdg_particle(name);

-- SPARC and Pantheon+ are catalogs. A curve point is not a dial bar.
-- v_score still needs a measurement row, so each observed velocity and
-- each distance modulus is also copied into measurement with use_for_dial = 0.
CREATE TABLE sparc_galaxy (
  galaxy TEXT PRIMARY KEY,
  hubble_t INTEGER NOT NULL,
  distance_mpc REAL NOT NULL,
  distance_err_mpc REAL NOT NULL,
  distance_method INTEGER NOT NULL,
  inclination_deg REAL NOT NULL,
  inclination_err_deg REAL NOT NULL,
  lum_36 REAL NOT NULL,
  lum_36_err REAL NOT NULL,
  reff_kpc REAL NOT NULL,
  sbeff REAL NOT NULL,
  rdisk_kpc REAL NOT NULL,
  sbdisk REAL NOT NULL,
  mhi REAL NOT NULL,
  rhi_kpc REAL NOT NULL,
  vflat REAL NOT NULL,
  vflat_err REAL NOT NULL,
  quality INTEGER NOT NULL,
  reference TEXT NOT NULL
);

CREATE TABLE sparc_point (
  id INTEGER PRIMARY KEY,
  galaxy TEXT NOT NULL REFERENCES sparc_galaxy(galaxy),
  distance_mpc REAL NOT NULL,
  radius_kpc REAL NOT NULL,
  v_obs REAL NOT NULL,
  v_obs_err REAL NOT NULL,
  v_gas REAL NOT NULL,
  v_disk REAL NOT NULL,
  v_bulge REAL NOT NULL,
  sb_disk REAL NOT NULL,
  sb_bulge REAL NOT NULL,
  UNIQUE (galaxy, radius_kpc)
);

-- Ledger arithmetic of Lelli et al. equation (2) at the mass-to-light
-- ratios fixed by equation (7). Not a fit, and not a dial bar.
CREATE TABLE sparc_baryon (
  id INTEGER PRIMARY KEY,
  galaxy TEXT NOT NULL REFERENCES sparc_galaxy(galaxy),
  radius_kpc REAL NOT NULL,
  upsilon_disk REAL NOT NULL,
  upsilon_bulge REAL NOT NULL,
  v_bar REAL,
  radicand REAL NOT NULL,
  ratio REAL,
  shortfall INTEGER NOT NULL,
  in_science INTEGER NOT NULL,
  outermost INTEGER NOT NULL,
  UNIQUE (galaxy, radius_kpc)
);

CREATE TABLE pantheon_sn (
  id INTEGER PRIMARY KEY,
  cid TEXT NOT NULL,
  idsurvey INTEGER NOT NULL,
  z_hd REAL NOT NULL,
  z_hd_err REAL NOT NULL,
  z_cmb REAL NOT NULL,
  z_cmb_err REAL NOT NULL,
  z_hel REAL NOT NULL,
  z_hel_err REAL NOT NULL,
  m_b_corr REAL NOT NULL,
  m_b_corr_err_diag REAL NOT NULL,
  mu REAL NOT NULL,
  mu_err REAL NOT NULL,
  ceph_dist REAL NOT NULL,
  is_calibrator INTEGER NOT NULL,
  used_in_shoes_hf INTEGER NOT NULL,
  salt_c REAL NOT NULL,
  salt_c_err REAL NOT NULL,
  salt_x1 REAL NOT NULL,
  salt_x1_err REAL NOT NULL,
  m_b REAL NOT NULL,
  m_b_err REAL NOT NULL,
  salt_x0 REAL NOT NULL,
  salt_x0_err REAL NOT NULL,
  cov_x1_c REAL NOT NULL,
  cov_x1_x0 REAL NOT NULL,
  cov_c_x0 REAL NOT NULL,
  ra REAL NOT NULL,
  dec REAL NOT NULL,
  host_ra REAL NOT NULL,
  host_dec REAL NOT NULL,
  host_angsep REAL NOT NULL,
  vpec REAL NOT NULL,
  vpec_err REAL NOT NULL,
  mw_ebv REAL NOT NULL,
  host_logmass REAL NOT NULL,
  host_logmass_err REAL NOT NULL,
  pkmjd REAL NOT NULL,
  pkmjd_err REAL NOT NULL,
  ndof REAL NOT NULL,
  fit_chi2 REAL NOT NULL,
  fit_prob REAL NOT NULL,
  m_b_corr_err_raw REAL NOT NULL,
  m_b_corr_err_vpec REAL NOT NULL,
  bias_cor_m_b REAL NOT NULL,
  bias_cor_err_m_b REAL NOT NULL,
  bias_cor_covscale REAL NOT NULL,
  bias_cor_covadd REAL NOT NULL,
  UNIQUE (cid, idsurvey)
);

CREATE INDEX ix_sparc_point_galaxy ON sparc_point(galaxy);
CREATE INDEX ix_pantheon_cid ON pantheon_sn(cid);

-- The STAT+SYS file is stored in vendor and checked by hash.
-- This row is the file's shape. It is not a fit for w0.
CREATE TABLE pantheon_cov (
  id TEXT PRIMARY KEY,
  n INTEGER NOT NULL,
  n_entries INTEGER NOT NULL,
  nbytes INTEGER NOT NULL,
  sha256 TEXT NOT NULL,
  layout TEXT NOT NULL
);

CREATE VIEW v_dial_card AS
SELECT
  o.sort_order,
  o.domain_id,
  o.id AS observable_id,
  o.name,
  o.symbol,
  o.dimensionless,
  o.required,
  m.id AS measurement_id,
  m.variant,
  m.bar_role,
  m.value_text,
  m.uncertainty_text,
  m.value_real,
  m.unc_plus,
  m.unc_minus,
  m.limit_kind,
  m.unit,
  m.confidence,
  s.citation
FROM observable o
LEFT JOIN measurement m
  ON m.observable_id = o.id AND m.use_for_dial = 1
LEFT JOIN source s ON s.id = m.source_id
WHERE o.required = 1;

CREATE VIEW v_tension AS
SELECT
  o.id AS observable_id,
  o.name,
  m.variant,
  m.bar_role,
  m.value_real,
  m.unc_plus,
  m.unc_minus,
  m.unit,
  m.notes
FROM observable o
JOIN measurement m ON m.observable_id = o.id AND m.use_for_dial = 1
WHERE o.id IN (
  SELECT observable_id
  FROM measurement
  WHERE use_for_dial = 1 AND observable_id IS NOT NULL
  GROUP BY observable_id
  HAVING COUNT(*) > 1
);

CREATE VIEW v_missing AS
SELECT o.id AS observable_id, o.domain_id, o.name, o.symbol, o.why
FROM observable o
WHERE o.required = 1
  AND NOT EXISTS (
    SELECT 1 FROM measurement m
    WHERE m.observable_id = o.id
      AND (m.value_real IS NOT NULL OR m.limit_kind IS NOT NULL)
  )
  AND NOT (
    (o.id = 'rotation' AND EXISTS (SELECT 1 FROM sparc_point))
    OR (o.id = 'snia' AND EXISTS (SELECT 1 FROM pantheon_sn))
  );

CREATE VIEW v_anchor AS
SELECT
  o.id AS observable_id,
  o.symbol,
  o.name,
  m.value_real,
  m.unc_plus,
  m.unc_minus,
  m.value_text,
  m.uncertainty_text,
  m.variant
FROM observable o
JOIN measurement m ON m.observable_id = o.id AND m.use_for_dial = 1
WHERE o.dimensionless = 1 AND o.required = 1;

CREATE VIEW v_score AS
SELECT
  p.id AS prediction_id,
  r.name AS run_name,
  r.pin,
  o.id AS observable_id,
  o.symbol,
  m.id AS measurement_id,
  m.variant,
  m.bar_role,
  m.limit_kind,
  m.value_real AS measured,
  p.value_real AS predicted,
  p.expression,
  CASE
    WHEN m.limit_kind IS NOT NULL OR m.value_real IS NULL OR m.exact = 1 THEN NULL
    WHEN m.unc_plus IS NULL OR m.unc_minus IS NULL THEN NULL
    WHEN m.unc_plus = 0 OR m.unc_minus = 0 THEN NULL
    WHEN p.value_real >= m.value_real THEN (p.value_real - m.value_real) / m.unc_plus
    ELSE (p.value_real - m.value_real) / m.unc_minus
  END AS z,
  CASE
    WHEN m.limit_kind = 'upper' AND p.value_real > m.value_real THEN 'above_limit'
    WHEN m.limit_kind = 'lower' AND p.value_real < m.value_real THEN 'below_limit'
    WHEN m.limit_kind = 'upper' OR m.limit_kind = 'lower' THEN 'inside_limit'
    WHEN m.value_real IS NULL OR m.exact = 1 THEN 'unscored'
    WHEN m.unc_plus IS NULL OR m.unc_minus IS NULL OR m.unc_plus = 0 OR m.unc_minus = 0 THEN 'unscored'
    WHEN ABS(
      CASE
        WHEN p.value_real >= m.value_real THEN (p.value_real - m.value_real) / m.unc_plus
        ELSE (p.value_real - m.value_real) / m.unc_minus
      END
    ) <= 1 THEN 'inside'
    ELSE 'outside'
  END AS bar
FROM prediction p
JOIN theory_run r ON r.id = p.run_id
JOIN observable o ON o.id = p.observable_id
JOIN measurement m ON m.id = p.measurement_id;

-- Incumbent theories. These rows record the formulas, pathways, results,
-- and reasoning that present-day physics already uses. They are not
-- candidate equations. Candidate equations stay in theory_run and prediction.

CREATE TABLE theory (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  standing TEXT NOT NULL,
  covers TEXT NOT NULL,
  does_not_derive TEXT NOT NULL
);

CREATE TABLE pathway (
  id TEXT PRIMARY KEY,
  theory_id TEXT NOT NULL REFERENCES theory(id),
  name TEXT NOT NULL,
  formula TEXT NOT NULL,
  steps TEXT NOT NULL,
  thought TEXT NOT NULL,
  sort_order INTEGER NOT NULL
);

CREATE TABLE solution (
  id TEXT PRIMARY KEY,
  pathway_id TEXT NOT NULL REFERENCES pathway(id),
  observable_id TEXT REFERENCES observable(id),
  measurement_id INTEGER REFERENCES measurement(id),
  role TEXT NOT NULL,
  formula TEXT NOT NULL,
  result_text TEXT NOT NULL,
  result_real REAL,
  agreement TEXT NOT NULL,
  thought TEXT NOT NULL
);

CREATE TABLE constant_account (
  measurement_id INTEGER PRIMARY KEY REFERENCES measurement(id),
  pathway_id TEXT NOT NULL REFERENCES pathway(id),
  role TEXT NOT NULL,
  note TEXT NOT NULL
);

CREATE TABLE particle_account (
  pdg_particle_id INTEGER PRIMARY KEY REFERENCES pdg_particle(id),
  pathway_id TEXT NOT NULL REFERENCES pathway(id),
  role TEXT NOT NULL,
  note TEXT NOT NULL
);

CREATE TABLE closure_check (
  id TEXT PRIMARY KEY,
  pathway_id TEXT NOT NULL REFERENCES pathway(id),
  formula TEXT NOT NULL,
  computed_real REAL NOT NULL,
  reference_real REAL,
  reference_quantity TEXT,
  relative_residual REAL,
  verdict TEXT NOT NULL,
  detail TEXT NOT NULL
);

CREATE VIEW v_reasoning AS
SELECT
  o.sort_order,
  o.id AS observable_id,
  o.symbol,
  o.name AS observable,
  t.name AS theory,
  p.name AS pathway,
  s.role,
  s.formula,
  s.result_text,
  s.result_real,
  s.agreement,
  s.thought AS solution_thought,
  p.steps,
  p.thought AS pathway_thought
FROM solution s
JOIN pathway p ON p.id = s.pathway_id
JOIN theory t ON t.id = p.theory_id
LEFT JOIN observable o ON o.id = s.observable_id;

CREATE VIEW v_constant_reasoning AS
SELECT
  m.quantity,
  m.value_text,
  m.uncertainty_text,
  m.unit,
  a.role,
  a.note,
  p.name AS pathway,
  t.name AS theory,
  p.formula,
  p.steps,
  p.thought
FROM constant_account a
JOIN measurement m ON m.id = a.measurement_id
JOIN pathway p ON p.id = a.pathway_id
JOIN theory t ON t.id = p.theory_id;

-- A miss is one of a few kinds. A free parameter is not the same fact as two
-- measurements that disagree, and a sentence from a paper is not a new dial bar.
-- paper.read_extent says what was actually opened.
CREATE TABLE paper (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  authors TEXT NOT NULL,
  year INTEGER,
  venue TEXT,
  citation TEXT NOT NULL,
  doi TEXT,
  arxiv TEXT,
  url_read TEXT NOT NULL,
  read_extent TEXT NOT NULL,
  read_locator TEXT NOT NULL,
  read_on TEXT NOT NULL,
  not_read TEXT NOT NULL
);

-- A yield copied from a paper. It is not a measurement and v_score does not see it.
CREATE TABLE theory_quote (
  id TEXT PRIMARY KEY,
  paper_id TEXT NOT NULL REFERENCES paper(id),
  observable_id TEXT REFERENCES observable(id),
  quantity TEXT NOT NULL,
  value_real REAL NOT NULL,
  unc REAL,
  unit TEXT NOT NULL,
  locator TEXT NOT NULL,
  quote TEXT NOT NULL
);

CREATE TABLE failure (
  id TEXT PRIMARY KEY,
  theory_id TEXT REFERENCES theory(id),
  solution_id TEXT REFERENCES solution(id),
  criterion_id TEXT REFERENCES criterion(id),
  observable_id TEXT REFERENCES observable(id),
  kind TEXT NOT NULL CHECK (kind IN (
    'measurement_tension',
    'quoted_discrepancy',
    'stated_miss',
    'ledger_reading',
    'not_derived',
    'not_a_failure',
    'unread'
  )),
  how TEXT NOT NULL,
  degree_value REAL,
  degree_unit TEXT,
  degree_text TEXT NOT NULL,
  formula TEXT,
  would_pass_if TEXT NOT NULL,
  CHECK ((degree_value IS NULL) = (degree_unit IS NULL))
);

CREATE TABLE failure_paper (
  failure_id TEXT NOT NULL REFERENCES failure(id),
  paper_id TEXT NOT NULL REFERENCES paper(id),
  claim TEXT NOT NULL,
  PRIMARY KEY (failure_id, paper_id)
);

-- A hypothesis names one break, the assumption it drops, the
-- assumption it uses, and an expression. A prediction number is
-- allowed only from such a row, and only on a dial bar.
CREATE TABLE hypothesis (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  failure_id TEXT NOT NULL REFERENCES failure(id),
  assumption_dropped TEXT NOT NULL CHECK (length(trim(assumption_dropped)) > 0),
  assumption_used TEXT NOT NULL CHECK (length(trim(assumption_used)) > 0),
  expression TEXT NOT NULL CHECK (length(trim(expression)) > 0),
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX ix_hypothesis_failure ON hypothesis(failure_id);

ALTER TABLE prediction ADD COLUMN hypothesis_id INTEGER REFERENCES hypothesis(id);

CREATE VIEW v_hypothesis AS
SELECT
  h.id,
  h.name,
  h.failure_id,
  f.kind AS failure_kind,
  f.degree_value,
  f.degree_unit,
  h.assumption_dropped,
  h.assumption_used,
  h.expression,
  h.notes,
  h.created_at
FROM hypothesis h
JOIN failure f ON f.id = h.failure_id;

CREATE VIEW v_failure AS
SELECT
  f.id,
  t.name AS theory,
  f.kind,
  f.criterion_id,
  f.observable_id,
  f.degree_value,
  f.degree_unit,
  f.degree_text,
  f.how,
  f.formula,
  f.would_pass_if,
  p.citation,
  p.read_extent,
  p.read_locator,
  p.not_read,
  fp.claim
FROM failure f
LEFT JOIN theory t ON t.id = f.theory_id
LEFT JOIN failure_paper fp ON fp.failure_id = f.id
LEFT JOIN paper p ON p.id = fp.paper_id;

-- The order a later candidate must face. These rows are not predictions.
CREATE TABLE dial_target (
  id TEXT PRIMARY KEY,
  step_id TEXT NOT NULL REFERENCES dial_step(id),
  sort_order INTEGER NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('output', 'same', 'limit', 'face')),
  observable_id TEXT REFERENCES observable(id),
  variant TEXT,
  failure_id TEXT REFERENCES failure(id),
  limit_id TEXT REFERENCES limit_check(id),
  statement TEXT NOT NULL
);

CREATE VIEW v_dial_target AS
SELECT
  s.sort_order AS step_order,
  s.name AS step_name,
  t.sort_order,
  t.id,
  t.kind,
  t.observable_id,
  t.variant,
  m.value_real,
  m.unc_plus,
  m.unc_minus,
  m.value_text,
  t.failure_id,
  f.degree_value,
  f.degree_unit,
  t.limit_id,
  t.statement
FROM dial_target t
JOIN dial_step s ON s.id = t.step_id
LEFT JOIN measurement m
  ON m.observable_id = t.observable_id
 AND m.variant = t.variant
 AND m.use_for_dial = 1
LEFT JOIN failure f ON f.id = t.failure_id;

CREATE VIEW v_closure AS
SELECT
  c.id,
  c.formula,
  c.computed_real,
  c.reference_real,
  c.reference_quantity,
  c.relative_residual,
  c.verdict,
  c.detail,
  p.name AS pathway
FROM closure_check c
JOIN pathway p ON p.id = c.pathway_id;

-- Named arithmetic rules. math_check recomputes each stored number from
-- the rule and raises in rules.py when the recomputation disagrees.
-- A row here is not a candidate equation and is not scored by v_score.

CREATE TABLE math_rule (
  id TEXT PRIMARY KEY,
  sort_order INTEGER NOT NULL,
  name TEXT NOT NULL,
  statement TEXT NOT NULL
);

CREATE TABLE math_check (
  id TEXT PRIMARY KEY,
  rule_id TEXT NOT NULL REFERENCES math_rule(id),
  subject TEXT NOT NULL,
  recomputed REAL,
  stored REAL,
  abs_diff REAL,
  verdict TEXT NOT NULL CHECK (verdict = 'holds'),
  detail TEXT NOT NULL
);

CREATE VIEW v_math AS
SELECT
  r.sort_order,
  r.id AS rule_id,
  r.name,
  r.statement,
  c.subject,
  c.recomputed,
  c.stored,
  c.abs_diff,
  c.verdict,
  c.detail
FROM math_check c
JOIN math_rule r ON r.id = c.rule_id;
