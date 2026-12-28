"""SMALL-EDITS-CAD: the lever's full swing (stowed to the rear stop) with its mid arm and the carriage, on the CAD's own triangles.

    python docs/cad/SMALL-EDITS-CAD/swing.py <new.npz> [<old.npz>] -> swing.json     (simulated on CAD geometry, nominal, frame B, mm)

Everything turns in the (x, z) plane, so each part is cut at many |y| layers and the outlines are moved along tools/pad_room.py's path. For each pair
of parts that move differently: the least in-plane gap in a layer both occupy; overlap = area in a layer (mm2). Pads on their pins are left to
tools/pad_room.py. The nut and trigger stand at rest here; their own swing against the sear and the stop screw is in docs/cad/SMALL-PARTS/."""
import json
import sys
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely import affinity

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room as R  # noqa: E402

LAYERS = [s * y for y in np.arange(0.17, 14.6, 0.48) for s in (1, -1)]
NEAR = 2.0
CHANGED = ("PlateArm", "PlateMidarm", "3x27", "M3x8", "ArmSpacer", "Magnet", "Sear-", "Sear#", "MidPlateV2", "OutPlateV2", "BoltHold", "EccentricBush", "Trigger")


def group(n):
    s = n.replace("~", "/").split("/")[-1]
    if "A. Arm" in n:
        return "midarm" if s.startswith(R.MIDARM_PARTS) and not s.startswith("3x27") else "carriage" if s.startswith("5x33") else "static" if s.startswith("3x33") else "lever"
    return R.group(n)


def cuts(tri):
    """{layer index: outline} of one part"""
    m = trimesh.Trimesh(tri.reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3), process=False)
    m.merge_vertices(digits_vertex=4)
    lo, hi = m.bounds[0][1], m.bounds[1][1]
    out = {}
    for i, y in enumerate(LAYERS):
        if not lo < y < hi:
            continue
        s = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0])
        if not len(s):
            continue
        g = shapely.union_all(shapely.set_precision(shapely.linestrings(s[:, :, [0, 2]]), 1e-3))
        polys = shapely.get_parts(shapely.polygonize([g]))
        # polygonize also fills the holes: a hole has no metal on its inside, told by an even number of outlines round it
        keep = [p for p in polys if len(p.exterior.coords) and odd(p.representative_point(), s[:, :, [0, 2]])]
        out[i] = shapely.union_all(keep) if keep else g
    return out


