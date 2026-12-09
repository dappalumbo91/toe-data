# LVK O3 magnetar-burst search: data files

Paper: LIGO Scientific, Virgo and KAGRA Collaborations, "Search for Gravitational-wave Transients Associated with Magnetar
Bursts in Advanced LIGO and Advanced Virgo Data from the Third Observing Run", ApJ 966, 137 (2024), doi:10.3847/1538-4357/ad27d3
(CC BY 4.0), arXiv:2210.10931. Data files: LIGO-P2100387-v12, https://dcc.ligo.org/LIGO-P2100387/public (published PDF in the
same DCC entry, referenced in vendor/references/fetch_log.jsonl). Used by `bh_expansion/ripples.py` (source `lvk-o3-magnetar`).

Version note (audit, Dec 9, 2026): ripples.py quotes the arXiv v1 abstract (3.2 × 10^43 erg for SGR 1935+2154, lowest E_GW/E_EM
ratio 3 × 10^3). The published ApJ abstract (v12 on the DCC) prints 1.5 × 10^44 erg and 4.5 × 10^3 (INSPIRE record 2168155).
The published abstract also prints h_rss 3.6 × 10^-23 /√Hz at 100 Hz (v1: 2.2 × 10^-23). Update (Dec 9, 2026, discard rule):
ripples.py and reports/bh_expansion_ripples.md now quote the published ApJ values; the superseded v1 prints are logged in
reports/discarded.jsonl and reports/discarded.md §5. These tables are the published version.

| file | sha256 |
|---|---|
| `Table6-SGR1935-50p.dat` | `11be5eff060e5da14554285c7f070f21ddff4d7e49d6715a848fd2afffca08db` |
| `Table7-J1818-50p.dat` | `f9747a2679c0eee70a50826d76042d9b5f006657eb554a3343e32df874247c57` |
| `Table8-unknown-50p.dat` | `b2a43cdce8f7dd5f3a83478618dffafc0f7d58bf486a11d5c88be8e5f54faa86` |
| `table4-fmode90-labeled.dat` | `4beb5f8c9e3eeb7c5e7cd4fa1add87c99b3ee59bad79d994fae8cd50d6115c3f` |
| `table9-1935_90p_SD-labeled.dat` | `072f3e162149f299d679e9685d9404aacfd8aeedae38ddcf96e2855cf8399591` |
| `table10-1818_90p_SD-labeled.dat` | `ad64898bdc6ed01c438732df2fbaf6f99fee5765404a8079a5d1f703be6a811e` |
| `table11-unknown_90p_SD-labeled.dat` | `382f29bc1567007d5217d39c725454832ce64db0282ae5c3c317673458d8b668` |
| `Table12_SGR_1935_burst_2656.txt` | `948d585f9e163c0ce678dd0b57f387dc1a122bfdf34bd3b8d29d16d598c03556` |
| `Table13_J1818.txt` | `5b4ea836dcaa9fd0b96d52c54a4f3ab367c6d2727bea58392bde5e0dd84b3149` |

Download steps: `curl -L -O https://dcc.ligo.org/public/0179/P2100387/012/<file> && sha256sum <file>`. Fetched Dec 9, 2026.
Text as published (the files use the printed "−" minus sign).
