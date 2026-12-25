"""STRETCH-ON step 1: trigger pull and self-hold at the new low latched force, nominal and with every tolerance at its worst.

Low end of the latched band: 331 N x 379.8 / 389.7 (DRAW-STRETCH, limb E 37) = 322.6 N. Method, bands, springs and corner
signs are TRIG-TOL-REAL's (docs/trig_tol_real/tol_real.py: vec, corner 'open' = the least hold and the lightest pull), but
the geometry is the build's latch spec as it stands (data/twin/builds/p2_pick_latch_spec.json, cut from the CAD of 12-25):
that spec now holds the R4 block, the sear at its CAD angle and the CAD stops, so nothing is swapped in or turned.

    python docs/strings/STRETCH-ON/trigger_low.py   -> docs/strings/STRETCH-ON/trigger_low.json
Simulated (2D latch_contact); bands, springs, friction assumed. Pull at r 38 mm.
"""
import json
import math
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for q in ("docs/trig_real_load", "docs/trig_selfhold", "docs/trig_tol_real"):
    sys.path.insert(0, str(ROOT / q))
sys.path.insert(0, str(ROOT))
import real_load as R  # noqa: E402
import selfhold as H  # noqa: E402
import tol_real as T  # noqa: E402

RAW = ROOT / "scratch" / "stretchon" / "trigger"
H.RAW = T.RAW = R.RAW = RAW
F_NEW = 331.0 * 379.8 / 389.7
SPEC = ROOT / "data/twin/builds/p2_pick_latch_spec.json"
# TRIG-TOL-REAL 'open' corner (its 'light' corner has the same signs: sensitivity table in tol_real.json)
SIGN = {"nose_x": -1, "nose_z": 1, "axle_x": 1, "axle_z": 1, "blk_n": 1, "blk_t": -1, "sear_x": 1, "sear_z": 1,
        "trig_x": -1, "trig_z": -1}


def face_dirs():
    """Unit normal (block face to roller) and tangent, B axes, at the latched contact of today's spec."""
    s = json.loads(SPEC.read_text(encoding="utf-8"))
    st, S, P = s["cad_contact"]["sear_trigger"], s["pivots_B"]["sear"], s["pivots_B"]["trigger"]
    r = H.rot(st["dowel"]["c_rel_sear_B"], -2.63)
    c = st["blade"]["chain_rel_trigger_B"][0]["c"]
    v = [S[0] + r[0] - P[0] - c[0], S[1] + r[1] - P[1] - c[1]]
    m = math.hypot(*v)
    n = [v[0] / m, v[1] / m]
    return n, ([-n[1], n[0]] if n[0] > 0 else [n[1], -n[0]])


T.face_dirs = face_dirs


def case(tag, F, col, rest, tol):
    c = H.cadcase(f"{tag}_{F:.0f}_{col}_r{rest:+.2f}", F, T.COL[col]["mu"], rest, tol=tol, v="1225",
                  **{k: v for k, v in T.COL[col].items() if k != "mu"})
    c["geo"] = "twin"                       # today's spec: sear angle and stops already the CAD's
    del c["sear_max"], c["nut_max"]
    return c


def job(o):
    H.RAW = T.RAW = R.RAW = RAW
    return H.job(o)


def main():
    from concurrent.futures import ProcessPoolExecutor
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin import build as B
    RAW.mkdir(parents=True, exist_ok=True)
    d = B.load_definition("p2_sized")
    (RAW / "p2_sized_inputs.pkl").write_bytes(pickle.dumps({"design": B.build_design(d), "cad": load_snapshot(B._v(d, "cad_snapshot"))}))
    worst = T.vec({k: SIGN[k] * b for k, b in T.BAND.items()})
    draw = T.draws()["sh14"]                # the worst of TRIG-TOL-REAL's 28 random draws, both for hold and pull
    cases = [case(t, F, c, r, tol) for F in (331.0, F_NEW) for r in (-0.80, -0.90, -1.00, -1.10) for c in ("mu005", "mu030")
             for t, tol in (("nom", None), ("sh14", draw), ("worst", worst))]
    for o in cases:
        T.make_spec(o)
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = []
        for r in ex.map(job, cases):
            H.line(r)
            rows.append(r)
    keep = ("pull_r38_N", "pull_governing_N", "R6_deg", "hold_latch_deg", "break_deg", "captured", "released", "error")
    out = {"label": __doc__.strip().splitlines()[-1], "F_low_old_N": 331.0, "F_low_new_N": round(F_NEW, 1),
           "rows": {r["name"]: {k: (round(r[k], 3) if isinstance(r[k], float) else r[k]) for k in keep if k in r} for r in rows}}
    (HERE / "trigger_low.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
