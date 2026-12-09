# LVK O4a all-sky short-burst search: data files (Table I)

Paper: LIGO Scientific, Virgo and KAGRA Collaborations, "All-sky search for short gravitational-wave bursts in the first part
of the fourth LIGO-Virgo-KAGRA observing run", LIGO-P2400601, https://dcc.ligo.org/LIGO-P2400601/public (paper PDF v8
`O4a_short_burst_v8.pdf`, referenced in vendor/references/fetch_log.jsonl). Data files: LIGO-P2500636, https://dcc.ligo.org/LIGO-P2500636/public.
Used by `bh_expansion/ripples.py` (source `lvk-o4a-allsky-burst`; its `O4A_HRSS50` rows are Table I values as printed).

| file | link | sha256 |
|---|---|---|
| `Table1_all_waveforms.csv` (1,680 bytes) | https://dcc.ligo.org/public/0203/P2500636/001/Table1_all_waveforms.csv | `c5aaed59eef736c5244e713bbd0ca57cc043e7bcabcb4a015ad10f6178b644c4` (same as `data_sha256` in ripples.py) |
| `DataFilesREADME.txt` (4,736 bytes) | https://dcc.ligo.org/public/0203/P2500636/001/DataFilesREADME.txt | `1ff42a8d4b9e841b5516da9bb53bf45739769bc005a64147b9aa97d66bd4d04d` |

Download steps: `curl -L -O <link> && sha256sum <file>`. Fetched Dec 9, 2026. Public LIGO DCC documents; the README describes
every data file of the release (the Figure 3/4 CSVs are referenced there, not copied: not used here).
