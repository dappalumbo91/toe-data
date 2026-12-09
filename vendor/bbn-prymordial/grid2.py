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
cfgs = {"eta_2.0": dict(eta=2.0e-10), "eta_2.5": dict(eta=2.5e-10), "eta_3.0": dict(eta=3.0e-10), "eta_9.0": dict(eta=9.0e-10)}
res = {}
for k, c in cfgs.items():
    cfg = dict(base); cfg.update(c)
    p = subprocess.run([sys.executable, "-c", RUN, json.dumps(cfg)], cwd="/workspace/toe-audit/bbn/PRyM-li6",
                       env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    line = [l for l in p.stdout.splitlines() if l.startswith("RESULT ")]
    if not line:
        print(k, "FAILED", p.stderr[-800:], flush=True); continue
    res[k] = json.loads(line[0][7:]); print(k, {x: res[k][x] for x in ("DH", "YP_BBN", "He3H", "Li7H", "Be7_share", "Li6H")}, flush=True)
json.dump(res, open("/workspace/toe-audit/bbn/runs/li_grid_lowEta.json", "w"), indent=1)
print("done")
