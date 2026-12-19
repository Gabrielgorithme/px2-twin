"""CAD-STALE part 4: turn the 12-19 read-back of Gabriel's untouched CAD (readback.py, PX2.SLDASM Load, read-only)
into the derived files hw_geom loads, each with its own "source" block (CAD file, SHA-256 and mtime taken by the
read-back), and the before/after numbers at the places the incident report names.

    python docs/cad/CAD-STALE/make_derived.py scratch/cs/rb_all.json

Writes, in docs/cad/CAD-STALE/:
- trigL_faces_2026-12-19.json, trigR_faces_2026-12-19.json: the trigger halves' z-normal planar faces, model mm, the
  format of CAD-D3's trigL_faces_after.json (SEAR-CAD's mkfaces recipe: each face is the union of SolidWorks' own
  face triangulation), under "faces";
- trigger_zone_envelope_2026-12-19.json: frame plates (and Tensioner, HandleLeft) silhouettes seen along y in the
  trigger zone, frame B, the 11-30 snapshot's "neighbours" format (clip x -245..-165, z -60..40);
- sear_rest_2026-12-19.json: the sear silhouette (all plates, projected along the pivot axis) and the roller, in the
  sear's REST pose (the sear model frame with no rotation: TRIG-FIX's convention, checked on the nose-dowel hole,
  radius 6.5000 mm from the pivot in both);
- before_after.json: the numbers.
"""
from __future__ import annotations

import datetime as _dt
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPolygon, Point, Polygon, box, mapping
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "docs" / "trigger_hw"))
PX2 = r"C:\Users\gabri\OneDrive\PX2"
CLIP = box(-245, -60, -165, 40)
POINT_B = (-205.187, 2.248)  # the pad's contact point B of the incident report (row 3)


def _rel(f: str) -> str:
    return str(Path(f).relative_to(PX2)).replace("\\", "/")


