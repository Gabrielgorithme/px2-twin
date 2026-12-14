"""SEAR-7075: latch-twin rows with the sear's elastic compliance, 4140 against 7075-T6 plates, and with pivot-bore wear.

The 2D latch twin (TRIG-CHK1 / TRIG-FIX machinery, docs/trigger_fix/trigfix.py) treats the sear as rigid. Here the
FE deflection of the loaded sear (docs/sear_7075/sear7075_fe.json, FE-TRIG sub-model) is put into the twin as a fixed
geometry offset at the latched load: the nose dowel and the roller axle move, relative to the pivot pin, by the FE's
mean displacement (tol_nose_dowel_B, tol_tail_dowel_B, frame B x/z). 600 N cases use the 600 N mu 0.30 FE, 517 N cases
the 517 N mu 0.30 FE; the mu 0.05 cases reuse those (load ratio and direction of mu 0.30: assumed, conservative since
N_ns is lower at mu 0.05). Pivot-bore wear: the whole sear shifted by h along the applied-load direction on the sear
(the bore wears on the loaded side), via the pivot offset _piv. B2 = SEAR-BEARING's Ø7 roller variant.

    python docs/sear_7075/sear7075_twin.py run | table
"""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as T  # noqa

OUT = ROOT / "audit_out" / "sear_7075" / "twin.jsonl"
TABLE = Path(__file__).resolve().parent / "sear7075_twin_table.json"
FE = json.loads((Path(__file__).resolve().parent / "sear7075_fe.json").read_text())["cases"]
CASES = [(0.30, 600.0, 0.005), (0.30, 517.0, 0.005), (0.05, 600.0, 0.001), (0.05, 517.0, 0.001)]
WEAR_H = (0.01, 0.03)          # mm of bore wear, docs/sear_7075/sear7075_checks.json wear rows


EBOUND = 210000.0 / 71700.0    # 7075 upper bound: all of the steel sear's relative deflection scaled by the E ratio


def offsets(mat, F):
    if mat == "7075b":
        o = offsets("4140", F)
        return {k: [round(v * EBOUND, 5) for v in vv] for k, vv in o.items()}
    key = f"{mat}_{'600' if F == 600.0 else '517'}_mu030"
    scale = 1.0
    if key not in FE:        # linear model: the 517 N deflection is the 600 N one x N_ns ratio
        key, scale = f"{mat}_600_mu030", 872.3 / 1012.4
    c = {k: [v * scale for v in vv] for k, vv in FE[key]["u_mean_xz_mm"].items()}
    pin = c["pivot_pin"]
    rel = lambda k: [round(c[k][0] - pin[0], 5), round(c[k][1] - pin[1], 5)]
    return {"tol_nose_dowel_B": rel("nose_dowel"), "tol_tail_dowel_B": rel("roller_axle")}


def load_dir():
    a = FE["4140_600_mu030"]["equilibrium"]["applied_N"]
    n = math.hypot(a[0], a[2])
    return a[0] / n, a[2] / n


def tasks(skip=()):
    t = []
    for mu, F, ms in CASES:
        t.append((f"rigid_st{ms:.3f}", {"_mu_st": ms}, mu, F, False, "eye40"))
        for mat in ("4140", "7075b", "7075"):
            if mat == "7075" and "7075_600_mu030" not in FE:
                continue
            t.append((f"{mat}_st{ms:.3f}", {**offsets(mat, F), "_mu_st": ms}, mu, F, False, "eye40"))
    ux, uz = load_dir()
    for h in WEAR_H:
        piv = {"nut": [0, 0], "sear": [round(h * ux, 5), round(h * uz, 5)], "trigger": [0, 0]}
        t.append((f"7075b_wear{h:.2f}_st0.005", {**offsets("7075b", 517.0), "_piv": piv, "_mu_st": 0.005},
                  0.30, 517.0, False, "eye40"))
    for F in (600.0, 517.0):
        t.append(("B2rigid_st0.005", {"tail_dowel_d_mm": 7.0, "_mu_st": 0.005}, 0.30, F, False, "eye40"))
        t.append(("B2_4140_st0.005", {"tail_dowel_d_mm": 7.0, **offsets("4140", F), "_mu_st": 0.005}, 0.30, F, False, "eye40"))
        if "7075_600_mu030" in FE:
            t.append(("B2_7075_st0.005", {"tail_dowel_d_mm": 7.0, **offsets("7075", F), "_mu_st": 0.005}, 0.30, F, False, "eye40"))
        t.append(("B2_7075b_st0.005", {"tail_dowel_d_mm": 7.0, **offsets("7075b", F), "_mu_st": 0.005}, 0.30, F, False, "eye40"))
    return [x for x in t if not any(x[0].startswith(k) for k in skip)]


if __name__ == "__main__":
    if sys.argv[1] == "run":
        T.run_parallel(tasks(), OUT)
    elif sys.argv[1] == "run_steel":      # the rows that need no 7075 FE (started while the 7075 solves ran)
        T.run_parallel([t for t in tasks(skip=("7075_",)) if not t[0].startswith("7075_")], OUT)
    elif sys.argv[1] == "table":
        T.GROOVE_S, T.GROOVE_HALF = 0.25, 3.0
        arms = T.finger_arms()
        rows = []
        for l in OUT.read_text().splitlines():
            r = json.loads(l)
            if "error" in r:
                print(r["case"], r["error"]); continue
            o = T.rules(r, arms)
            keep = {k: o[k] for k in o if isinstance(o[k], (list, tuple)) and len(o[k]) == 2}
            row = {"case": r["case"], "F_N": r["F_case"], "mu": r["mu"], "mu_st": r["mu_st"],
                   "dev": {k: v for k, v in r["dev"].items() if k != "_mu_st"},
                   "capture": keep["capture"][1], "release": keep["release"][1],
                   "R1": keep.get("R1", [None])[0], "R3_mm": keep.get("R3", [None])[0], "R4_mm": keep.get("R4", [None])[0],
                   "R6_deg": keep.get("R6", [None])[0], "R7_deg": keep.get("R7", [None])[0],
                   "R8_upper_N": keep["R8"][0]["upper_N"], "R8_lower_N": keep["R8"][0]["lower_N"],
                   "fails": [k for k, v in keep.items() if not v[1]]}
            rows.append(row)
        rows.sort(key=lambda x: (-x["F_N"], -x["mu"], x["case"]))
        for row in rows:
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items() if k != "dev"})
        TABLE.write_text(json.dumps({"provenance": "simulated (2D latch twin, true runs) with the FE sear deflection as "
                                     "a fixed offset at the latched load (assumed method); finger band and roller "
                                     "friction assumed", "rows": rows}, indent=1, default=str) + "\n",
                         encoding="utf-8", newline="\n")
