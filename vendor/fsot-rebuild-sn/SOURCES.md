# Pantheon+ supernova shape test for fsot_rebuild — results, not data

Data: `vendor/Pantheon+SH0ES.dat` and `vendor/Pantheon+SH0ES_STAT+SYS.cov` (already vendored; Scolnic et al. 2022, ApJ 938, 113,
arXiv:2112.03863; Brout et al. 2022, ApJ 938, 110, arXiv:2202.04077; https://github.com/PantheonPlusSH0ES/DataRelease).

`sn_shape.py` (sha256 `bbe9e5720808346faef40732886c07e0a9119d011de0bfe240bcb908f1afd298`) computes χ² with the full covariance,
the absolute magnitude marginalised analytically, cuts zHD > 0.01 and IS_CALIBRATOR = 0, D_L = (1 + zHEL)·D_M(zHD), using
`fsot_rebuild/cosmo.py`. Needs numpy (not run in CI). Output `sn_result.json` (sha256 `75f332277b760ad3dd6c388f5f4d4a8869596782feb18010c6f7de40b896fdda`).
Re-run: `python3 vendor/fsot-rebuild-sn/sn_shape.py . vendor/fsot-rebuild-sn/sn_result.json` from the repository root.
The run used an earlier neutrino-integral cache in cosmo.py (same physics, differences far below the χ² digits reported).