def _src(R, names, what, readers):
    files = []
    for nm in names:
        p = R["parts"][nm]
        files.append({"cad": _rel(p["file"]), "sha256": p["file_sha256"],
                      "mtime": _dt.datetime.fromtimestamp(p["file_mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                      "basis": "hashed by the CAD-STALE read-back itself"})
    return {"what": what, "read_on": R["time"].replace(" ", "T"), "task": "CAD-STALE",
            "how": "docs/cad/CAD-STALE/readback.py (PX2.SLDASM, configuration Load, opened read-only, as saved, no "
                   "rebuild, closed without saving; CAD inventory identical before and after) then make_derived.py",
            "files": files, "readers": readers}


def _world(p):
    T = p["transform"]
    Rm, o = T[:9], T[9:]
    return lambda q: [q[0] * Rm[0] + q[1] * Rm[3] + q[2] * Rm[6] + o[0],
                      q[0] * Rm[1] + q[1] * Rm[4] + q[2] * Rm[7] + o[1],
                      q[0] * Rm[2] + q[1] * Rm[5] + q[2] * Rm[8] + o[2]]


def faces_file(p):
    F = {}
    for f in p["faces"]:
        if abs(abs(f["normal"][2]) - 1) > 1e-6:
            continue
        z = str(round(f["point_mm"][2], 4))
        U = unary_union([Polygon([(t[0], t[1]), (t[3], t[4]), (t[6], t[7])]).buffer(1e-6)
                         for t in f["tris"]]).buffer(-1e-6)
        for g in getattr(U, "geoms", [U]):
            F.setdefault(z, []).append({"outer": True, "face_area_mm2": f["area_mm2"], "poly_area_mm2": round(g.area, 3),
                                        "edges": [[[round(x, 4), round(y, 4)] for x, y in g.exterior.coords]]})
            for h in g.interiors:
                F[z].append({"outer": False, "edges": [[[round(x, 4), round(y, 4)] for x, y in h.coords]]})
    return F


def silhouette_B(p):
    W = _world(p)
    tris, ys = [], []
    for f in p["faces"]:
        for t in f["tris"]:
            w = [W(t[3 * j:3 * j + 3]) for j in range(3)]
            ys += [v[1] for v in w]
            g = Polygon([(v[0], v[2]) for v in w])
            if g.area > 1e-9:
                tris.append(g.buffer(1e-5))
    return unary_union(tris).buffer(-1e-5), (min(ys), max(ys))


def _polys(g):
    gs = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
    return [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords],
             "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]}
            for q in gs if isinstance(q, Polygon) and not q.is_empty]


def _union(polys):
    return unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in polys])


def main(rb_path: str) -> int:
    R = json.load(open(rb_path, encoding="utf-8"))
    import hw_geom as H  # the OLD sources (before hw_geom is re-pointed), for the before numbers
    out = {}
    # ---- trigger halves
    for nm, fn, readers in (("TriggerLeft-1", "trigL_faces_2026-12-19.json", ["docs/trigger_hw/hw_geom.py trigger_faces()"]),
                            ("TriggerRight-1", "trigR_faces_2026-12-19.json", ["(for a right-half check; no loader yet)"])):
        d = {"source": _src(R, [nm], f"{nm[:-2]} z-normal planar faces (trigger outline), part model mm, CAD-D3 format",
                            readers), "faces": faces_file(R["parts"][nm])}
        (HERE / fn).write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        out[fn] = {z: round(sum(l["poly_area_mm2"] for l in v if l["outer"]), 2) for z, v in d["faces"].items()}
    # ---- plates envelope (frame B = PX2 world, Load)
    neigh = []
    for nm in ("SliderBody_MidPlateV2-1", "MirrorSliderBody_MidPlateV2-2", "SliderBody_OutPlateV2-1",
               "MirrorSliderBody_OutPlateV2-2", "SliderBody_MidPlate2-1", "Tensioner-1", "HandleLeft-1"):
        if nm not in R["parts"]:
            continue
        S, yr = silhouette_B(R["parts"][nm])
        S = S.intersection(CLIP)
        neigh.append({"name": nm, "file": R["parts"][nm]["file"], "y_range_B": [round(yr[0], 4), round(yr[1], 4)],
                      "silhouette_B_clipped": _polys(S.simplify(0.005)), "area_in_clip_mm2": round(S.area, 3)})
    env = {"source": _src(R, [n["name"] for n in neigh], "frame plate, Tensioner and HandleLeft silhouettes seen along "
                          "y in the trigger zone, frame B (= PX2 world, Load), clip x -245..-165 z -60..40",
                          ["docs/trigger_hw/hw_geom.py plates(), plate_material()"]),
           "frame": "B (mm) = SolidWorks PX2.SLDASM world, configuration Load (identity, as the 11-30 snapshot)",
           "not_in_cad": {"TriggerSpringSupport-1": "not in PX2.SLDASM any more (not in the 12-17 cad_sync read either)"},
           "neighbours": neigh}
    (HERE / "trigger_zone_envelope_2026-12-19.json").write_text(json.dumps(env, separators=(",", ":")) + "\n",
                                                                 encoding="utf-8", newline="\n")
    # ---- sear in the rest pose: model frame, no rotation; B = pivot + (-x_m, -y_m) (TRIG-FIX convention, checked)
    ps = R["parts"]["Sear-1"]
    piv = np.array(H.PIV["sear"])
    W = _world(ps)
    piv_cad = W([0.0, 0.0, 0.0])
    tris = []
    for f in ps["faces"]:
        for t in f["tris"]:
            g = Polygon([(piv[0] - t[3 * j], piv[1] - t[3 * j + 1]) for j in range(3)])
            if g.area > 1e-9:
                tris.append(g.buffer(1e-5))
    sear = unary_union(tris).buffer(-1e-5)
    nose = [c for c in ps["cyl"] if abs(c[0] - 1.5) < 1e-6 and math.hypot(c[1], c[2]) > 1]
    axle = [c for c in ps["cyl"] if abs(c[0] - 1.0) < 1e-6]
    rol = R["parts"]["SearRoller-1"]
    r_roll = max(c[0] for c in rol["cyl"])
    roller_c = [piv[0] - axle[0][1], piv[1] - axle[0][2]]
    nose_c = [piv[0] - nose[0][1], piv[1] - nose[0][2]]
    old_nose = Polygon(np.array(H.SPEC["profiles_rel_B"]["sear_vs_nut"][1]) + piv).centroid
    sr = {"source": _src(R, ["Sear-1", "SearRoller-1"], "sear silhouette (all plates, projected along the pivot axis), "
                         "nose dowel hole and roller, sear REST pose, frame B",
                         ["docs/trigger_hw/hw_geom.py sear_B(), roller_B()"]),
          "pose": "rest: the Sear model frame with no rotation, B = pivot + (-x_model, -y_model) (TRIG-FIX's "
                  "trigfix_spec convention; the nose-dowel hole is 6.5000 mm from the pivot in both). The CAD's "
                  f"Load pose has the sear turned {math.degrees(math.asin(ps['transform'][2])):.2f} deg from it.",
          "pivot_B": [round(v, 5) for v in piv], "pivot_cad_load_B": [round(piv_cad[0], 4), round(piv_cad[2], 4)],
          "sear_B": _polys(sear.simplify(0.002)), "nose_dowel_hole_B": {"centre": [round(v, 4) for v in nose_c], "r": 1.5},
          "roller_B": {"centre": [round(v, 4) for v in roller_c], "r": round(r_roll, 4),
                       "note": "SearRoller OD (SEAR-BUSH's bush), on the sear's r 1.0 axle hole"}}
    (HERE / "sear_rest_2026-12-19.json").write_text(json.dumps(sr, separators=(",", ":")) + "\n", encoding="utf-8",
                                                     newline="\n")
    # ---- before / after
    ba = {"labels": "measured from CAD (SolidWorks read-back, face triangulation chord ~0.01 mm) vs the old derived files"}
    oldF = H.trigger_faces()
    Fn = json.loads((HERE / "trigL_faces_2026-12-19.json").read_text(encoding="utf-8"))["faces"]
    newF = {}
    for z, loops in Fn.items():
        polys = [(l["outer"], Polygon(H._m2B(H._chain(l))).buffer(0)) for l in loops]
        outer = unary_union([q for o, q in polys if o])
        inner = unary_union([q for o, q in polys if not o]) if any(not o for o, _ in polys) else Polygon()
        newF[z] = outer.difference(inner)
    Pt = Point(POINT_B)
    zmid = "-5.25"
    ba["trigger_split_face_point_B"] = {
        "point_B": POINT_B, "face_z": zmid,
        "old_edge_distance_mm": round(oldF[zmid].exterior.distance(Pt) if isinstance(oldF[zmid], Polygon)
                                      else oldF[zmid].boundary.distance(Pt), 3),
        "new_edge_distance_mm": round(newF[zmid].boundary.distance(Pt), 3),
        "new_point_inside_material": bool(newF[zmid].contains(Pt))}
    ba["trigger_area_mm2"] = {z: {"old": round(oldF[z].area, 2) if z in oldF else None, "new": round(newF[z].area, 2)}
                              for z in sorted(newF, key=float)}
    oT, nT = unary_union(list(oldF.values())), unary_union(list(newF.values()))
    ba["trigger_silhouette_mm2"] = {"old": round(oT.area, 2), "new": round(nT.area, 2),
                                    "added": round(nT.difference(oT).area, 2), "removed": round(oT.difference(nT).area, 2),
                                    "hausdorff_mm": round(oT.hausdorff_distance(nT), 3)}
    oldP = H.plates()
    ba["plates"] = {}
    for n in neigh:
        nw = _union(n["silhouette_B_clipped"])
        o = oldP.get(n["name"])
        row = {"new_area_mm2": round(nw.area, 2), "new_zmax_in_clip": round(nw.bounds[3], 3), "new_y_range": n["y_range_B"]}
        if o is not None:
            o = o.intersection(CLIP)
            row.update(old_area_mm2=round(o.area, 2), old_zmax_in_clip=round(o.bounds[3], 3),
                       added_mm2=round(nw.difference(o).area, 2), removed_mm2=round(o.difference(nw).area, 2))
            # the top z over the trigger zone x -205..-185 (STOPS-CAD boss: report 23.0 -> 25.4)
            band = box(-205, -60, -185, 40)
            row["zmax_x-205..-185"] = {"old": round(o.intersection(band).bounds[3], 3) if not o.intersection(band).is_empty else None,
                                       "new": round(nw.intersection(band).bounds[3], 3) if not nw.intersection(band).is_empty else None}
        ba["plates"][n["name"]] = row
    os_, ns = H.sear_B(), unary_union([Polygon(q["exterior"], q["interiors"]).buffer(0) for q in sr["sear_B"]])
    ba["sear_rest"] = {"old_area_mm2": round(os_.area, 2), "new_area_mm2": round(ns.area, 2),
                       "added_mm2": round(ns.difference(os_).area, 2), "removed_mm2": round(os_.difference(ns).area, 2),
                       "hausdorff_mm": round(os_.hausdorff_distance(ns), 3),
                       "nose_dowel_old": [round(old_nose.x, 4), round(old_nose.y, 4)], "nose_dowel_new": sr["nose_dowel_hole_B"]["centre"]}
    orl = H.roller_B()
    ba["roller"] = {"old_centre": [round(orl.centroid.x, 4), round(orl.centroid.y, 4)], "old_r": 3.0,
                    "new_centre": sr["roller_B"]["centre"], "new_r": sr["roller_B"]["r"],
                    "centre_shift_mm": round(math.dist([orl.centroid.x, orl.centroid.y], sr["roller_B"]["centre"]), 4)}
    (HERE / "before_after.json").write_text(json.dumps(ba, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(ba, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