def odd(p, s):
    a, b = s[:, 0], s[:, 1]
    c = (a[:, 1] > p.y) != (b[:, 1] > p.y)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[:, 0] + (p.y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    return int((c & (x > p.x)).sum()) % 2 == 1


def carried(g, frm, to):
    g = affinity.rotate(g, to[2] - frm[2], origin=frm[:2])
    return affinity.translate(g, to[0] - frm[0], to[1] - frm[1])


def ring(parts, step=1.0):
    """Least room of the arms' crank ring (R3.5 round the crank, |y| 6.55 to 7.5) to every part that does not turn with the lever."""
    F0 = R.frames(*R._PATH[-1])
    c0 = np.array([F0["midarm"][:2]])
    P = {n: (group(n), cuts(np.asarray(t, float))) for n, t in parts.items() if "Oblong" not in n and "IgliCoating" not in n and "A. Arm" not in n}
    lay = [i for i, y in enumerate(LAYERS) if 6.55 < abs(y) < 7.5]
    rows = {}
    for rx, tilt in R.poses(step):
        F = R.frames(rx, tilt)
        for n, (k, c) in P.items():
            p = shapely.Point(R.xf(R.xf(c0, F0["lever"], F["lever"]), F[k], F0[k])[0])
            for i in lay:
                if i in c:
                    g = p.distance(c[i]) - 3.5
                    if g < rows.get(n, (3.0,))[0]:
                        rows[n] = (g, round(float(rx), 1), round(float(tilt), 1), round(float(LAYERS[i]), 2))
    return {n.replace("~", "/"): dict(gap=round(v[0], 3), rear_pin_x=v[1], tilt=v[2], y=v[3]) for n, v in sorted(rows.items(), key=lambda q: q[1][0])}


def run(parts, step=3.0):
    ps = R.poses(step)
    F0, Fs = R.frames(*R._PATH[-1]), [(p, R.frames(*p)) for p in ps]
    P = {n: (group(n), cuts(np.asarray(t, float))) for n, t in parts.items() if "Oblong" not in n and "IgliCoating" not in n}
    best = {}
    # the folding handle is left out: the bow is cocked with it folded, 10.9 mm clear of the arm (docs/established/HANDLE-CAD-ASM.md); PX2 is saved with it down
    P = {n: v for n, v in P.items() if "A. Handles" not in n or any(k in n for k in ("BoltHold", "M2x", "Tensioner", "Handles-1~M3x8", "Handles-1/M3x8"))}
    new = {n for n in P if n.replace("~", "/").split("/")[-1].startswith(CHANGED) or "MidPlateV2" in n or "OutPlateV2" in n}
    box = {n: np.array([g.bounds for g in c.values()]) for n, (_, c) in P.items() if c}
    box = {n: (*b[:, :2].min(0), *b[:, 2:].max(0)) for n, b in box.items()}
    for (rx, tilt), F in Fs:
        M = {n: {i: carried(g, F0[k], F[k]) for i, g in c.items()} for n, (k, c) in P.items() if k != "static"}
        bm = {n: (shapely.union_all([shapely.box(*g.bounds) for g in c.values()]).bounds if c else None) for n, c in M.items()}
        for n in M:
            for m, (k, c) in P.items():
                if k == P[n][0] or (m in M and m <= n) or (n not in new and m not in new) or not M[n] or not c:
                    continue
                q, w = bm[n], bm[m] if m in M else box[m]
                if q[0] > w[2] + NEAR or w[0] > q[2] + NEAR or q[1] > w[3] + NEAR or w[1] > q[3] + NEAR:
                    continue
                for i, g in M[n].items():
                    h = M[m].get(i) if m in M else c.get(i)
                    if h is None:
                        continue
                    d = g.distance(h)
                    a = g.intersection(h).area if d == 0 else 0.0
                    o = best.get((n, m), (NEAR, 0.0, None))
                    if d < o[0] or a > o[1]:
                        best[(n, m)] = (min(d, o[0]), max(a, o[1]), dict(rear_pin_x=round(float(rx), 1), tilt=round(tilt, 1), y=round(LAYERS[i], 2)))
    return {f"{a} | {b}".replace("~", "/"): dict(gap=round(d, 3), overlap_mm2=round(o, 3), at=at) for (a, b), (d, o, at) in sorted(best.items(), key=lambda q: (q[1][0], -q[1][1]))}, len(ps)


def main():
    out = dict(label="simulated on CAD geometry, nominal, mm", layers=len(LAYERS))
    for tag, f in zip(("new", "old"), sys.argv[1:]):
        parts = dict(np.load(f))
        out[tag], out["poses"] = run(parts)
        out["ring_" + tag] = ring(parts)
    (HERE / "swing.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("ring", [(n, v["gap"]) for n, v in list(out["ring_new"].items())[:6]])
    old = out.get("old", {})
    for n, r in out["new"].items():
        o = old.get(n)
        if o is None or abs(o["gap"] - r["gap"]) > 0.02 or abs(o["overlap_mm2"] - r["overlap_mm2"]) > 0.02 or r["gap"] < 0.2:
            print(r["gap"], r["overlap_mm2"], "old", o and (o["gap"], o["overlap_mm2"]), n, r["at"])
    print("gone", [n for n in old if n not in out["new"]])


if __name__ == "__main__":
    main()
