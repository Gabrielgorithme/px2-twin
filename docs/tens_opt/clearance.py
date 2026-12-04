"""TENS-OPT follow-up: clearances of the new Tensioner wing and of the knob hardware swept along the new slot, against
every other part of the CAD export pack (data/cad_exports/2026-11-30_v1), in plan, z band by z band.

- static parts: Load and Preload configurations (strings, the Tensioner, both CableKnobs and their M6 stacks left out);
- the cocking mechanism (lever, midarm, carriage, pin hardware): stowed, at full draw and at the rear stop, placed by
  CAD-10's mech.py from CAD-02's snapshot (derived from CAD geometry, not a SolidWorks solve).
Bodies checked (both sides; -Y is the mirror about the Tensioner's centre y -0.05):
  wing plate, new outline, z 12.9-18.0 (and today's, for reference); the root fill under the joggle, z 12.9-17.9;
  knob flange R 7.5 swept along the slot path, z 18.0-22.0 (CableKnob);
  washer/nut R 6.0 swept along the slot path, z 6.4-12.9 (M6 stack under the wing).
Distances are plan distances between the band footprints (sections every 0.5 mm in z, band ends included).

    python docs/tens_opt/clearance.py   -> docs/tens_opt/clearance.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from shapely.affinity import scale
from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wing_geom as W  # noqa: E402

sys.path.insert(0, str(W.CAD10))
from load import parts, section, world  # noqa: E402

SKIP = ("Tensioner", "CableKnob", "M6x16 Countersunk", "M6 Washer", "M6 Nut", "String", "string")
Y_MID = -0.05


def mirror(g):
    return scale(g, 1.0, -1.0, origin=(0.0, Y_MID))


def bodies():
    outline, slot = W.new_outline()
    path = W.new_slot_path()
    today, _ = W.today_outline()
    return {"today's wing plate (reference), z 12.9-18.0": ((12.9, 18.0), today),
            "wing plate z 12.9-18.0": ((12.9, 18.0), outline),
            "root fill under the joggle (y >= 13.5 with its R1.0 edge), z 12.9-17.9":
                ((12.9, 17.9), box(W.ROOT_X[0], W.FILL_Y - 1.0, -199.5, W.ROOT_Y)),
            "knob flange R7.5 swept, z 18.0-22.0": ((18.0, 22.0), path.buffer(7.5, 64)),
            "washer / nut R6.0 swept, z 6.4-12.9": ((6.4, 12.9), path.buffer(6.0, 64))}


def footprint(tri, zlo, zhi, step=0.5):
    a, b = tri[:, :, 2].min(), tri[:, :, 2].max()
    lo, hi = max(a + 1e-4, zlo), min(b - 1e-4, zhi)
    if hi < lo:
        return None
    zs = sorted(set([float(z) for z in np.arange(lo, hi, step)] + [float(hi)]))
    g = unary_union([section(tri, z).buffer(0) for z in zs])
    return None if g.is_empty else g


def main():
    B = bodies()
    sys.path.insert(0, str(W.CAD10))
    from mech import FD, placed
    mech_names = set(FD["transforms"])
    sets = {}
    for cfg in ("Load", "Preload"):
        sets[f"static, {cfg}"] = {n: world(n, cfg) for n in parts(cfg)
                                  if not any(s in n for s in SKIP) and n not in mech_names}
    for pose in ("stow", "full_draw", "rear_stop"):
        sets[f"mechanism, {pose}"] = {n: placed(n, pose) for n in mech_names}
    out = {}
    for bname, ((zlo, zhi), g) in B.items():
        out[bname] = {}
        for side, gg in (("+Y", g), ("-Y", mirror(g))):
            best = None
            for sname, S in sets.items():
                for n, tri in S.items():
                    w = tri.reshape(-1, 3)
                    if w[:, 2].max() < zlo or w[:, 2].min() > zhi:
                        continue
                    bx = gg.bounds
                    if (w[:, 0].min() > bx[2] + 30 or w[:, 0].max() < bx[0] - 30 or w[:, 1].min() > bx[3] + 30
                            or w[:, 1].max() < bx[1] - 30):
                        continue
                    fp = footprint(tri, zlo, zhi)
                    if fp is None:
                        continue
                    d = gg.distance(fp)
                    if best is None or d < best["gap_mm"]:
                        best = dict(gap_mm=round(float(d), 2), part=n, set=sname)
            out[bname][side] = best
            print(bname, side, best, flush=True)
    (HERE / "clearance.json").write_text(json.dumps(dict(note=__doc__.split("\n\n")[0], results=out), indent=1) + "\n",
                                         encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
