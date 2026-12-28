"""LEVER-MAGNET: room round the strip, the body's magnet and the hand bar's magnet, and the gap between the two magnets at the lever's real stop.

    python docs/cad/LEVER-MAGNET/room.py <mesh set folder with px2.glb>   -> room.json     (simulated on CAD triangles, nominal, frame B, mm)

The carriage, its pads, the mid arm and the lever go through the whole stroke (tools/pad_room.py's path), then the lever 0.45 deg past its folded place,
where its top edge meets the plates' lower edge (z 0). Strip and magnets are solids here, not in the mesh yet."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room as R  # noqa: E402

STRIP = ((-12.987, -8.187), (-4.5, 4.5), (2.4, 4.4))         # x, y, z
BODY_MAGNET = ((-9.887, 0.0), 3.0, (0.40, 2.40))         # centre x y, radius, z
BAR_TOP, BAR_DEPTH, MAGNET_T = -1.744, 2.2, 2.0          # bar's top at the pocket, folded; pocket depth; magnet
NEAR = 6.0


def to_strip(p):
    d = [np.maximum(np.maximum(a - p[:, i], p[:, i] - b), 0) for i, (a, b) in enumerate(STRIP)]
    return np.sqrt(sum(v * v for v in d))


def to_magnet(p):
    (x, y), r, (a, b) = BODY_MAGNET
    return np.hypot(np.maximum(np.hypot(p[:, 0] - x, p[:, 1] - y) - r, 0), np.maximum(np.maximum(a - p[:, 2], p[:, 2] - b), 0))


def main(folder):
    import trimesh
    s = trimesh.load(Path(folder) / "px2.glb")
    parts = {}
    for n in s.graph.nodes_geometry:
        t, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(t)
        parts[n] = np.asarray(m.triangles)
    ps = R.poses(0.5)
    F0 = R.frames(*R._PATH[-1])
    Fs = [(p, R.frames(*p)) for p in ps]
    zone = np.array([[x, z] for x in np.arange(-13, -6.5, 0.5) for z in np.arange(0, 5, 0.5)])
    rows = []
    for n, tri in parts.items():
        g = R.group(n)
        if "Oblong Slider" in n:
            c = tri.reshape(-1, 3).mean(0)[[0, 2]]
            g = min(("rear", "front", "closer"), key=lambda k: math.dist(F0[k][:2], c))
        moves = Fs if g != "static" else [((None, None), F0)]
        seen = np.concatenate([R.xf(zone, F[g], F0[g]) for _, F in moves])          # where the zone passes in the part's own stowed place
        seen = seen[np.unique(np.round(seen, 0), axis=0, return_index=True)[1]]
        P = R.sample(tri, 0.0, 12.0, seen, NEAR + 1.0)
        if not len(P):
            continue
        best = {"strip": (NEAR, None), "magnet": (NEAR, None)}
        for (rx, tilt), F in moves:
            q = np.c_[R.xf(P[:, [0, 2]], F0[g], F[g]), P[:, 1]][:, [0, 2, 1]]
            for k, f in (("strip", to_strip), ("magnet", to_magnet)):
                d = f(q)
                i = int(d.argmin())
                if d[i] < best[k][0]:
                    best[k] = (float(d[i]), dict(rear_pin_x=None if rx is None else round(float(rx), 2), at=q[i].round(2).tolist()))
        if best["strip"][1] or best["magnet"][1]:
            rows.append(dict(part=n, moves_with=g, strip=round(best["strip"][0], 2), strip_at=best["strip"][1], magnet=round(best["magnet"][0], 2), magnet_at=best["magnet"][1]))
    rows.sort(key=lambda r: min(r["strip"], r["magnet"]))
    # the lever's real stop: its top edge against z 0, ahead of x -4.92 the plates' lower edge drops into the bowl
    piv = np.array(R.PIVOT)
    top = np.concatenate([t.reshape(-1, 3) for n, t in parts.items() if n.startswith(("PlateArm", "ArmSpacer")) or "/PlateArm" in n or "/ArmSpacer" in n or "~PlateArm" in n])
    top = top[(top[:, 0] > -60) & (top[:, 2] > -8)][:, [0, 2]]

    def turn(p, a):
        c, sn = math.cos(a), math.sin(a)
        q = p - piv
        return np.c_[q[:, 0] * c - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * c] + piv
    lo, hi = 0.0, math.radians(2)
    for _ in range(50):
        m = (lo + hi) / 2
        q = turn(top, m)
        q = q[q[:, 0] < -4.92]
        lo, hi = (m, hi) if q[:, 1].max() < 0 else (lo, m)
    q = turn(top, lo)
    q = q[q[:, 0] < -4.92]
    hit = q[q[:, 1].argmax()]
    x0 = -9.906                                          # the bar's pocket
    gap = {}
    for depth in (BAR_DEPTH,):
        face = BAR_TOP - (depth - MAGNET_T)
        f = np.array([[x0 - 3, face], [x0, face], [x0 + 3, face]])
        a, b = f[:, 1], turn(f, lo)[:, 1]
        gap[str(depth)] = dict(folded=round(BODY_MAGNET[2][0] - a[1], 2), at_stop_least=round(BODY_MAGNET[2][0] - b.max(), 2),
                               at_stop_all_errors=round(BODY_MAGNET[2][0] - b.max() - 0.40, 2))
    rim = turn(np.array([[x0 - 3, BAR_TOP], [x0 + 3, BAR_TOP]]), lo)[:, 1].max()
    gap["bar's own metal to the body's magnet, at the stop"] = dict(nominal=round(BODY_MAGNET[2][0] - rim, 2), all_errors=round(BODY_MAGNET[2][0] - rim - 0.25, 2))
    o = dict(label="simulated on CAD triangles, nominal", mesh=Path(folder).name, poses=len(ps), near=rows[:22],
             lever_stop=dict(turns_deg=round(math.degrees(lo), 3), touches_at=hit.round(2).tolist()), magnet_gap=gap,
             errors_0p40="both magnets 0.1 thick, glue 0.05 under each, pocket 0.05 low, bar 0.05 high in its screw holes; for the bar's own metal only the body's magnet counts (0.25)")
    (HERE / "room.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in o.items() if k != "near"}, indent=1))
    for r in rows[:22]:
        print(r["part"], r["moves_with"], r["strip"], r["strip_at"], r["magnet"], r["magnet_at"])


if __name__ == "__main__":
    main(sys.argv[1])
