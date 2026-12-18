"""Gabriel's untouched trigger halves (read 12-18 from PX2.SLDASM, read-only) -> {z: [{"outer", "edges": [ring]}]} in
model mm (the format of trigL_faces_rb_s8.json), one entry per z-normal planar face level. Each face's region is the
union of SolidWorks' own face triangulation (GetTessTriangles), checked against the face area."""
import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = json.load(open("scratch/s9/rb_all.json"))
for part, out in (("TriggerLeft-1", "docs/sear_cad/trigL_faces_rb_s9.json"), ("TriggerRight-1", "docs/sear_cad/trigR_faces_rb_s9.json")):
    p = R["parts"][part]
    F = {}
    for f in p["faces"]:
        if abs(abs(f["normal"][2]) - 1) > 1e-6:
            continue
        z = str(round(f["point_mm"][2], 4))
        U = unary_union([Polygon([(t[0], t[1]), (t[3], t[4]), (t[6], t[7])]).buffer(1e-6) for t in f["tris"]]).buffer(-1e-6)
        geoms = getattr(U, "geoms", [U])
        for g in geoms:
            F.setdefault(z, []).append({"outer": True, "face_area_mm2": f["area_mm2"], "poly_area_mm2": round(g.area, 3),
                                        "edges": [[[round(x, 4), round(y, 4)] for x, y in g.exterior.coords]]})
            for h in g.interiors:
                F[z].append({"outer": False, "edges": [[[round(x, 4), round(y, 4)] for x, y in h.coords]]})
    open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(F, separators=(",", ":")) + "\n")
    print(out, {z: [round(l.get("poly_area_mm2", 0), 2) for l in v if l["outer"]] for z, v in F.items()},
          {z: sorted({l["face_area_mm2"] for l in v if l["outer"]}) for z, v in F.items()})
