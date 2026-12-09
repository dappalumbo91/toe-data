"""fsot_rebuild BBN grid: one PRyMordial run per config (subprocess). Same runner as toe-data vendor/bbn-prymordial/grid.py,
plus PRyMordial's own multiplicative knob NP_delta_<reaction> (rate = median * (1 + NP_delta), NP_nuclear_flag True).
Usage: python rebuild_grid.py <out.json>   (cwd for runs: a PRyMordial checkout with the two YLi6/YHe3 print lines, see SOURCES.md)"""
import json, subprocess, sys
PRYM = "/workspace/toe-audit/bbn/PRyM-li6"
PY = "/workspace/toe-audit/bbn/venv/bin/python"
RUN = r'''
import sys, json, re, io, contextlib
cfg = json.loads(sys.argv[1])
import PRyM.PRyM_init as I
I.verbose_flag = True; I.smallnet_flag = False; I.julia_flag = False
I.tau_n = cfg["tau"] * I.second
if "wb" in cfg:
    I.Omegabh2 = cfg["wb"]; I.eta0b = I.Omegabh2_to_eta0b * I.Omegabh2
else:
    I.eta0b = cfg["eta"]; I.Omegabh2 = I.eta0b / I.Omegabh2_to_eta0b
I.DeltaNeff = cfg["dN"]
I.nacreii_flag = cfg.get("nacre", False); I.ReloadKeyRates()
for k, v in cfg.get("p", {}).items():
    I.NP_nuclear_flag = True; setattr(I, "p_" + k, v)
for k, v in cfg.get("mult", {}).items():
    I.NP_nuclear_flag = True; setattr(I, "NP_delta_" + k, v - 1.0)
import PRyM.PRyM_main as M
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    r = M.PRyMclass().PRyMresults()
t = buf.getvalue()
g = lambda n: float(re.search(r"^" + n + r" =\s+(\S+)", t, re.M).group(1))
out = dict(cfg=cfg, eta0b=I.eta0b, Omegabh2=I.Omegabh2, Omegabh2_to_eta0b=I.Omegabh2_to_eta0b, Neff=float(r[0]), YP_BBN=float(r[4]),
           DH=float(r[5])*1e-5, He3H=float(r[6])*1e-5, Li7H=float(r[7])*1e-10, Yp=g("Yp"), YLi7=g("YLi7"), YBe7=g("YBe7"), YLi6=g("YLi6"))
out["Be7_share"] = out["YBe7"] / (out["YLi7"] + out["YBe7"]); out["Li6H"] = out["YLi6"] / out["Yp"]
print("RESULT " + json.dumps(out))
'''
DN = 0.0007456832; TAU = 878.4
WB_LEAF = 0.02246162141864744       # FSOT omega_b leaf |S_cosm|(1-S_chem), pinned engine AEB2AD
ETA_LEAF = 6.139749535425554e-10    # FSOT eta leaf POOF^11/(pi*gamma)
cfgs = {"wb_leaf": dict(wb=WB_LEAF), "wb_leaf_nacreii": dict(wb=WB_LEAF, nacre=True), "eta_leaf": dict(eta=ETA_LEAF)}
for k in (2.0, 3.0, 4.0, 6.0, 10.0):
    cfgs[f"Be7nLi7p_x{k:g}"] = dict(eta=ETA_LEAF, mult={"Be7nLi7p": k})
for k in (10.0, 100.0, 300.0, 1000.0):
    cfgs[f"Be7daap_x{k:g}"] = dict(eta=ETA_LEAF, mult={"Be7daap": k})
    cfgs[f"Be7naa_x{k:g}"] = dict(eta=ETA_LEAF, mult={"Be7naa": k})
for k in (0.5, 0.3, 0.25):
    cfgs[f"He3aBe7g_x{k:g}"] = dict(eta=ETA_LEAF, mult={"He3aBe7g": k})
res = {}
for name, c in cfgs.items():
    cfg = dict(dN=DN, tau=TAU); cfg.update(c)
    p = subprocess.run([PY, "-c", RUN, json.dumps(cfg)], cwd=PRYM, env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    line = [l for l in p.stdout.splitlines() if l.startswith("RESULT ")]
    if not line:
        print(name, "FAILED", p.stderr[-600:], flush=True); continue
    res[name] = json.loads(line[0][7:]); print(name, {x: res[name][x] for x in ("DH", "YP_BBN", "He3H", "Li7H")}, flush=True)
    json.dump(res, open(sys.argv[1], "w"), indent=1)
print("done")
