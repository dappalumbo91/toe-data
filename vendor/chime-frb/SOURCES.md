# CHIME/FRB Catalog 2 (column subset)

Source: CHIME/FRB Collaboration, "The Second CHIME/FRB Catalog of Fast Radio Bursts", arXiv:2601.09399 (published 2026-01-14).
Catalog data release 20251231, CADC DOI 10.11570/25.0066, linked from https://www.chime-frb.ca/catalogs/catalog2 (downloads section).

| file | link | sha256 |
|---|---|---|
| `chimefrbcat2.csv` (original, 4,057,396 bytes, not committed) | https://assets.chime-frb.ca/catalogs/catalog2/releases/20251231/data/chimefrbcat2.csv | `5108ada779d279a2547d9f9e73ae25bfdd40d8496d6ba7255ec29c6629057a48` |
| `chimefrbcat2_subset.csv.gz` (committed; 5,045 rows = all rows of the original) | made from the file above | `6917b07bd48ebb7c8854d24f54609b6c6330bdbc53e79aa3e4eb4cee17d10b4c` |

The subset keeps 16 of the original columns, values unchanged (text copied as downloaded):
`tns_name, repeater_name, event_id, sub_num, fluence, bc_width, width_fitb, high_freq, low_freq, peak_freq, mjd_400, dm_fitb,
dm_exc_ne2001, dm_exc_ymw16, excluded_flag, sidelobe_flag`. `gzip -9 -n`. Rows are component rows: one event (`event_id`) can
have several sub-burst rows (`sub_num` 0, 1, ...). A non-empty `repeater_name` marks a burst from a known repeating source.

Related, referenced but not committed:
- CHIME/FRB Catalog 1, https://assets.chime-frb.ca/catalogs/catalog1/releases/210806.vFINAL/data/catalog1.210806.vFINAL.csv,
  sha256 `affd86573fee8fe94be9d0d85e73cc787fa260b2497ccec5d9d93e1d26610ed5` (Catalog 2 contains the Catalog 1 bursts, flagged
  `catalog1_flag`).
- CHIME/FRB repeaters catalog 2023 (source-level JSON), https://assets.chime-frb.ca/catalogs/repeaters/releases/2023v1/data/repeaters_catalog1_sources.json,
  sha256 `06563d39d0ec634a69a7204626e982c9c5e0b2a662673a3868d64b1d2c900514`; its metadata says the paper's individual-burst values
  are not reproduced there.
