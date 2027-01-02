"""STOP-LIP-CAD: the stop block with and without its lip at friction 0.3, 0.25, 0.20, 0.15 -> lip.json. Model: brick.py (STOP-98A-CAP).

Same rubber, lug, bar and shots; mesh 15 x 24 x 22 (no lip under 0.3 also 10 x 16 x 14, the auditor's and STOP-98A-CAP's own solves). Friction is the same on the bar and on the lug's face.
'loose': the bar's end stands 0.2 mm from the lip instead of 0.04 (a print or a bar that came out small).
"Reads 65 MPa" is the bench sheet's pass line, item 7. Two ways to read it: 'dry' = the coupon was squeezed at friction 0.3 and only the block
is slippery (the careful one, quoted); 'same' = the coupon was as slippery as the block.
    python -m docs.fe.stop_block.lip run CASE [CASE ...]   |   python -m docs.fe.stop_block.lip post
Labels: simulated; rubber law and friction assumed; no hook in the model (it only helps, until spacer A stops it)."""
import json
import re
import sys

from docs.fe.stop_block import brick as K
from docs.fe.stop_block import post as P
from docs.fe.stop_block import squash as Q

N = (15, 24, 22)
MU = (0.3, 0.25, 0.2, 0.15)
tag = lambda m: f"{round(100 * m):02d}"
for m in MU[1:]:
    K.CASES[f"now_{tag(m)}"] = dict(mu=m, n=N)
    K.CASES[f"lip_{tag(m)}"] = dict(mu=m, n=N, toe=1.2)
    Q.CASES[f"coupon_lip{tag(m)}"] = dict(mat="printed", mu=m, h=0.8, coupon=1)
    K.CASES[f"coarse_{tag(m)}"] = dict(mu=m)               # no lip, 10 x 16 x 14: the fine mesh stops converging when the block slides out
for m in (0.2, 0.15):
    K.CASES[f"loose_{tag(m)}"] = dict(mu=m, n=N, toe=1.2, bar0=K.BAR0 + 0.17)
NAME = lambda kind, m: {"now": "fine", "lip": "toe_fine"}[kind] if m == 0.3 and kind in ("now", "lip") else f"{kind}_{tag(m)}"
E_LINE = 65.0


def main():
    out = {"_label": __doc__.split("Labels: ")[1].split('"""')[0].strip(), "coupon_reads_MPa": {}, "table": {}}
    ref = {m: P.coupon("coupon_printed" if m == 0.3 else f"coupon_lip{tag(m)}")["E_c_at_20pct"] for m in MU}
    out["coupon_reads_MPa"] = {str(m): round(v, 1) for m, v in ref.items()}
    for kind in ("now", "coarse", "lip", "loose"):
        for m in MU:
            if NAME(kind, m) not in K.CASES or not (Q.WORK / f"b_{NAME(kind, m)}" / "mesh.npz").exists():
                continue
            c = K.load(NAME(kind, m))
            if len(c[0]) < 3:
                continue
            r = {"solved_to_deg": float(c[0][-1]), "torque_Nmm": [round(float(v)) for v in c[1]]}
            if c[0][-1] < 13:                                      # stopped early: no energy to quote
                out["table"][NAME(kind, m) + f" (friction {m})"] = r
                print(kind, m, "stopped at", c[0][-1], r["torque_Nmm"])
                continue
            for how, e in (("dry", ref[0.3]), ("same", ref[m])):
                s = K.stop(NAME(kind, m), E_LINE / e, c)
                r[how] = {ld: {k: v[k] for k in ("holds_ratio", "ratio_ends_at", "stop_deg", "squash", "stretch", "bulge_in", "bulge_out") if k in v} for ld, v in s.items()}
            g = r["dry"]["600"]["holds_ratio"]
            r["reading_for_x1.25_MPa"] = round(1.25 * E_LINE / g, 1)
            out["table"][NAME(kind, m) + f" (friction {m})"] = r
            print(kind, m, "to", c[0][-1], {h: [(k, v["holds_ratio"], v.get("squash"), v.get("bulge_out")) for k, v in r[h].items()] for h in ("dry", "same")}, "x1.25 from", r["reading_for_x1.25_MPa"])
    (Q.HERE / "lip.json").write_text(re.sub(r"\[[^\[\]{}]*\]", lambda q: " ".join(q[0].split()), json.dumps(out, indent=1)) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        for n in sys.argv[2:]:
            Q.run(n) if n.startswith("coupon") else K.run(n)
    else:
        main()
