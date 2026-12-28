"""MAGNET-DISC: room round the block and the disc under it over the whole stroke, the magnets' gap at the lever's hard stop, and the steel within 15 mm.

    python docs/cad/MAGNET-DISC/room.py [mesh set folder with px2.glb]     -> room.json

LEVER-MAGNET's method (its room.py: the carriage, pads, mid arm and lever through the path of tools/pad_room.py). Simulated on CAD triangles, rigid.
"nominal": block on its pocket's lower wall, disc under it. "every error": block and disc at every end of their play at once, both 0.1 bigger, disc glued 0.5 off."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import block_shape as D  # noqa: E402
from tools import pad_room as R  # noqa: E402

REACH = 15.0
XC, XU, Z0, Z1 = D.BLOCK["x"], D.UNDER["x"], *D.POCKET["z"]
B, U = D.BLOCK, D.UNDER
# block: half sizes along x and y, z from, z to; disc under it: radius, z from, z to; about x XC and XU, y 0
NOMINAL = {"block": (B["w"] / 2, B["length"] / 2, Z0, Z0 + B["t"]), "disc": (U["d"] / 2, Z0 - U["t"], Z0)}
ERRORS = {"block": (B["w"] / 2 + 0.25, B["length"] / 2 + 0.25, Z0, Z1), "disc": (U["d"] / 2 + 0.55, Z0 - U["t"] - 0.1, Z1 - B["t"] + 0.1)}
BAR_TOP, BAR_DEPTH, MAGNET_T, BAR_X = -1.744, 2.2, 2.0, -9.906


def far(p, c):
    if len(c) == 3:
        r, a, b = c
        side = np.maximum(np.hypot(p[:, 0] - XU, p[:, 1]) - r, 0)
    else:
        w, h, a, b = c
        side = np.hypot(np.maximum(np.abs(p[:, 0] - XC) - w, 0), np.maximum(np.abs(p[:, 1]) - h, 0))
    return np.hypot(side, np.maximum(np.maximum(a - p[:, 2], p[:, 2] - b), 0))


def main(folder):
    import trimesh
    s = trimesh.load(Path(folder) / "px2.glb")
    parts = {}
    for n in s.graph.nodes_geometry:
        t, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(t)
        parts[n] = np.asarray(m.triangles)
    F0 = R.frames(*R._PATH[-1])
    ps = R.poses(0.5)
    Fs = [(p, R.frames(*p)) for p in ps]
    zone = np.array([[x, z] for x in np.arange(XC - 5, XC + 5.5, 1.0) for z in np.arange(Z0 - 2, Z1 + 0.5, 1.0)])
    rows = []
    for n, tri in parts.items():
        g = R.group(n)
        if "Oblong Slider" in n:
            c = tri.reshape(-1, 3).mean(0)[[0, 2]]
            g = min(("rear", "front", "closer"), key=lambda k: math.dist(F0[k][:2], c))
        moves = Fs if g != "static" else [((None, None), F0)]
        seen = np.concatenate([R.xf(zone, F[g], F0[g]) for _, F in moves])
        seen = seen[np.unique(np.round(seen, 0), axis=0, return_index=True)[1]]
        P = R.sample(tri, 0.0, 22.0, seen, REACH + 1.0)
        if not len(P):
            continue
        row = dict(part=n, moves_with=g)
        for w, S in (("nominal", NOMINAL), ("every_error", ERRORS)):
            best = (99.0, None, None)
            for (rx, _), F in moves:
                q = np.c_[R.xf(P[:, [0, 2]], F0[g], F[g]), P[:, 1]][:, [0, 2, 1]]
                for k, c in S.items():
                    d = far(q, c)
                    i = int(d.argmin())
                    if d[i] < best[0]:
                        best = (float(d[i]), k, dict(rear_pin_x=None if rx is None else round(float(rx), 1), at=q[i].round(2).tolist()))
            row[w] = round(best[0], 2)
            row[w + "_to"] = best[1]
            row.setdefault("where", best[2])
        if row["nominal"] < REACH:
            rows.append(row)
    rows.sort(key=lambda r: r["nominal"])
    ax = np.array([XC, 0, 2.4])
    trig = sorted((round(float(np.linalg.norm(t.reshape(-1, 3) - ax, axis=1).min()), 1), n) for n, t in parts.items()
                  if any(w in n for w in ("Nut", "Sear", "Trigger", "Spring", "spring", "Tension")))[:8]          # corners only: good to a few mm, all far away
    # the lever's hard stop, as LEVER-MAGNET: its top edge meets the plates' lower edge, z 0
    turn = math.radians(json.loads((HERE.parent / "LEVER-MAGNET/room.json").read_text())["lever_stop"]["turns_deg"])
    piv = np.array(R.PIVOT)

    def up(x, z):
        return (x - piv[0]) * math.sin(turn) + (z - piv[1]) * math.cos(turn) + piv[1]
    face = BAR_TOP - (BAR_DEPTH - MAGNET_T)
    low = Z0 - U["t"]                                                # the disc's lower face
    near = max(up(x, face) for x in (BAR_X - 3, BAR_X + 3))
    rim = max(up(x, BAR_TOP) for x in (XU - 3, XU + 3))
    gap = {"magnet to magnet, folded": round(low - face, 2), "magnet to magnet, at the stop": round(low - near, 2),
           "magnet to magnet, at the stop, every error": round(low - near - 0.40, 2),
           "bar's own metal to the disc, at the stop": round(low - rim, 2), "bar's own metal to the disc, at the stop, every error": round(low - rim - 0.25, 2),
           "if the glue ever let go and the disc sat on the bar's magnet: its top to the block, at the stop": round(Z0 - near - U["t"], 2)}
    o = dict(label="simulated on CAD triangles, rigid", mesh=Path(folder).name, poses=len(ps), lever_stop=gap,
             errors="0.40 and 0.25 as LEVER-MAGNET: both discs 0.1 thick, glue 0.05 under each, pocket 0.05 low, bar 0.05 high; for the bar's metal only the upper disc's share counts. Squash at the kick, 0.05 to 0.11 (its reduced model), comes off these as it did off today's",
             within_15_mm=rows, trigger_group_nearest_mm=trig)
    (HERE / "room.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(gap, indent=1))
    for r in rows:
        print(r["part"], r["moves_with"], r["nominal"], r["nominal_to"], r["every_error"], r["every_error_to"], r["where"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parents[2] / "data/meshes/px2_2026-12-27")
