# Fetch log for cited documents and data files

`fetch_log.jsonl` has one row per document or data file the report modules, the ledger source table and `fsot_audit` cite,
written by `python3 tools/fetch_sources.py <scratch dir outside the repo>` (network; run by hand on Dec 9, 2026). Fields:

- `for`: the catalog ids that cite it (`<module>:<key>` or `ledger:<source id>`),
- `kind`: `arxiv` (PDF at the latest version on the fetch date, `https://arxiv.org/pdf/<id>v<N>`), `url` (direct file), `doi`
  (`https://doi.org/<doi>`, publisher landing page), `page` (site landing page) or `note` (not fetched: book, in-repo file),
- `url`, `final_url`, `http`, `content_type`, `bytes`, `sha256`, `fetched` (UTC),
- `license`: the licence link arXiv shows on the abs page, or the licence of a stored file,
- `stored`: the path of the committed copy, when the file is small and its licence allows it; otherwise `note` says why it is a
  reference only (size, licence, paywall, bot check),
- `expected_sha256` / `matches_module_sha256`: when a module already recorded a checksum for that exact url,
- `crossref_metadata_sha256`: when a publisher page could not be fetched, the Crossref metadata record was fetched instead.

Landing pages change; their sha256 identifies the page as served on the fetch date, not a dataset. The values the reports use
are the printed text kept in each module's `SOURCES` (`printed`) or in the ledger rows. `docs/DATA_SOURCES.md` is the index.
