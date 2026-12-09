-- Tables added when the JSONL files became the source of truth (2026-12-09).
-- The tables in schema.sql are unchanged. These tables are additive.

-- Exact reading of each ledger measurement's printed value_text.
-- unc_label_source is the label the ledger already used (measurement.confidence).
-- unc_label_pgi stays NULL until Damian approves the label mapping.
CREATE TABLE measurement_exact (
  measurement_id INTEGER PRIMARY KEY REFERENCES measurement(id),
  value_exact TEXT,
  value_exact_status TEXT NOT NULL,
  unc_label_source TEXT,
  unc_label_pgi TEXT
);

-- One sourced number carried over from one of the audited repos.
-- Printed text is kept. value_exact is parsed from value_text only.
CREATE TABLE record (
  id TEXT PRIMARY KEY,
  repo TEXT NOT NULL,
  observable TEXT,
  name TEXT,
  symbol TEXT,
  value_text TEXT,
  value_exact TEXT,
  value_exact_status TEXT NOT NULL,
  unc_text TEXT,
  unc_lower_text TEXT,
  systematic_text TEXT,
  systematic_lower_text TEXT,
  unc_label_source TEXT,
  unc_label_pgi TEXT,
  unit TEXT,
  limit_kind TEXT,
  lower_text TEXT,
  upper_text TEXT,
  role TEXT NOT NULL,
  source TEXT,
  edition TEXT,
  locator TEXT,
  url TEXT,
  retrieved_from TEXT,
  retrieved TEXT,
  redistribution TEXT,
  notes TEXT,
  origin_repo TEXT NOT NULL,
  origin_commit TEXT,
  origin_path TEXT NOT NULL,
  origin_line INTEGER,
  extra TEXT
);
CREATE INDEX ix_record_observable ON record(observable);
CREATE INDEX ix_record_repo ON record(repo);

-- A rule, gate, tolerance, freeze, convention or design statement, copied verbatim.
-- status is always 'documented': toe-data records rules, it does not set them.
CREATE TABLE rule_record (
  id TEXT PRIMARY KEY,
  repo TEXT NOT NULL,
  category TEXT NOT NULL,
  title TEXT,
  text TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status = 'documented'),
  origin_repo TEXT NOT NULL,
  origin_commit TEXT,
  origin_path TEXT NOT NULL,
  origin_line INTEGER
);

-- A disagreement recorded as found. Nothing here resolves it.
CREATE TABLE conflict_record (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  text TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status = 'recorded'),
  involves TEXT,
  origin_repo TEXT NOT NULL,
  origin_commit TEXT,
  origin_path TEXT NOT NULL,
  origin_line INTEGER
);

-- Mapped uncertainty label for a whole ledger table that has no label column
-- (approved mapping, data/label_mapping.jsonl scope "table").
CREATE TABLE table_label (
  table_name TEXT PRIMARY KEY,
  unc_label_pgi TEXT,
  mapping_row INTEGER NOT NULL
);

-- Third-party data kept outside the repo (data/references): source, link, how to download, checksum.
CREATE TABLE reference_manifest (
  id TEXT PRIMARY KEY, repo TEXT NOT NULL, title TEXT, kind TEXT, source TEXT, doi TEXT, url TEXT, download TEXT,
  sha256 TEXT, size_bytes INTEGER, hash_check TEXT, access TEXT, license TEXT, local_path TEXT, used_by TEXT, notes TEXT,
  origin_repo TEXT NOT NULL, origin_commit TEXT, origin_path TEXT NOT NULL, origin_line INTEGER
);

-- FSOT engine outputs (data/predictions). Never measurements.
CREATE TABLE prediction_record (
  id TEXT PRIMARY KEY, repo TEXT NOT NULL, name TEXT NOT NULL, value_text TEXT, value_exact TEXT, value_exact_status TEXT,
  unit TEXT, engine_pin TEXT, route TEXT, compares_to TEXT, notes TEXT, extra TEXT,
  origin_repo TEXT NOT NULL, origin_commit TEXT, origin_path TEXT NOT NULL, origin_line INTEGER
);

-- Source registry (data/sources): datasets, APIs and literature a repo cites for its measured values.
CREATE TABLE source_registry (
  id TEXT PRIMARY KEY, repo TEXT NOT NULL, kind TEXT, title TEXT, url TEXT, publisher TEXT, family TEXT, auth TEXT,
  used_by TEXT, notes TEXT,
  origin_repo TEXT NOT NULL, origin_commit TEXT, origin_path TEXT NOT NULL, origin_line INTEGER
);

-- Outside theories (data/external_theories): one row per stated prediction of a public repo or paper,
-- with the printed text, a short quote, a pinned permalink, the license and the input/fit/circular flag.
-- No z and no classification are stored: toedata.external scores the rows live against the current
-- measurements (rule approved by Damian, 2026-12-09; see docs/EXTERNAL_THEORIES.md).
CREATE TABLE external_theory (
  id TEXT PRIMARY KEY, theory TEXT NOT NULL, candidate TEXT NOT NULL, url TEXT NOT NULL, license TEXT,
  author_as_shown TEXT, paper TEXT, quantity TEXT NOT NULL, value_text TEXT NOT NULL, value_reading TEXT NOT NULL,
  value_reading_basis TEXT NOT NULL, value_exact TEXT, value_exact_status TEXT NOT NULL, unit_conversion TEXT,
  quote TEXT NOT NULL, permalink TEXT NOT NULL,
  genuineness TEXT NOT NULL CHECK (genuineness IN ('output_claimed','conditional','selected_relation','fit','input')),
  genuineness_basis TEXT, flags TEXT, compares_to TEXT, redistribution TEXT NOT NULL, retrieved TEXT,
  origin_repo TEXT NOT NULL, origin_commit TEXT, origin_path TEXT NOT NULL, origin_line INTEGER
);
-- Which measurement rows each prediction is compared with, in the row's order (first = headline).
CREATE TABLE external_theory_match (
  theory_row TEXT NOT NULL REFERENCES external_theory(id), ord INTEGER NOT NULL, ref TEXT NOT NULL,
  measurement_id INTEGER REFERENCES measurement(id), record_id TEXT REFERENCES record(id),
  PRIMARY KEY (theory_row, ord)
);
-- Side by side: the printed prediction next to each printed measurement and its labelled uncertainty.
CREATE VIEW external_theory_side_by_side AS
SELECT t.id, t.theory, t.quantity, t.value_text AS predicted_printed, t.genuineness, x.ord, x.ref,
       COALESCE(m.value_text, r.value_text) AS measured_printed,
       COALESCE(m.uncertainty_text, r.unc_text) AS uncertainty_plus_printed,
       CASE WHEN m.id IS NOT NULL THEN m.uncertainty_text ELSE COALESCE(r.unc_lower_text, r.unc_text) END
         AS uncertainty_minus_printed,
       COALESCE(m.confidence, r.unc_label_source) AS uncertainty_label, t.permalink
FROM external_theory t JOIN external_theory_match x ON x.theory_row = t.id
LEFT JOIN measurement m ON m.id = x.measurement_id LEFT JOIN record r ON r.id = x.record_id;
