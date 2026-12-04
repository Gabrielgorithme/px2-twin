"""TENS-OPT: BAL-04's after-shot model (BAL-03 lumped, loads to the end of the stop) re-run with the cable anchor moved.

For each anchor of docs/tens_opt/map.json (cable already re-set to 0.770 % at full draw there), the pick's preset is
loaded with secondary_post_B and delta_Ls replaced, and BAL-04's own `after_shot_pick._init/_run` solve 154 gr and dry
fire at EA 75 / 300 / 1200 kN. Nothing else changes (masses, EA band, nock kink: BAL-04's, assumed).
Everything simulated on assumed inputs.

    python docs/tens_opt/dryfire_anchor.py       -> docs/tens_opt/dryfire_anchor.json (named cases)
    python docs/tens_opt/dryfire_anchor.py map   -> docs/tens_opt/dryfire_map.json (every anchor of map.json)
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

# anchor (x, y) and the delta_Ls that re-sets the full-draw strain to 0.770 % there (docs/tens_opt/map.json)
CASES = {
    "today": ((-188.187, 27.677), 0.0),
    "rear_12": ((-200.0, 27.677), None),
    "out_7": ((-188.187, 35.0), None),
    "fwd_13": ((-175.0, 27.677), None),
    "rear_in_equal_Tp": ((-200.0, 20.0), None),
    "out_15": ((-188.187, 42.5), None),
    "H110": ((-189.0, 33.5), "cand"),
    "H115": ((-190.5, 38.5), "cand"),
    "H120": ((-197.0, 40.0), "cand"),
}
JOBS = [dict(kind="bal03", gr=154.0), dict(kind="bal03", gr=250.0), dict(kind="bal03", gr=400.0),
        dict(kind="bal03", gr=0.0),
        dict(kind="bal03", gr=0.0, ea=75.0), dict(kind="bal03", gr=0.0, ea=1200.0)]


def _dls(anchor, src="map"):
    """delta_Ls re-set at this anchor: map.json grid points, or candidates.json frontier picks (anchor_study)."""
    rows = json.loads((HERE / f"{'candidates' if src == 'cand' else 'map'}.json").read_text(encoding="utf-8"))["rows"]
    for r in rows:
        if abs(r["anchor"][0] - anchor[0]) < 1e-3 and abs(r["anchor"][1] - anchor[1]) < 1e-3:
            return r["dLs"]
    raise KeyError(anchor)


def _init_case(anchor, dls):
    import px2_twin.core.engine as eng
    from px2_twin.sims.shot_dynamics import after_shot_pick as asp

    orig = eng.load_preset

    def patched(name):
        d = orig(name)
        d.limbs_strings.secondary_post_B = (float(anchor[0]), float(anchor[1]))
        d.limbs_strings.delta_Ls_mm = float(dls)
        return d

    eng.load_preset = patched
    asp._CTX.clear()
    asp._init()
    eng.load_preset = orig
    return asp


def _case(name):
    anchor, dls = CASES[name] if isinstance(name, str) else (tuple(name), None)
    dls = _dls(anchor) if dls is None else (_dls(anchor, "cand") if dls == "cand" else dls)
    t = time.time()
    asp = _init_case(anchor, dls)
    runs = [asp._run(j) for j in JOBS]
    return dict(case=name if isinstance(name, str) else None, anchor=list(anchor), dLs=dls, e_shot_J=asp._CTX["e"], ref=asp._CTX["ref"],
                runs=[dict(gr=r["gr"], ea=r.get("ea", 300.0), v=r["v"], peaks=r["peaks"], res=r["res"]) for r in runs],
                secs=time.time() - t)


def main():
    t0 = time.time()
    mode = sys.argv[1] if len(sys.argv) > 1 else "cases"
    if mode == "map":  # every anchor of map.json
        names = [tuple(r["anchor"]) for r in json.loads((HERE / "map.json").read_text(encoding="utf-8"))["rows"]]
    else:
        names = list(CASES)
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(_case, names))
    out = dict(note="BAL-03 lumped after-shot model (BAL-04's after_shot_pick) with the anchor moved and the cable "
                    "re-set to 0.770 %; simulated on assumed inputs (masses, EA, E 35).", cases=res,
               secs=time.time() - t0)
    (HERE / ("dryfire_map.json" if mode == "map" else "dryfire_anchor.json")).write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8",
                                              newline="\n")
    for c in res:
        print(c.get("case"), c["anchor"], round(c["e_shot_J"], 3), "full Tp/Ts %.1f/%.1f" % (c["ref"]["full"]["Tp"], c["ref"]["full"]["Ts"]))
        for r in c["runs"]:
            print("   gr %g EA %g v %.1f Tp %.0f Ts %.0f axle %.0f clamp %.0f res %.4f" % (
                r["gr"], r["ea"], r["v"], r["peaks"]["Tp"], r["peaks"]["Ts"], r["peaks"]["axle"], r["peaks"]["clamp"], r["res"]))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
