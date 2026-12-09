# NuFIT 6.1 (2025)

Official source: NuFIT collaboration (I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro, T. Schwetz), http://www.nu-fit.org

| file | link | sha256 |
|---|---|---|
| `v61.tbl-parameters.pdf` (committed here, 67,618 bytes) | http://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf | `a22a4538894dd911f0988831c8a857fc3d3b405806e0ccaa25a4b5d3458bcc61` |
| `v61.release-notes.pdf` (referenced, 400,835 bytes, not committed) | https://www.nu-fit.org/sites/default/files/v61.release-notes.pdf | `b809159c6b03360a2c7d7e06ada3516ebb62356d718682b0c1b901dd67397aa6` |
| χ² tables (xz files described in the release notes; not downloaded) | http://www.nu-fit.org | not fetched |

Download steps: `curl -L -o v61.tbl-parameters.pdf http://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf` (on Dec 9, 2026 the plain-http URL answered HTTP 500 to curl; `https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf` answered 200 with `curl -k`, because the site's certificate is self-signed). Then `sha256sum v61.tbl-parameters.pdf`.

The release notes ask users to cite both the NuFIT 6.0 paper (Esteban et al., JHEP 12 (2024) 216, arXiv:2410.05380) and "NuFIT 6.1 (2025)", http://www.nu-fit.org.

`v61.tbl-parameters.txt` is `pdftotext -layout` of the PDF. `v61_table_transcription.tsv` is the 24 cells the ledger stores (bfp, +1σ, −1σ, 3σ range as printed, "−" is the printed minus sign), read from the PDF on Dec 9, 2026 and read again from the web text of the same URL; both agree. `tools/ledger_nufit61.py` builds ledger measurements #375–#398 from the TSV. The table prints sin²θ12, sin²θ23, sin²θ13, δCP, Δm²21 and Δm²3ℓ (plus the angles in degrees, which are not stored) for the IC23 without-SK and the IC24 with-SK blocks.
