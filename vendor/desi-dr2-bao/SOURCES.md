# DESI DR2 BAO distances (Gaussian likelihood, all tracers, galactic caps combined)

Source: DESI Collaboration (M. Abdul Karim et al.), "DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and
Cosmological Constraints", Phys. Rev. D 112, 083515 (2025), Table IV, arXiv:2503.14738 (CC BY 4.0). Files as released for the
DESI DR2 likelihood in the Cobaya BAO data repository (CobayaSampler/bao_data, commit b7b8a36e9bccb063081f811f323cada21ab5fbdd,
2025-03-20; the repository states no licence, the numbers are DESI's published measurement).

| file | link | sha256 |
|---|---|---|
| `desi_gaussian_bao_ALL_GCcomb_mean.txt` | https://raw.githubusercontent.com/CobayaSampler/bao_data/master/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_mean.txt | `9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585` |
| `desi_gaussian_bao_ALL_GCcomb_cov.txt` | https://raw.githubusercontent.com/CobayaSampler/bao_data/master/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_cov.txt | `252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509` |

Re-fetch: `curl -L -O <link> && sha256sum <file>` (fetched Dec 9, 2026). Used by `fsot_rebuild` (target 2 out-of-sample BAO test). Copied unchanged.
