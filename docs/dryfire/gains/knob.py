"""DRYFIRE-GAINS-DRAFT, cable knob: AS-SIZE-FE's knob model (docs/as_size_fe/knob_fe.py, unchanged supports and loads) with
the 90 deg countersink d mm higher: its rim is 12.6 - 2 d mm wide, the screw head sits d mm higher, and the lip between the
cable groove and the cone grows by d / sqrt(2). Both cord-pressure laws ("eye" rope wrap = main case, "eye_cos" = upper band).
The loads are combined exactly at 3481 N and at both ends of the clamp band (4.167-5.833 kN) in each run.

    python -m docs.dryfire.gains.knob <level> <d> [r_head]     -> knob.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "as_size_fe"))
LIP = "upper lip (groove flank to countersink, z > 2.0)"
CASES = [(p, t, n) for t, n in ((3.4811, "dry 3481"), (1.4157, "shot 1416")) for p in (4.167, 5.833)]


def main():
    import knob_fe
    level, d = int(sys.argv[1]), float(sys.argv[2])
    rh = min(float(sys.argv[3]) if len(sys.argv) > 3 else 5.9, 6.3 - d - 0.02)
    r = knob_fe.run(level, rh, d=d, pairs=CASES)
    out = HERE / "knob.json"
    db = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    row = {k: dict(MPa=v["regions"][LIP]["vm"], at=v["regions"][LIP]["at"], u=round(v["regions"][LIP]["vm"] / (460.0 if "dry" in k else 338.0), 3),
                   groove_side=[v["regions"]["lip, groove side"]["vm"], v["regions"]["lip, groove side"]["at"]],
                   under_head=[v["regions"]["cone under the head (contact)"]["vm"], v["regions"]["cone under the head (contact)"]["at"]],
                   lower_ring_MPa=max(v["regions"][q]["vm"] for q in v["regions"] if q.startswith("bore")),
                   groove_MPa=max(v["regions"][q]["vm"] for q in v["regions"] if q.startswith("groove")), cone_open=v["cone_area_open_fraction"])
           for k, v in r["combos"].items()}
    db[f"L{level} d{d:g} rh{rh:g}"] = dict(n_tet=r["n_tet"], secs=r["secs"], peak_mem_GB=r["peak_mem_GB"], cases=row)
    out.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"L{level} d{d:g} rh{rh:g}", {k: (v["u"], v["groove_side"], v["under_head"], v["lower_ring_MPa"], v["cone_open"]) for k, v in row.items() if "dry" in k}, r["secs"], r["peak_mem_GB"], flush=True)


if __name__ == "__main__":
    main()
