"""CAD-RESYNC-1220: the three derived Sear files re-extracted from SEAR-EDGE's rounded Sear (Components/Sear.SLDPRT as
saved 12-21 02:36, SHA-256 adea466f..., 952.420 mm3), from this task's read-only STEP copy (sw_export.py):

  docs/cad/CAD-RESYNC-1220/sear_cad_profiles_2026-12-21.json  (CAD-RESYNC-1219's sear_profiles.py, nothing edited, run
                                                              with its output folder pointed here; same layout)
  docs/cad/CAD-RESYNC-1220/sear_vs_nut_2026-12-21.json        (same script; the |y_B| <= 3.33 slice the nut sees)
  docs/cad/CAD-STALE/sear_rest_2026-12-21.json                (CAD-STALE's sear_rest layout: the silhouette of every body
                                                              projected along the pivot axis, rest pose, frame B with
                                                              the sear_profiles frame; nose-dowel hole and roller taken
                                                              from the 12-19 file after checking that the hole is still
                                                              in the new silhouette at the same place)

The old files stay (superseded_by in data/cad_sync/derived.json).

    python docs/cad/CAD-RESYNC-1220/sear_files.py <Sear.step> docs/cad/CAD-RESYNC-1220/sw_export_2026-12-21.json
Labels: measured (CAD geometry read back; triangulation chord about 0.005 mm).
"""
import datetime as dt
import json
import sys
from pathlib import Path

import gmsh
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs" / "cad" / "CAD-RESYNC-1219"))
import sear_profiles as SP  # noqa: E402

PX2 = Path("C:/Users/gabri/OneDrive/PX2")
OLD_REST = ROOT / "docs/cad/CAD-STALE/sear_rest_2026-12-19.json"
NEW_REST = ROOT / "docs/cad/CAD-STALE/sear_rest_2026-12-21.json"
LABEL = ("measured: CAD read-back of Sear.SLDPRT as saved by SEAR-EDGE (12-21 02:36, R0.75 layer-step rounds, sha256 "
         "{sha}...), STEP copy read with gmsh, frame B, sear model pose (rest, no rotation)")


def poly_list(g):
    gs = list(g.geoms) if hasattr(g, "geoms") else [g]
    return [{"exterior": [[round(x, 4), round(y, 4)] for x, y in p.exterior.coords],
             "interiors": [[[round(x, 4), round(y, 4)] for x, y in r.coords] for r in p.interiors]}
            for p in sorted(gs, key=lambda q: -q.area)]


def main(step, swj):
    sw = json.loads(Path(swj).read_text(encoding="utf-8"))["Sear"]
    cad = PX2 / sw["cad"]
    mtime = dt.datetime.fromtimestamp(cad.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    # 1-2: profiles and the nut's slice, CAD-RESYNC-1219's recipe as is, written here under today's names
    SP.HERE = HERE
    SP.main(step, swj)
    for old, new in (("sear_cad_profiles_2026-12-20.json", "sear_cad_profiles_2026-12-21.json"),
                     ("sear_vs_nut_2026-12-20.json", "sear_vs_nut_2026-12-21.json")):
        d = json.loads((HERE / old).read_text(encoding="utf-8"))
        lab = d["_labels"]
        tail = lab[lab.index(", STEP copy"):] if ", STEP copy" in lab else ""
        d["_labels"] = LABEL.format(sha=sw["sha256"][:16]).split(", STEP copy")[0] + tail
        d["source"] = {"task": "CAD-RESYNC-1220", "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"),
                       "how": "docs/cad/CAD-RESYNC-1220/sear_files.py (CAD-RESYNC-1219 sear_profiles.py recipe)",
                       "files": [{"cad": sw["cad"], "sha256": sw["sha256"], "mtime": mtime,
                                  "basis": "hashed by CAD-RESYNC-1220's read-only STEP export (sw_export_2026-12-21.json)"}]}
        (HERE / new).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        (HERE / old).unlink()   # the copy SP.main wrote here under the old name (the 12-20 originals stay in CAD-RESYNC-1219/)
    # 3: sear_rest
    old = json.loads(OLD_REST.read_text(encoding="utf-8"))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        vols = gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        sil = SP.silhouette([v for v in vols if v[0] == 3])
    finally:
        gmsh.finalize()
    old_sil = Polygon()
    from shapely.ops import unary_union
    old_sil = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in old["sear_B"]])
    hole = old["nose_dowel_hole_B"]
    hc = Point(hole["centre"])
    # the hole is still a hole of the new silhouette at the same place: the ring around the centre, its radius
    rings = [Polygon(r) for p in (sil.geoms if hasattr(sil, "geoms") else [sil]) for r in p.interiors]
    near = [r for r in rings if r.contains(hc)]
    hole_r = (near[0].area / 3.141592653589793) ** 0.5 if near else None
    hole_c = list(near[0].centroid.coords[0]) if near else None
    new = dict(old)
    new["source"] = {"what": old["source"]["what"], "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"),
                     "task": "CAD-RESYNC-1220",
                     "how": "docs/cad/CAD-RESYNC-1220/sear_files.py: silhouette of every body of the read-only STEP copy "
                            "(sw_export_2026-12-21.json) projected along the pivot axis, frame B as sear_profiles.py; "
                            "nose-dowel hole and roller from the 12-19 file, the hole checked on the new silhouette",
                     "files": [{"cad": sw["cad"], "sha256": sw["sha256"], "mtime": mtime,
                                "basis": "hashed by CAD-RESYNC-1220's read-only STEP export (sw_export_2026-12-21.json)"}]
                     + [f for f in old["source"]["files"] if not f["cad"].endswith("/Sear.SLDPRT")],
                     "readers": old["source"]["readers"], "previous": "docs/cad/CAD-STALE/sear_rest_2026-12-19.json"}
    new["sear_B"] = poly_list(sil)
    chk = {"area_old_mm2": round(old_sil.area, 4), "area_new_mm2": round(sil.area, 4),
           "sym_diff_mm2": round(old_sil.symmetric_difference(sil).area, 4),
           "hausdorff_mm": round(old_sil.exterior.hausdorff_distance(max(sil.geoms, key=lambda q: q.area).exterior
                                                                       if hasattr(sil, "geoms") else sil.exterior)
                                 if hasattr(old_sil, "exterior") else -1, 4),
           "nose_hole_found": bool(near), "nose_hole_r_mm": None if hole_r is None else round(hole_r, 4),
           "nose_hole_centre_shift_mm": None if hole_c is None else round(Point(hole_c).distance(hc), 4)}
    new["check_vs_2026-12-19"] = chk
    NEW_REST.write_text(json.dumps(new, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "sear_rest_check.json").write_text(json.dumps(chk, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("sear_rest:", chk)


if __name__ == "__main__":
    main(*sys.argv[1:])
