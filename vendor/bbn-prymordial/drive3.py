import json, subprocess
dN = "0.0007456832"
def run(lab, mode, val, nacre):
    p = subprocess.run(["../venv/bin/python", "../run_prym.py", lab, mode, repr(val), dN, "878.4", "0"], cwd="/workspace/toe-audit/bbn/PRyMordial",
                       env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin", "NACRE": nacre}, capture_output=True, text=True)
    r = json.loads(p.stdout.strip().splitlines()[-1]); print(r, flush=True); return r
out = []
for nacre in ("1",):
    tag = "nacreii" if nacre == "1" else "primat"
    for k in range(3 if nacre == "0" else 1):
        out.append(run(f"engine_eta_leaf_{tag}_rep{k}", "eta", 6.139749535425554e-10, nacre))
    out.append(run(f"planck_omega_b_{tag}", "wb", 0.02237, nacre))
    out.append(run(f"dh_route_{tag}", "eta", 5.979914953349941e-10, nacre))
    out.append(run(f"omega_m_h2_route_{tag}", "wb", 0.02648999395253719, nacre))
    out.append(run(f"engine_omega_b_leaf_{tag}", "wb", 0.02246162141864744, nacre))
json.dump(out, open("runs/results_nacreii.json", "w"), indent=1)
print("done")
