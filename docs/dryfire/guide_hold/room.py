"""GUIDE-HOLD: room round the changed guide while the carriage runs and stows. -> room.json

    python -m docs.dryfire.guide_hold.room

The carriage's parts (CAD's Load pose, lever stowed), its plastic sliders aside, are moved as one piece: rear pin along z 6, front pin back up the R17 arc about B(-15.19, 0), then
along z 17. The sliders turn to stay in the plates' slot, so its top edge (z 19.1) is their limit. Everything of them inside |y| 3.45 against the new underside (1 mm lower, x -171 to -13); the screws' tails against what runs outside |y| 7.5.
Simulated on CAD geometry."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from docs.dryfire.guide_hold import shapes as S
from docs.dryfire.hits import behind

HERE = Path(__file__).resolve().parent
REAR, FRONT, ARC, R = np.array([-19.18, 6.0]), np.array([1.34, -4.11]), np.array([-15.19, 0.0]), 17.0


def poses():
    d0 = FRONT - REAR
    L, a0 = float(np.hypot(*d0)), math.atan2(d0[1], d0[0])
    path = [ARC + (R + 0.0) * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(math.atan2(*(FRONT - ARC)[::-1]), math.pi / 2, 200)] + [np.array([x, 17.0]) for x in np.arange(-15.5, -168, -0.5)]
    for f in path:
        r = np.array([f[0] - math.sqrt(L**2 - (f[1] - 6.0)**2), 6.0])
        d = f - r
        yield r, math.atan2(d[1], d[0]) - a0


def main() -> None:
    sc = behind.scene()
    pm = json.loads((S.REPO / "px2_twin/web/3d/twin/partmap_px2_2026-12-25.json").read_text(encoding="utf-8"))["parts"]
    nodes = [n for n in pm["carriage"]["nodes"]]
    pts = {}
    for n in nodes:
        m = behind.part(sc, n)
        q = np.vstack([m.vertices, m.sample(40000)])
        pts[n] = q[np.abs(q[:, 1]) < 3.45][:, [0, 2]]
    best, now = (9e9, None, None), (9e9, None, None)
    for r, t in poses():
        c, s = math.cos(t), math.sin(t)
        for n, q in pts.items():
            if not len(q):
                continue
            p = (q - REAR) @ np.array([[c, s], [-s, c]]) + r
            for deeper, x0, x1 in ((S.DEEPER, -171.0, -13.0), (0.0, -172.14, -11.66)):
                # signed height under the underside, or distance to its ends
                k = p[:, 1] < 23.0
                if not k.any():
                    continue
                x, z = p[k, 0], p[k, 1]
                dx = np.maximum(np.maximum(x0 - x, x - x1), 0)
                dz = np.maximum(S.z_under(np.clip(x, x0, x1)) - deeper - z, 0)
                d = np.hypot(dx, dz)
                i = int(d.argmin())
                if deeper and d[i] < best[0]:
                    best = (float(d[i]), n, [round(float(x[i]), 1), round(float(z[i]), 2)])
                if not deeper and d[i] < now[0]:
                    now = (float(d[i]), n, [round(float(x[i]), 1), round(float(z[i]), 2)])
    nut = [round(math.hypot(x + 185.99, z - 16.0) - 13.44, 2) for x, z in ((-172.14, S.z_under(-172.14)), (-171.0, S.z_under(-171.0) - S.DEEPER))]
    out = dict(label="simulated on CAD geometry, mm", carriage_under_the_guide=dict(today=dict(gap=round(now[0], 2), part=now[1], at_x_z=now[2]), new=dict(gap=round(best[0], 2), part=best[1], at_x_z=best[2])),
               top_of_the_plates_slot_to_the_new_underside=dict(rear=round(S.z_under(-171.0) - S.DEEPER - 19.1, 2), front=round(S.z_under(-13.0) - S.DEEPER - 19.1, 2)), nut_when_it_turns=dict(today=nut[0], new_corner=nut[1]),
               screw=dict(length=6.0, plate_y=[3.5, 7.5], tail_y=7.4, tip_y=1.4, in_the_guide=2.0, hole_bottom_y=round(3.4 - S.HOLE_IN, 2), tail_y_when_backed_out_clear_of_the_guide=9.5, next_part_y=dict(left=10.0, right=10.5),
                          note="on the right the 0.5 mm liner lies on the plate the screw sits in (y -7.5 to -8.0): it gets a 2.2 mm hole there, on the left a key hole"),
               metal_round_the_screw_holes={str(x): dict(guide_below=round(z - S.D_HOLE / 2 - (S.z_under(x) - S.DEEPER), 2), strip_above=round(23.0 - z - 1.0, 2), strip_below=round(z - 1.0 - 19.1, 2)) for x, z in S.SCREW.items()},
               top_side="nothing above today's underside changes: bolt, vanes, string and the carriage's swing over the guide keep today's gaps")
    (HERE / "room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
