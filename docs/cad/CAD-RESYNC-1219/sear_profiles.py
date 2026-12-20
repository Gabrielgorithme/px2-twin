"""CAD-RESYNC-1219: the sear's plate profiles and the slice the nut sees, from a read-only STEP copy of Sear.SLDPRT.

Replaces two derived files that were behind SEAR-CAD's 12-19 Sear (flat stop lug, 7075-T6):
  - docs/sear_chk/cad_profiles.json (SEAR-CHK, 12-16): kept as it is; the refreshed copy is
    docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json, same layout (plates centre / cheek_m / cheek_p:
    silhouette along the pivot axis, area, centroid, volume, Izz, steel-density mass kept for the old field's meaning);
  - the sear_vs_nut outline of docs/trigger_fix/trigfix_spec.json read by hw_geom.sear_vs_nut_B(): the refreshed copy
    is docs/cad/CAD-RESYNC-1219/sear_vs_nut_2026-12-20.json: the sear material within |y_B| <= 3.33 mm (the nut's
    plate) projected along the pivot axis, plus the nose dowel (Ø3) as the old spec held it.
Frame: the sear model frame, no rotation (TRIG-FIX / SEAR-CHK convention: B(x, z) = pivot - (x_m, y_m); y_B = -z_m),
checked on the nose-dowel hole against docs/cad/CAD-STALE/sear_rest_2026-12-19.json.

    python docs/cad/CAD-RESYNC-1219/sear_profiles.py <Sear.step> <sw_export.json>
Labels: measured (CAD geometry read back; triangulation chord about 0.005 mm).
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PS = (-195.4327, 9.5901)        # sear pivot, frame B (x, z), SEAR-CHK / TRIG-FIX
NUT_HALF = 3.33                 # the nut plate half-thickness the old sear_vs_nut slice used (|y_B| <= 3.33)
RHO_STEEL = 7.85e-3             # g/mm3, only to keep SEAR-CHK's field "mass_g_steel_7850" comparable


def to_B(x, y):
    return (round(PS[0] - x, 5), round(PS[1] - y, 5))


def silhouette(dim_tags):
    """Projection along z of the surface triangles of the given volumes (part frame mm) -> shapely polygon in B."""
    gmsh.model.mesh.clear()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.25)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 36)
    gmsh.model.mesh.generate(2)
    tris = []
    surf = set()
    for d, t in dim_tags:
        for s in gmsh.model.getBoundary([(d, t)], oriented=False):
            surf.add(abs(s[1]))
    for s in surf:
        et, _, nt = gmsh.model.mesh.getElements(2, s)
        for typ, nodes in zip(et, nt):
            if typ != 2:
                continue
            ids = np.asarray(nodes).reshape(-1, 3)
            for tri in ids:
                xyz = [gmsh.model.mesh.getNode(int(n))[0] for n in tri]
                p = Polygon([to_B(c[0], c[1]) for c in xyz])
                if p.area > 1e-10:
                    tris.append(p.buffer(1e-6))
    return unary_union(tris).buffer(-1e-6)


def poly_json(g):
    gs = list(g.geoms) if hasattr(g, "geoms") else [g]
    return [{"exterior": [list(c) for c in p.exterior.coords], "interiors": [[list(c) for c in r.coords] for r in p.interiors],
             "area_mm2": round(p.area, 4)} for p in sorted(gs, key=lambda q: -q.area)]


def main(step, swj):
    sw = json.loads(Path(swj).read_text(encoding="utf-8"))["Sear"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        vols = gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        info = []
        for d, t in vols:
            bb = gmsh.model.getBoundingBox(d, t)
            info.append({"tag": t, "volume_mm3": gmsh.model.occ.getMass(d, t), "com": gmsh.model.occ.getCenterOfMass(d, t),
                         "zmin": bb[2], "zmax": bb[5], "I": gmsh.model.occ.getMatrixOfInertia(d, t)})
        vol_step = sum(i["volume_mm3"] for i in info)
        # SEAR-CAD's Sear is two 5.25 mm 7075 plates (bodies split at z_m 5.25), not SEAR-CHK's three bodies: the old
        # plates are taken as layer bands of the solid. y_B = 5.25 - z_m (Sear-1 placement in the 12-20 read), so
        # cheek +Y = z_m 0..1.75 (with the lug's 0.18 mm below 0), centre 1.75..8.75, cheek -Y 8.75..10.5 (+ margin).
        out = {"_labels": "measured: CAD read-back of Sear.SLDPRT as saved by SEAR-CAD (12-19 21:06, sha256 "
                          f"{sw['sha256'][:16]}...), STEP copy read with gmsh, frame B, sear model pose (rest, no rotation)",
               "pivot_B": PS, "sw_volume_mm3": sw["mass_props"]["volume_mm3"], "step_volume_mm3": round(vol_step, 3),
               "sw_bodies": sw["bodies"], "step_bodies": [{k: (round(v, 4) if isinstance(v, float) else v)
                                                          for k, v in i.items() if k != "I"} for i in info],
               "layers": "cheek_p z_m <= 1.75, centre 1.75..8.75, cheek_m >= 8.75 (y_B = 5.25 - z_m)", "plates": {}}
        bands = {"cheek_p": (-1.0, 1.75), "centre": (1.75, 8.75), "cheek_m": (8.75, 11.5)}
        for k, (z0, z1) in bands.items():
            box = gmsh.model.occ.addBox(-100, -100, z0, 200, 200, z1 - z0)
            cut, _ = gmsh.model.occ.intersect([(3, i["tag"]) for i in info], [(3, box)], removeObject=False, removeTool=True)
            gmsh.model.occ.synchronize()
            cv = [c for c in cut if c[0] == 3]
            sil = silhouette(cv)
            v = sum(gmsh.model.occ.getMass(3, t) for _, t in cv)
            com = np.sum([np.array(gmsh.model.occ.getCenterOfMass(3, t)) * gmsh.model.occ.getMass(3, t) for _, t in cv], axis=0) / v
            out["plates"][k] = {"z_band_part_mm": [z0, z1], "volume_mm3": round(v, 3), "mass_g_steel_7850": round(v * RHO_STEEL, 4),
                                "mass_g_7075_2810": round(v * 2.81e-3, 4), "centroid_B": list(to_B(com[0], com[1])),
                                "area_polygon_mm2": round(sil.area, 4), "outline_B": poly_json(sil)}
            gmsh.model.occ.remove(cv, recursive=True)
            gmsh.model.occ.synchronize()
        # the slice the nut sees: every body cut to |z| <= NUT_HALF
        box = gmsh.model.occ.addBox(-100, -100, 5.25 - NUT_HALF, 200, 200, 2 * NUT_HALF)   # |y_B| <= 3.33
        cut, _ = gmsh.model.occ.intersect([(3, i["tag"]) for i in info], [(3, box)], removeObject=False, removeTool=True)
        gmsh.model.occ.synchronize()
        sl = silhouette([c for c in cut if c[0] == 3])
        sr = json.loads((ROOT / "docs/cad/CAD-STALE/sear_rest_2026-12-19.json").read_text(encoding="utf-8"))
        nose = sr["nose_dowel_hole_B"]
        dowel = Point(nose["centre"]).buffer(1.5, 256)
        piv = np.array(PS)
        rel = lambda g: [[round(x - piv[0], 5), round(y - piv[1], 5)] for x, y in g.exterior.coords]
        parts = list(sl.geoms) if hasattr(sl, "geoms") else [sl]
        sv = {"_labels": out["_labels"] + "; slice |y_B| <= 3.33 mm (the nut's plate); nose dowel Ø3 on the hole of "
                                         "docs/cad/CAD-STALE/sear_rest_2026-12-19.json",
              "pivot_B": PS, "slice_half_mm": NUT_HALF, "nose_dowel_B": nose,
              "profiles_rel_B": {"sear_vs_nut": [rel(p) for p in sorted(parts, key=lambda q: -q.area)] + [rel(dowel)]},
              "interiors_rel_B": [[[round(x - piv[0], 5), round(y - piv[1], 5)] for x, y in r.coords]
                                  for p in parts for r in p.interiors],
              "area_mm2": round(sl.area, 4)}
        (HERE / "sear_cad_profiles_2026-12-20.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        (HERE / "sear_vs_nut_2026-12-20.json").write_text(json.dumps(sv, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("step volume", round(vol_step, 3), "sw", sw["mass_props"]["volume_mm3"],
              {k: (p["volume_mm3"], p["area_polygon_mm2"]) for k, p in out["plates"].items()},
              "slice area", round(sl.area, 3), "pieces", len(parts))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main(*sys.argv[1:])
