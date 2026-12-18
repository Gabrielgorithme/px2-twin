"""SEAR-CAD A6, second variant: the trigger rest re-set per build on the existing eccentric bushes (TRIG-STOCK, Gabriel
12-17 "keep B"), by the measured break angle.

For every Wide draw run at the fixed rest (latch_cad.py rows), the rest is moved by d so that the creep (largest break
at 517 N mu 0.30) reads the bench target T; floor, R3 and creep move linearly with the rest, with the slopes from the
twin's nominal pair at two rests (nom:<design>:<r0> and nom:<design>:<r1>). The bench reads the break to +-0.1 deg, so
each build is checked at T - 0.1 (floor) and T + 0.1 (creep). A no-latch draw stays a failure (no rest fixes it:
session 1, draw 28 at -1.85 / -2.15).

    python docs/sear_cad/rest_per_draw.py <design> <r0> <r1> [T]  -> docs/sear_cad/rest_per_draw.json
Labels: rows simulated (latch twin); the linear rest law is hand on simulated pairs (estimate), checked by twin runs
at the set rest on the extreme draws (listed in the json once run).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "sear_bush"))
sys.path.insert(0, str(ROOT))
RAW = ROOT / "audit_out" / "sear_cad" / "rows_d2_7075.jsonl"
PAT = re.compile(r"(l2cad_v[-0-9.]+_c[-0-9.]+_s[-0-9.]+)_(d\d+_mu\d+)_rest([-+0-9.]+)(?:_mc(f\d+))?(?:_(.*))?")


def rows(design):
    import bush_twin as B
    out = {}
    for l in RAW.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        m = PAT.match(r["case_band"])
        if not m or m.group(1) != design:
            continue
        d, load, rest, mc, band = m.groups()
        key = (float(rest), band or "nom", mc)
        e = out.setdefault(key, {"fails": set()})
        if not r.get("captured", True):
            e["no_latch"] = True
            continue
        s = B.summary(r)
        if load == "d517_mu030":
            e["creep"] = s.get("R7_break_deg")
            e["cap_517"] = s.get("R8_upper_N")
        elif load == "d517_mu005":
            e["floor"] = s.get("R8_lower_N")
        elif load == "d600_mu030":
            e["cap_600"] = s.get("R8_upper_N")
        if s.get("R3_mm") is not None:
            e.setdefault("R3", []).append(s["R3_mm"])
        e["fails"].update(f for f in (s.get("fails") or []) if f not in ("R7", "R8", "R3"))
    return out


def main():
    design, r0, r1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    T = float(sys.argv[4]) if len(sys.argv) > 4 else 3.7
    R = rows(design)
    n0, n1 = R[(r0, "nom", None)], R[(r1, "nom", None)]
    dr = r1 - r0
    slope = {"creep": (n1["creep"] - n0["creep"]) / dr, "floor": (n1["floor"] - n0["floor"]) / dr,
             "R3": (min(n1["R3"]) - min(n0["R3"])) / dr}
    per, fails = {}, {"no_latch": [], "creep": [], "floor": [], "R3": [], "twin_other": []}
    for (rest, band, mc), e in sorted(R.items(), key=lambda kv: (kv[0][1], int(kv[0][2][1:]) if kv[0][2] else -1)):
        if rest != r0 or band != "wide":
            continue
        if e.get("no_latch"):
            per[mc] = {"no_latch": True}
            fails["no_latch"].append(mc)
            continue
        if e.get("creep") is None or e.get("floor") is None:
            continue
        d = (T - e["creep"]) / slope["creep"]          # rest change (deg, + = trigger further forward / pulled)
        r3 = [x + slope["R3"] * d for x in e["R3"] if x < 2.0]   # R3 > 2 mm: the twin's vertex fallback (session 3)
        lo = (T - 0.1 - e["creep"]) / slope["creep"]
        fl = e["floor"] + slope["floor"] * lo
        row = {"rest_set_deg": round(r0 + d, 3), "creep_at_T+0.1": round(T + 0.1, 2), "floor_at_T-0.1_N": round(fl, 2),
               "R3_at_T_mm": [round(min(r3), 3), round(max(r3), 3)] if r3 else None,
               "fixed_rest": {"creep": e["creep"], "floor": e["floor"]}, "twin_other": sorted(e["fails"])}
        per[mc] = row
        if T + 0.1 > 4.0:
            fails["creep"].append(mc)
        if fl < 15.0:
            fails["floor"].append(mc)
        if r3 and (min(r3) < 0.8 or max(r3) > 1.0):
            fails["R3"].append(mc)
        if e["fails"]:
            fails["twin_other"].append(mc)
    good = [v for v in per.values() if not v.get("no_latch")]
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "design": design, "fixed_rest_deg": r0,
           "nominal_pair": {str(r0): {k: n0.get(k) for k in ("creep", "floor", "R3", "cap_600")},
                            str(r1): {k: n1.get(k) for k in ("creep", "floor", "R3", "cap_600")}},
           "slopes_per_deg_rest": {k: round(v, 4) for k, v in slope.items()}, "target_break_deg": T,
           "bench_reading_deg": 0.1, "draws": len(per), "fails": fails,
           "floor_min_N": min(v["floor_at_T-0.1_N"] for v in good) if good else None,
           "R3_range_mm": [min(v["R3_at_T_mm"][0] for v in good if v["R3_at_T_mm"]),
                           max(v["R3_at_T_mm"][1] for v in good if v["R3_at_T_mm"])] if good else None,
           "rest_set_range_deg": [min(v["rest_set_deg"] for v in good), max(v["rest_set_deg"] for v in good)] if good else None,
           "per_draw": per}
    (HERE / "rest_per_draw.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "per_draw"}, indent=1))


if __name__ == "__main__":
    main()
