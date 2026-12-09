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
