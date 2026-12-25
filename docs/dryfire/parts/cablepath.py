"""DRYFIRE-PARTS: the load cables over the whole twin cycle, today and with their knob end 1 mm higher: closest other part (`simulated`).

The cable's own line of each sample is raised by RISE at the knob, fading linearly to 0 at the cam; its radius 1.5 is taken off.

    python -m docs.dryfire.parts.cablepath      -> cablepath.json"""
from __future__ import annotations

import json
from argparse import Namespace

import numpy as np

from docs.dryfire.parts import geom as G
from docs.dryfire.parts.tens import CASES, PICK, HERE
from docs.tens_resolve.slot_nose import clearance as C

RISE = CASES[PICK].get("zg", 20.0) - 20.0
SKIP = ("CableKnob#", "Tensioner#", "LoadCable", "LoadPrimary", "M6", "LeftCam", "RightCam")      # what the cable is made to touch, and the cords


def line(p, n=60):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.c_[[np.interp(np.linspace(0, s[-1], n), s, p[:, i]) for i in range(3)]].T


def main():
    from tools import twin_motion_check as tm
    from tools.fe.twin import part_mesh
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, _ = tm._mesh_files(None, "p2_pick")
    owner = {n: pid for pid, p in pm["parts"].items() for n in p["nodes"]}
    names = [p.get("node") or p.get("name") for p in json.loads((G.REPO / "data/meshes/px2_2026-12-21/parts.json").read_text(encoding="utf-8"))["parts"]]
    M = {n: part_mesh(n) for n in names if not n.startswith(SKIP)}
    best, ends = {}, []
    todo = list(range(0, len(P["samples"]), 6))
    for i in todo:
        s = P["samples"][i]
        for k, sh in (s.get("shapes") or {}).items():
            if not k.startswith("cable_secondary") or len(sh.get("points_B", [])) < 2:
                continue
            q = np.asarray(sh["points_B"], float)
            knob = np.array([G.F[0], G.F[1] * (1 if q[:, 1].mean() > 0 else -1)])
            q = line(q)
            d = np.linalg.norm(q[:, :2] - knob, axis=1)
            up = q.copy()
            up[:, 2] += RISE * np.clip(1 - (d - d.min()) / (d.max() - d.min()), 0, 1)
            ends.append([round(float(d.min()), 1), round(float(q[d.argmin(), 2]), 2), round(float(q[d.argmax(), 2]), 2)])
            for n, m in M.items():
                p = pm["parts"].get(owner.get(n), {})
                ride = p.get("ride_with")
                pose = (s.get("poses") or {}).get(owner.get(n))
                cad = p.get("cad_pose") if pose is not None else pm["parts"][ride]["cad_pose"] if ride else None
                pose = pose or ((s.get("poses") or {}).get(ride) if ride else None)
                for j, y in enumerate((q, up)):
                    if pose is not None:
                        y = tm._place(cad, pose, y)
                    b = best.setdefault(n, [[12.0, None], [12.0, None]])
                    v, at = C.dist(m, y, b[j][0])
                    if v < b[j][0]:
                        b[j] = [v, [i, f"{s['phase']}.{s['segment']}", k]]
    rows = sorted([[n, *[round(b[j][0] - 1.5, 2) for j in (0, 1)], b[1][1]] for n, b in best.items() if b[0][1] or b[1][1]], key=lambda r: r[2])
    o = dict(label="simulated, distances between cable line and twin meshes px2_2026-12-21", rise_mm=RISE, samples=len(todo), of=len(P["samples"]),
             cable_ends="closest point to the knob: distance, z; far end z", ends=[np.min(ends, 0).tolist(), np.max(ends, 0).tolist()], columns="part, gap today, gap raised, where", closest=rows[:14])
    (HERE / "cablepath.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o))


if __name__ == "__main__":
    main()
