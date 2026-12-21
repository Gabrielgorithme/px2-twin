"""PLATE-CORNER-FILLET step 1: the room for a floor fillet where the carriage plate's lane meets its head.

The fillet is a rolling-ball round of radius r on the inside corner lane face (|y| 8.1) / head wall, along the CAD chain
(edges 123, 124, 32 + 91 of the right plate STEP; the left plate's are its mirror image). Height above the lane face at
distance d from the wall: f(d) = r - sqrt(r^2 - (r - d)^2). Clipped by the plate outline, like the real cut.
Every other part of the twin mesh set (his 12-21 CAD, frame B) is swept past it in the carriage's own motion: rear pin on
z 6.0 from the rear stop (-183.52) to the front, front pin on the R17 stow arc about (-15.2097, 0) (CAD-STOW.md).
Gap = smallest distance from a sampled point of the round to a part; negative = the point is inside the part.
IgliCoating-5 (left side, |y| 7.5-8.0) is in the CAD but hidden, so the twin's GLB lacks it: it is the right side's
coating mirrored (reference.json: same part, same pose, y 8.0 / -7.5). A first pass over every part and the whole travel
(12-21) showed only the four bodies below come within 2 mm (r up to 2.5), all on the stow arc, closest past 85 deg; `all` repeats that pass.

The largest radius per edge is read in plane by room2d.py.

    python docs/fe/plate_corner_fillet/room.py [all]     -> room.json (room_all.json)
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools.fe.twin import mesh_set_info, part_mesh, _parts  # noqa: E402

HERE = Path(__file__).resolve().parent
LANE_Y, HEAD_Y = 8.1, 3.9
# frame B, stowed pose (x, z), read from docs/fe/inputs/PlateSliderV3_M_CARW.step (edges 123, 124, 32 + 91, one 3.93 mm R3 arc; line 86)
P0, P1, P2, P3 = map(np.array, ([3.6171, 10.3752], [4.1828, 10.7698], [6.0448, 12.9690], [6.2157, 16.6227]))
O1, O2 = np.array([6.2157, 16.6227]), np.array([9.7561, 11.5467])      # the outline line in front of the head
SLOT_C, R_ARC, Z_REAR = np.array([-15.2097, 0.0]), 17.0, 6.0
PITCH, PHI_STOW = 22.8254, 104.0001
X_REAR_STOP = -183.52
SKIP = ("PlateSlider", "SliderSpacer", "M2.5x16", "Oblong", "5x33", "3x7.5", "3x33", "3x27", "PlateArm", "PlateMidarm",
        "String", "Cable", "Bolt_", "BoltFletch")     # the carriage itself, its lever and midarm (|y| 8.1 outer side or z < 11), string: below


def arc_centre():
    m, h = (P2 + P3) / 2, np.linalg.norm(P3 - P2) / 2
    u = (P3 - P2) / (2 * h)
    n = np.array([-u[1], u[0]])                                     # to the left of travel: into the head
    return m + n * math.sqrt(9.0 - h * h)


def chain(step=0.1):
    """(edge name, wall point, outward normal) along the chain, wall fan at the convex kinks included."""
    C = arc_centre()
    a0, a1 = [math.atan2(*(P - C)[::-1]) for P in (P2, P3)]
    out = []
    for name, A, B in (("window 0.69", P0, P1), ("kink 2.88", P1, P2)):
        L = np.linalg.norm(B - A); u = (B - A) / L; n = np.array([u[1], -u[0]])
        out += [(name, A + u * s, n) for s in np.linspace(0, L, max(int(L / step), 6))]
    out += [("R3 end 3.93", C + 3 * np.array([math.cos(a), math.sin(a)]), np.array([math.cos(a), math.sin(a)]))
            for a in np.linspace(a0, a1, 50)]
    return out


def width(p, n):
    """Floor from the wall point to the plate outline line, along the normal."""
    m = np.array([O1[1] - O2[1], O2[0] - O1[0]]); m = m / np.linalg.norm(m)
    return float((O1 - p) @ m / (n @ m)) if n @ m > 1e-6 else 99.0


def round_points(r, s):
    P, tag = [], []
    for name, p, n in chain():
        w = min(width(p, n), r)
        for d in np.linspace(0, 1, 17) ** 1.5 * w:
            f = r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))
            q = p + d * n
            ys = [f] if d < w - 1e-9 or w >= r else np.linspace(0.0, f, 6)     # the cut face at the outline too
            for y in ys:
                P.append([q[0], s * (LANE_Y - y), q[1]]); tag.append(name)
    return np.array(P), np.array(tag)


def poses():
    """(label, rotation, rear pin) relative to the stowed pose, along the whole travel."""
    def at(front):
        rx = front[0] - math.sqrt(PITCH ** 2 - (front[1] - Z_REAR) ** 2)
        return np.array([rx, Z_REAR]), math.atan2(front[1] - Z_REAR, front[0] - rx)
    arc = lambda ph: SLOT_C + R_ARC * np.array([math.sin(math.radians(ph)), math.cos(math.radians(ph))])
    r0, a0 = at(arc(PHI_STOW))
    out = [(f"stow arc {ph:.1f} deg", *(lambda r, a: (a - a0, r))(*at(arc(ph)))) for ph in np.r_[np.arange(0, 104, 1.0), PHI_STOW, 104.1]]
    _, au = at(arc(0.0))
    out += [(f"upright, rear pin x {x:.2f}", au - a0, np.array([x, Z_REAR])) for x in np.r_[np.arange(-36, -183.4, -1.0), X_REAR_STOP]]
    return r0, out


def main():
    ms = mesh_set_info()
    meshes = {}
    for n in _parts(ms):
        if any(k in n for k in SKIP):
            continue
        m = part_mesh(n); b = m.bounds
        if b[0][1] < LANE_Y and b[1][1] > -LANE_Y and max(abs(b[0][1]), abs(b[1][1])) > LANE_Y - 3.0 and b[1][2] > 0 and b[0][2] < 45 and b[1][0] > -215:
            meshes[n] = m
    c = meshes["IgliCoating#2"].copy(); c.apply_transform(np.diag([1.0, -1.0, 1.0, 1.0]))       # trimesh flips the faces of a mirror
    meshes["IgliCoating-5 (hidden in CAD)"] = c
    assert abs(c.bounds[0][1] - 7.5) < 0.01 and c.volume > 0
    r0, ps = poses()
    full = "all" in sys.argv
    if not full:
        meshes = {n: m for n, m in meshes.items() if n.split("#")[0].startswith(("IgliCoating", "FrontSpacer", "SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2"))}
        ps = [p for p in ps if p[0].startswith("stow arc") and float(p[0].split()[2]) >= 85]
    outfile = HERE / ("room_all.json" if full else "room.json")
    out = dict(task="PLATE-CORNER-FILLET", label="simulated sweep on CAD meshes (measured geometry)", units="mm",
               mesh_set=ms["id"], glb_sha256=ms["glb_sha256"], n_poses=len(ps), parts=sorted(meshes),
               floor_width_mm={k: [round(min(w), 3), round(max(w), 3)] for k in ("window 0.69", "kink 2.88", "R3 end 3.93")
                               for w in [[width(p, n) for nm, p, n in chain() if nm == k]]}, sides={})
    print(out["floor_width_mm"], sorted(meshes), flush=True)
    for side, s in (("right", -1), ("left", 1)):
        out["sides"][side] = {}
        for r in (0.0, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0) if full else (0.0, 0.75, 1.0, 1.25, 1.5, 2.0):
            P, tag = round_points(max(r, 1e-6), s)
            if r == 0.0:                                             # the head wall as it is: the gaps that exist today
                P = np.array([[p[0], s * y, p[1]] for _, p, n in chain() for y in np.linspace(HEAD_Y, LANE_Y, 9)])
                tag = np.array([nm for nm, p, n in chain() for _ in range(9)])
            best = {}
            for lab, da, rp in ps:
                c, sn = math.cos(da), math.sin(da)
                xz = (P[:, [0, 2]] - r0) @ np.array([[c, sn], [-sn, c]]) + rp
                Q = np.c_[xz[:, 0], P[:, 1], xz[:, 1]]
                for n, m in meshes.items():
                    lo, hi = m.bounds
                    k = np.all((Q > lo - 2.0) & (Q < hi + 2.0), axis=1)
                    if not k.any():
                        continue
                    g = -trimesh.proximity.signed_distance(m, Q[k])
                    for t in map(str, np.unique(tag[k])):
                        gi = g[tag[k] == t]; i = int(gi.argmin())
                        if gi[i] < best.get((t, n), (9e9,))[0]:
                            best[(t, n)] = (float(gi[i]), lab, Q[k][tag[k] == t][i].round(2).tolist())
            rows = {}
            for (t, n), v in sorted(best.items(), key=lambda kv: kv[1][0]):
                rows.setdefault(t, {})[n] = dict(gap_mm=round(v[0], 3), pose=v[1], at_B=v[2])
            out["sides"][side][f"r{r:g}"] = rows
            print(side, r, {t: [(n, d["gap_mm"], d["pose"]) for n, d in list(x.items())[:3]] for t, x in rows.items()}, flush=True)
            outfile.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
