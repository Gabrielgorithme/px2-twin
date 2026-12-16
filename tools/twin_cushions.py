"""TWIN-COCK: the iglidur cushions (oblong sliders) as their own rigid parts in a twin part map.

    python -m tools.twin_cushions --mesh px2_2026-12-04 --build p2_pick           # write into the map
    python -m tools.twin_cushions --mesh px2_2026-12-04 --build p2_pick --check   # exit 1 if the map differs

Why: each oblong slider turns freely on its carriage pin and is held by its slot walls, so in the hardware it lies
along the slot where its pin is. Carried rigidly with the carriage (TWIN-3's map put them in "carriage"), it keeps
the turn it has in the CAD stowed pose and ends up crossways in the straight slots while cocking (Gabriel 12-09).

What it does to ``px2_twin/web/3d/twin/partmap_<mesh>.json`` (nothing else in the map changes):
- the "Oblong Slider" nodes of ``carriage`` move to three parts ``cushion_rear``, ``cushion_front``,
  ``cushion_closer``, by the carriage pin nearest their mesh centroid (rear pin = carriage origin, front pin and
  closer rod at the build design's carriage.dx, zF - zR and carriage.closer_rod_C, placed with the carriage cad_pose);
- each part's ``cad_pose``: origin = that pin's centre in the mesh, angle = the long axis of the oblong in the mesh
  (principal axis of its surface in XZ, area-weighted), the end of the axis taken that lies nearest the slot's forward tangent at
  the CAD pose (mod 180 deg, so a stadium is not drawn turned end for end): rear +X; front the clockwise tangent of
  the stow arc (stow.arc_centre_x_B, zF - Rc); closer the direction of the closer rod's path at the CAD pose;
- ``ride_with: "carriage"``: a viewer whose answer has no cushion pose (an answer without the display layer) moves
  them with the carriage, as before.
The answer's poses (``cycle_smooth.cushion_poses``, display layer) then turn them along the slot at every sample.
Geometry from the CAD mesh and the build's design; nothing simulated.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
MAP_DIR = REPO / "px2_twin" / "web" / "3d" / "twin"
PARTS = {"cushion_rear": "rear", "cushion_front": "front", "cushion_closer": "closer"}
AXIS_XZ = [0.0, -1.0, 0.0]


def _r(x: float, nd: int = 4) -> float:
    return round(float(x), nd) + 0.0


def _closer_path(cg, arc_c, arc_r: float, arc_deg: float, n: int = 2000) -> np.ndarray:
    """Closer rod (x, z) along the stow arc (the stow_kinematics construction), forward order."""
    dz = cg.zF - cg.zR
    pitch = math.hypot(cg.dx, dz)
    out = []
    for i in range(n + 1):
        ph = math.radians(arc_deg * i / n)
        fx, fz = arc_c[0] + arc_r * math.sin(ph), arc_c[1] + arc_r * math.cos(ph)
        h = fz - cg.zR
        if abs(h) > pitch:
            break
        rx = fx - math.sqrt(pitch * pitch - h * h)
        th = math.atan2(h, fx - rx) - math.atan2(dz, cg.dx)
        c, s = math.cos(th), math.sin(th)
        out.append((rx + cg.closer_rod_C[0] * c - cg.closer_rod_C[1] * s, cg.zR + cg.closer_rod_C[0] * s + cg.closer_rod_C[1] * c))
    return np.asarray(out)


def patch(pm: dict, mesh_id: str, build: str) -> dict:
    import trimesh  # noqa: PLC0415

    from px2_twin.twin.build import build_design, load_definition  # noqa: PLC0415

    dsg = build_design(load_definition(build))
    cg, sw = dsg.carriage, dsg.stow
    pm = json.loads(json.dumps(pm))
    car = pm["parts"]["carriage"]
    if any(p in pm["parts"] for p in PARTS):  # re-run: put the cushions back first
        for p in PARTS:
            car["nodes"] = sorted(car["nodes"] + pm["parts"].pop(p)["nodes"])
    cp = car["cad_pose"]
    th = math.radians(cp["angle_deg"])
    o = cp["origin_B"]

    def to_b(p):
        return (o[0] + p[0] * math.cos(th) - p[1] * math.sin(th), o[2] + p[0] * math.sin(th) + p[1] * math.cos(th))

    pins = {"rear": to_b((0.0, 0.0)), "front": to_b((float(cg.dx), float(cg.zF - cg.zR))),
            "closer": to_b(tuple(float(v) for v in cg.closer_rod_C))}
    arc_x = float(sw.arc_centre_x_B) if sw.arc_centre_x_B is not None else None
    if arc_x is None:
        raise ValueError(f"build {build}: stow.arc_centre_x_B not set (the CAD stow curve the cushions follow)")
    arc_c, arc_r = (arc_x, float(cg.zF - sw.Rc_mm)), float(sw.Rc_mm)
    fx, fz = pins["front"][0] - arc_c[0], pins["front"][1] - arc_c[1]
    path = _closer_path(cg, arc_c, arc_r, float(sw.arc_deg))
    k = int(np.argmin(np.hypot(path[:, 0] - pins["closer"][0], path[:, 1] - pins["closer"][1])))
    k0, k1 = max(k - 1, 0), min(k + 1, len(path) - 1)
    tangent = {"rear": 0.0, "front": -math.degrees(math.atan2(fx, fz)),
               "closer": math.degrees(math.atan2(path[k1, 1] - path[k0, 1], path[k1, 0] - path[k0, 0]))}
    tangent_src = {"rear": "straight rear slot, +X",
                   "front": f"clockwise tangent of the stow arc about ({arc_c[0]}, {arc_c[1]}) R {arc_r}",
                   "closer": "the closer rod's path at the CAD pose (stow arc construction), forward"}
    sc = trimesh.load(str(REPO / "data" / "meshes" / mesh_id / "px2.glb"), force="scene", process=False)
    groups: dict[str, list[tuple[str, float]]] = {k: [] for k in pins}
    for n in sorted(car["nodes"]):
        if "Oblong Slider" not in n:
            continue
        tf, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(tf)
        # surface-area weighted (TWIN-MESH 12-14): the vertex mean / PCA leaned with the mesher's vertex density (the
        # gmsh set put the closer cushion's axis 5.9 deg off the cascadio set's); triangle centres weighted by area
        # give the same axis on any triangulation of the same surface
        xz = np.asarray(m.triangles_center)[:, [0, 2]]
        wa = np.asarray(m.area_faces)
        cen = (xz * wa[:, None]).sum(axis=0) / wa.sum()
        pin = min(pins, key=lambda q: math.dist(pins[q], cen))
        X = xz - cen
        w, v = np.linalg.eigh((X * wa[:, None]).T @ X)
        a = math.degrees(math.atan2(v[1, -1], v[0, -1]))
        a = min((a, a + 180.0, a - 180.0, a + 360.0, a - 360.0), key=lambda b: abs(((b - tangent[pin]) + 180) % 360 - 180))
        a = tangent[pin] + (((a - tangent[pin]) + 180) % 360 - 180)
        groups[pin].append((n, a, [_r(v) for v in m.centroid]))
    moved = {n for v in groups.values() for n, _, _ in v}
    car["nodes"] = sorted(set(car["nodes"]) - moved)
    car["n_nodes"] = len(car["nodes"])
    for pid, pin in PARTS.items():
        rows = groups[pin]
        if not rows:
            continue
        angs = [a for _, a, _ in rows]
        pm["parts"][pid] = {
            "animated": True, "nodes": sorted(n for n, _, _ in rows), "n_nodes": len(rows),
            "cad_pose": {"origin_B": [_r(pins[pin][0]), 0.0, _r(pins[pin][1])], "axis_B": AXIS_XZ,
                         "angle_deg": _r(float(np.mean(angs)))},
            "method": ("TWIN-COCK (tools/twin_cushions.py): origin = the carriage's " + pin + " pin placed with the "
                       "carriage cad_pose; angle = long axis of the oblong's mesh surface in XZ (area-weighted, mean over the nodes), "
                       "the end nearest the slot's forward tangent"),
            "reference_points": [{"point": f"{n} long axis", "feature": n, "angle_deg": _r(a),
                                  "slot_tangent_deg": _r(tangent[pin]), "off_tangent_deg": _r(a - tangent[pin]),
                                  "centroid_B": c}
                                 for n, a, c in rows],
            "residual_mm": 0.0, "reason": None, "ride_with": "carriage",
            "slot_tangent_at_cad_pose_deg": _r(tangent[pin]), "slot_tangent_source": tangent_src[pin],
        }
    cov = pm.get("coverage")
    if cov and "per_group" in cov:
        cov["per_group"]["carriage"] = car["n_nodes"]
        for pid in PARTS:
            if pid in pm["parts"]:
                cov["per_group"][pid] = pm["parts"][pid]["n_nodes"]
    return pm


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--build", default="p2_pick")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    path = MAP_DIR / f"partmap_{a.mesh}.json"
    cur = json.loads(path.read_text(encoding="utf-8"))
    new = patch(cur, a.mesh, a.build)
    text = json.dumps(new, indent=1, ensure_ascii=False) + "\n"
    if a.check:
        ok = json.dumps(cur, sort_keys=True) == json.dumps(new, sort_keys=True)
        print(("OK: " if ok else "STALE: ") + str(path))
        return 0 if ok else 1
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for pid in PARTS:
        p = new["parts"].get(pid)
        if p:
            print(f"{pid:15s} {p['n_nodes']} nodes, cad pose {p['cad_pose']['origin_B']} {p['cad_pose']['angle_deg']} deg, "
                  f"off tangent {[r['off_tangent_deg'] for r in p['reference_points']]}")
    print(f"carriage keeps {new['parts']['carriage']['n_nodes']} nodes; wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
