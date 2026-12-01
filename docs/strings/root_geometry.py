"""STR-10: the RearLimbHolder profile facing the limb's tension (+n) face, as used by draw_force's root option.

Run from the repository root:  python docs/strings/root_geometry.py

Slices RearLimbHolder-1 of the CAD-01 export pack data/cad_exports/2026-11-30_v1 (Load pose) at z 4.3
(mid-width of the lower left limb), with the mesh reader of docs/strings/fatigue_clamp_zone.py, and
prints the slice points that face the limb's +n face in the limb frame (s along the 15.000 deg straight
axis from the twin clamp point B(-286.43, 72.74), n normal to it). Lower envelope (smallest n at each
s), n as read: the flat reads n +2.502, 0.002 above the CAD's +2.500 (CAD-09 limb_root); root.py
places the flat at +2.500 and fits the blend as the rise above the read flat. The output is
the tuple REAR_HOLDER_MESH_SN in px2_twin/sims/draw_force/root.py; the script also checks that it is
identical. Provenance: nominal CAD geometry read from the display mesh (chordal error a few 0.01 mm).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "strings"))
sys.path.insert(0, str(ROOT))
import fatigue_clamp_zone as z  # noqa: E402

def rear_holder_sn() -> tuple[tuple[float, float], ...]:
    t = json.load(open(z.EXP / "transforms.json"))
    comps = t.get("components", t)
    d = np.array([math.cos(math.radians(15)), math.sin(math.radians(15))])
    nrm = np.array([-d[1], d[0]])
    sg = z.zslice(z.load(comps, "A. Riser-1/RearLimbHolder-1"), z.Z_SLICE)
    out = []
    for a, b in sg:  # segments facing the limb's +n face: n in (2.29, 4.7), s in (-60, -28)
        qa, qb = a - z.CLAMP_B, b - z.CLAMP_B
        sa, na, sb, nb = qa @ d, qa @ nrm, qb @ d, qb @ nrm
        if 2.29 < min(na, nb) and max(na, nb) < 4.7 and -60 < min(sa, sb) and max(sa, sb) < -28:
            out += [(sa, na), (sb, nb)]
    p = np.unique(np.round(np.array(out), 4), axis=0)
    env: dict[float, float] = {}
    for s, n in p:  # lower envelope
        k = round(float(s), 3)
        env[k] = min(env.get(k, np.inf), round(float(n), 3))
    return tuple((k, env[k]) for k in sorted(env))


def main():
    pts = rear_holder_sn()
    print("RearLimbHolder-1, slice z 4.3, export 2026-11-30_v1, limb frame (s, n) mm, nominal CAD geometry:")
    print(pts)
    from px2_twin.sims.draw_force.root import REAR_HOLDER_MESH_SN
    same = len(pts) == len(REAR_HOLDER_MESH_SN) and all(
        abs(a[0] - b[0]) < 1.5e-3 and abs(a[1] - b[1]) < 1.5e-3 for a, b in zip(pts, REAR_HOLDER_MESH_SN))
    print(f"{len(pts)} points; root.py REAR_HOLDER_MESH_SN has {len(REAR_HOLDER_MESH_SN)}; identical within 0.001 mm: {same}")


if __name__ == "__main__":
    main()
