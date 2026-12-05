"""TWIN-UI4-A: the left cam's real outline in plan, cut from the CAD mesh, for the workstation's cam view and top view
(ws/mech.js). Writes px2_twin/web/3d/twin/cam_outline_<mesh>.json.

    python -m px2_twin.web.3d.checks.cam_outline --mesh px2_2026-12-04

The cam is cut by planes z = const (frame B) in its CAD pose and the loops are taken into the cam frame of the
mechanism geometry (origin on the axle, point_B = axle_B + R(phi) p, R from +X toward +Y), with the axle and phi of the
partmap's rigid fit of the cam (twin/partmap_<mesh>.json, cam_left.cad_pose). The cam has two layers (cable below,
string above). Per layer: the rim (the flange, the largest outer loop of the layer), the groove bottom (the smallest
outer loop) and the holes (bearing bore, post hole, lightening holes). The right cam is the left one mirrored in y
(symmetry, as the mesh shows: MirrorLeftCam).

The file also gives how far the build's tracks (mechanism_geometry cam.primary / cam.cable, string_opt's cam D) lie
from this CAD outline, so the page can say whether the CAD cam is the build's cam. Geometry only, from the CAD mesh:
provenance "from CAD (mesh section)".
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
NODE = "LeftCam#1"


def _area(L):
    x, y = L[:, 0], L[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def _thin(L, step=0.2):
    keep = [L[0]]
    for p in L[1:]:
        if np.hypot(*(p - keep[-1])) >= step:
            keep.append(p)
    L = np.asarray(keep)
    if np.sum(L[:-1, 0] * L[1:, 1] - L[1:, 0] * L[:-1, 1]) < 0:  # counter-clockwise
        L = L[::-1]
    return [[round(float(p[0]), 3), round(float(p[1]), 3)] for p in L]


def _nest(loops):
    """Solid outlines (not inside another loop) and holes (inside one), loops under 3 mm2 dropped (mesh slivers)."""
    from matplotlib.path import Path as MPath

    loops = [L for L in loops if _area(L) > 3.0]
    depth = [sum(1 for j, M in enumerate(loops) if j != i and MPath(M).contains_point(L[0])) for i, L in enumerate(loops)]
    return [L for L, d in zip(loops, depth) if d % 2 == 0], [L for L, d in zip(loops, depth) if d % 2 == 1]


def _dist_to_loop(P, L):
    A = L
    B = np.roll(L, -1, axis=0)
    AB = B - A
    den = np.maximum((AB * AB).sum(1), 1e-12)
    out = []
    for p in P:
        t = np.clip(((p - A) * AB).sum(1) / den, 0.0, 1.0)
        q = A + AB * t[:, None]
        out.append(float(np.min(np.hypot(*(p - q).T))))
    return np.asarray(out)


def main(argv=None) -> int:
    import trimesh

    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", default="px2_2026-12-04")
    a = ap.parse_args(argv)
    pm = json.loads((REPO / "px2_twin" / "web" / "3d" / "twin" / f"partmap_{a.mesh}.json").read_text(encoding="utf-8"))
    pose = pm["parts"]["cam_left"]["cad_pose"]
    ox, oy = pose["origin_B"][0], pose["origin_B"][1]
    phi = math.radians(pose["angle_deg"])
    c, s = math.cos(phi), math.sin(phi)

    def to_cam(P):
        d = P - np.array([ox, oy])
        return np.c_[d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c]

    sc = trimesh.load(REPO / "data" / "meshes" / a.mesh / "px2.glb", force="scene")
    T, g = sc.graph[NODE]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    z0, z1 = float(m.bounds[0][2]), float(m.bounds[1][2])
    zs = np.arange(z0 + 0.08, z1 - 0.05, 0.1)
    rows = []
    for z in zs:
        sec = m.section(plane_origin=[0.0, 0.0, float(z)], plane_normal=[0.0, 0.0, 1.0])
        if sec is None:
            continue
        loops = sorted((to_cam(np.asarray(l)[:, :2]) for l in sec.discrete), key=_area, reverse=True)
        rows.append((float(z), loops))
    # the two layers: split where the outer loop's area jumps most between neighbouring cuts
    outer = np.array([_area(L[0]) for _, L in rows])
    k = int(np.argmax(np.abs(np.diff(outer)))) + 1
    layers = {}
    for name, part in (("cable", rows[:k]), ("string", rows[k:])):
        if outer[0] > outer[-1]:  # keep "cable" for the smaller layer whichever side it is on
            name = "string" if name == "cable" else "cable"
        ar = [_area(L[0]) for _, L in part]
        zr, Lr = part[int(np.argmax(ar))]
        zg, Lg = part[int(np.argmin(ar))]
        rim, holes = _nest(Lr)
        groove, _ = _nest(Lg)
        layers[name] = {
            "z_B": [round(part[0][0] - 0.08, 3), round(part[-1][0] + 0.05, 3)],
            "rim_cut_z_B": round(zr, 2), "groove_cut_z_B": round(zg, 2),
            "rim": [_thin(L) for L in rim], "groove_bottom": [_thin(L) for L in groove],
            "holes": [{"r_equiv_mm": round(math.sqrt(_area(L) / math.pi), 3),
                       "centre": [round(float(L[:, 0].mean()), 3), round(float(L[:, 1].mean()), 3)], "loop": _thin(L, 0.15)} for L in holes],
        }
    out = {"mesh": a.mesh, "node": NODE, "tool": "px2_twin/web/3d/checks/cam_outline.py", "provenance": "from CAD (mesh section)",
           "frame": "cam frame (mm), origin on the axle; point_B = axle_B + R(cam_phi) p, R rotating from +X toward +Y (the mechanism geometry's cam frame); left cam, the right is its mirror in y",
           "cad_pose": {"origin_B": [ox, oy], "angle_deg": pose["angle_deg"], "from": f"twin/partmap_{a.mesh}.json cam_left.cad_pose"},
           "layers": layers}
    # how far the build's tracks lie from this outline (p2_pick: string_opt.build_pick, cam D, the same polylines)
    try:
        from px2_twin.sims.string_opt.build_pick import cam_polylines_d

        prim, cab = cam_polylines_d(0.5)
        P = np.asarray(prim[0] if isinstance(prim, tuple) else prim, float)[:, :2]
        C = np.asarray(cab[0] if isinstance(cab, tuple) else cab, float)[:, :2]
        agree = {}
        for nm, tr, lay in (("primary", P, "string"), ("cable", C, "cable")):
            d = np.min([_dist_to_loop(tr, np.asarray(L, float)) for L in layers[lay]["rim"]], axis=0)
            agree[nm] = {"layer": lay, "vs": "rim", "n": int(len(d)), "median_mm": round(float(np.median(d)), 3),
                         "p90_mm": round(float(np.percentile(d, 90)), 3), "max_mm": round(float(d.max()), 3)}
        out["build_track_vs_cad"] = {"build": "p2_pick (string_opt.build_pick cam D)", **agree}
    except Exception as err:  # the outline stands on its own
        out["build_track_vs_cad"] = {"error": str(err)}
    path = REPO / "px2_twin" / "web" / "3d" / "twin" / f"cam_outline_{a.mesh}.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for nm, L in layers.items():
        print(nm, "z", L["z_B"], "rim", [len(x) for x in L["rim"]], "groove", [len(x) for x in L["groove_bottom"]], "holes", [(h["r_equiv_mm"], h["centre"]) for h in L["holes"]])
    print(json.dumps(out["build_track_vs_cad"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
