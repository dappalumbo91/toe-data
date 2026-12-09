"""Pantheon+ SN Ia shape test for fsot_rebuild (offline; numpy). Scolnic et al. 2022 / Brout et al. 2022 data, vendored in toe-data.
chi2 with the full STAT+SYS covariance, absolute magnitude M marginalised analytically, Hubble-flow cut zHD > 0.01 and
calibrators (IS_CALIBRATOR = 1) excluded, D_L = (1 + zHEL) D_M(zHD). Usage: python sn_shape.py <toe-data root> <out.json>"""
import json, sys, math
import numpy as np
root, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
from fsot_rebuild.cosmo import Model
cols = open(root + "/vendor/Pantheon+SH0ES.dat").readline().split()
rows = [l.split() for l in open(root + "/vendor/Pantheon+SH0ES.dat").readlines()[1:]]
ix = {c: i for i, c in enumerate(cols)}
N = len(rows)
cov = np.loadtxt(root + "/vendor/Pantheon+SH0ES_STAT+SYS.cov", skiprows=1).reshape(N, N)
sel = [i for i, r in enumerate(rows) if float(r[ix["zHD"]]) > 0.01 and r[ix["IS_CALIBRATOR"]] == "0"]
zhd = np.array([float(rows[i][ix["zHD"]]) for i in sel]); zhel = np.array([float(rows[i][ix["zHEL"]]) for i in sel])
mb = np.array([float(rows[i][ix["m_b_corr"]]) for i in sel])
Ci = np.linalg.inv(cov[np.ix_(sel, sel)])
def chi2(m):
    zg = np.linspace(0, zhd.max() * 1.001, 600)
    dm = np.array([m.DM(z, n=200) if z > 0 else 0.0 for z in zg])
    DM = np.interp(zhd, zg, dm)
    mu = 5 * np.log10((1 + zhel) * DM) + 25
    d = mb - mu
    a = d @ Ci @ d; b = Ci.sum(axis=1) @ d; c = Ci.sum()
    return float(a - b * b / c), float(b / c)
wb, wc, neff = 0.02246162141864744, 0.120586, 3.045134
w0, wa = -1.0299812921372637, -0.8081097715810811
models = {"planck_lcdm": Model(0.02237, 0.1200, 0.6736), "fsot_lcdm_h_cmb": Model(wb, wc, 0.67214, neff=neff),
          "fsot_h0_leaf_lcdm": Model(wb, wc, 0.68445, neff=neff), "fsot_cpl_engine": Model(wb, wc, 0.73876, neff=neff, w0=w0, wa=wa),
          "fsot_w0_only": Model(wb, wc, 0.68098, neff=neff, w0=w0)}
res = {"n_sn": len(sel), "cuts": "zHD > 0.01, IS_CALIBRATOR == 0", "models": {}}
for k, m in models.items():
    c, M = chi2(m); res["models"][k] = {"chi2": c, "M_offset": M, "Omega_m": m.w_m0() / m.h ** 2, "h": m.h, "w0": m.w0, "wa": m.wa}
    print(k, round(c, 2), round(m.w_m0() / m.h ** 2, 4))
# flat LCDM scan in Omega_m (reference best fit for the shape)
best = None
for om in np.arange(0.20, 0.45, 0.002):
    h = 0.7; wbc = om * h * h
    m = Model(wbc * 0.157, wbc * 0.843 - 0.00064, h, neff=3.046)
    c, _ = chi2(m)
    if best is None or c < best[0]: best = (c, float(m.w_m0() / h / h))
res["lcdm_scan_best"] = {"chi2": best[0], "Omega_m": best[1]}
print("best", best)
json.dump(res, open(out, "w"), indent=1)
