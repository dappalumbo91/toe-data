"""Lithium-pattern grid: one PRyMordial run per config in a subprocess; verbose output parsed for Yp, Yd, YHe3, YLi7, YBe7, YLi6."""
import json, subprocess, sys
RUN = r'''
import sys, json, re, io, contextlib
cfg = json.loads(sys.argv[1])
import PRyM.PRyM_init as I
I.verbose_flag = True; I.smallnet_flag = False; I.julia_flag = False
I.tau_n = cfg["tau"] * I.second
I.eta0b = cfg["eta"]; I.Omegabh2 = I.eta0b / I.Omegabh2_to_eta0b
I.DeltaNeff = cfg["dN"]
I.nacreii_flag = cfg.get("nacre", False); I.ReloadKeyRates()
for k, v in cfg.get("p", {}).items():
    I.NP_nuclear_flag = True; setattr(I, "p_" + k, v)
import PRyM.PRyM_main as M
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    r = M.PRyMclass().PRyMresults()
t = buf.getvalue()
g = lambda n: float(re.search(r"^" + n + r" =\s+(\S+)", t, re.M).group(1))
out = dict(cfg=cfg, Neff=float(r[0]), YP_BBN=float(r[4]), DH=float(r[5])*1e-5, He3H=float(r[6])*1e-5, Li7H=float(r[7])*1e-10,
           Yp=g("Yp"), YLi7=g("YLi7"), YBe7=g("YBe7"), YLi6=g("YLi6"))
out["Be7_share"] = out["YBe7"] / (out["YLi7"] + out["YBe7"]); out["Li6H"] = out["YLi6"] / out["Yp"]
print("RESULT " + json.dumps(out))
'''
ETA = 6.139749535425554e-10; DN = 0.0007456832; TAU = 878.4
base = dict(eta=ETA, dN=DN, tau=TAU)
cfgs = {"base": {}, "eta_5.5": dict(eta=5.5e-10), "eta_6.8": dict(eta=6.8e-10), "planck_eta": dict(eta=6.12375183213659e-10),
        "dh_route_eta": dict(eta=5.979914953349941e-10),
        "neff_m0.3": dict(dN=DN - 0.3), "neff_p0.3": dict(dN=DN + 0.3), "tau_877.75": dict(tau=877.75), "tau_879.4": dict(tau=879.4),
        "nacreii": dict(nacre=True)}
for rx in ("He3aBe7g", "Be7nLi7p", "Be7daap", "Li7paa", "dpHe3g", "Be7naa"):
    cfgs["p_" + rx + "_+1"] = dict(p={rx: 1.0})
cfgs["p_He3aBe7g_-1"] = dict(p={"He3aBe7g": -1.0})
res = {}
for k, c in cfgs.items():
    cfg = dict(base); cfg.update(c)
    p = subprocess.run([sys.executable, "-c", RUN, json.dumps(cfg)], cwd="/workspace/toe-audit/bbn/PRyM-li6",
                       env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    line = [l for l in p.stdout.splitlines() if l.startswith("RESULT ")]
    if not line:
        print(k, "FAILED", p.stderr[-800:], flush=True); continue
    res[k] = json.loads(line[0][7:]); print(k, {x: res[k][x] for x in ("DH", "YP_BBN", "He3H", "Li7H", "Be7_share", "Li6H")}, flush=True)
json.dump(res, open("/workspace/toe-audit/bbn/runs/li_grid.json", "w"), indent=1)
print("done")
