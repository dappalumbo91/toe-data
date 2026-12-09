# NuFIT 6.1 Δχ² tables (IC24 with SK, "TByes")

Source: NuFIT 6.1 (2025), www.nu-fit.org (I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro,
T. Schwetz); cite with the NuFIT 6.0 paper, JHEP 12 (2024) 216, arXiv:2410.05380.

| file | link | sha256 | stored |
|---|---|---|---|
| `v61.release-TByes-NO.txt.xz` (3,996,408 bytes) | https://www.nu-fit.org/sites/default/files/v61.release-TByes-NO.txt.xz | `c74bd6df84297a8429cd3b9e1239751cd0762756f1ec0c2a31248d78570b26e4` | reference only (size) |
| `v61.release-TByes-IO.txt.xz` (4,087,336 bytes) | https://www.nu-fit.org/sites/default/files/v61.release-TByes-IO.txt.xz | `d92fbd1886a85738080a394a6af513ec1ac49d5e474a6517cada0c2c6f3b96b2` | reference only (size) |

Re-fetch: `curl -kL -O <link>` (the site's certificate is self-signed) and `sha256sum`. Fetched Dec 9, 2026.
Committed here: the twelve 1-D projection blocks (`v61_TByes_{NO,IO}_*_1d.tsv`), copied unchanged from the files, and
`fsot_point_eval.json`, the output of `nufit_eval.py` (trilinear interpolation of the 3-D T23/DMA/DCP projection at FSOT's point).
The IO file's Δχ² is relative to the global (NO) minimum (its minimum is 5.908214). Re-run: `python3 nufit_eval.py <dir with the .xz files> .`
