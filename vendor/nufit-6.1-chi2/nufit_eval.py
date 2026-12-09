"""Evaluate NuFIT 6.1 (IC24 with SK, 'TByes') Delta-chi^2 tables at FSOT's PMNS point; extract the 1-D projections.
Usage: python nufit_eval.py <dir with v61.release-TByes-{NO,IO}.txt(.xz)> <out dir>"""
import json, lzma, math, sys, os
src, out = sys.argv[1], sys.argv[2]
P = {"sin2_23": 0.546946, "dm2_NO_31_e3": 2.519306, "dm2_IO_32_e3": -2.444060, "delta_deg": 196.901 - 360.0}
res = {"fsot_point": P, "tables": {}}
for o in ("NO", "IO"):
    f = os.path.join(src, f"v61.release-TByes-{o}.txt")
    text = open(f).read() if os.path.exists(f) else lzma.open(f + ".xz", "rt").read()
    blocks, cur = {}, None
    for l in text.split("\n"):
        if l.startswith("# ") and "projection" in l:
            cur = l[2:]; blocks[cur] = []
        elif cur and l.strip() and not l.startswith("#"):
            blocks[cur].append([float(x) for x in l.split()])
    k3 = [k for k in blocks if k.startswith("T23/DMA/DCP")][0]
    g = {(r[0], r[1], r[2]): r[3] for r in blocks[k3]}
    xs = sorted({k[0] for k in g}); ys = sorted({k[1] for k in g}); zs = sorted({k[2] for k in g})
    def br(v, a):
        i = max(j for j in range(len(a) - 1) if a[j] <= v); return a[i], a[i + 1], (v - a[i]) / (a[i + 1] - a[i])
    x0, x1, fx = br(P["sin2_23"], xs); y0, y1, fy = br(P["dm2_NO_31_e3"] if o == "NO" else P["dm2_IO_32_e3"], ys); z0, z1, fz = br(P["delta_deg"], zs)
    v = 0.0
    for X, wx in ((x0, 1 - fx), (x1, fx)):
        for Y, wy in ((y0, 1 - fy), (y1, fy)):
            for Z, wz in ((z0, 1 - fz), (z1, fz)):
                v += wx * wy * wz * g[(X, Y, Z)]
    one = {}
    for k, rows in blocks.items():
        if "/" not in k.split(" projection")[0]:
            one[k] = rows
            with open(os.path.join(out, f"v61_TByes_{o}_{k.split(' projection')[0]}_1d.tsv"), "w") as fh:
                fh.write("# " + k + "\n" + "\n".join(" ".join(repr(x) for x in r) for r in rows) + "\n")
    def at(name, x):
        rows = one[[k for k in one if k.startswith(name + " ")][0]]
        for a, b in zip(rows, rows[1:]):
            if a[0] <= x <= b[0]:
                t = (x - a[0]) / (b[0] - a[0]); return a[1] * (1 - t) + b[1] * t
    res["tables"][o] = {"dchi2_joint_T23_DMA_DCP_at_fsot": v, "global_min_in_file": min(r[3] for r in blocks[k3]),
                        "dchi2_1d_T23_at_fsot": at("T23", P["sin2_23"]), "dchi2_1d_DCP_at_fsot": at("DCP", P["delta_deg"]),
                        "dchi2_1d_DMA_at_fsot": at("DMA", P["dm2_NO_31_e3"] if o == "NO" else P["dm2_IO_32_e3"])}
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(out, "fsot_point_eval.json"), "w"), indent=1)
