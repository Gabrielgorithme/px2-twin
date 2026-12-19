"""Frame plates from Gabriel's untouched CAD (read 12-18 20:19, PX2.SLDASM Load, read-only): world (= frame B)
y range and x-z silhouette in the trigger zone, from SolidWorks' face triangulation; compared with the 11-30 snapshot
that hw_geom.plates() loads. Writes docs/sear_cad/plates_rb_s9.json."""
import json
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union
R = json.load(open("scratch/s9/rb_all.json"))
CLIP = box(-245, -60, -165, 40)
out = {}
env = json.load(open("data/cad_snapshots/2026-11-30_trigger_zone_envelope.json"))
old = {n["name"]: n for n in env["neighbours"]}
for nm, p in R["parts"].items():
    if "Plate" not in nm:
        continue
    T = p["transform"]; Rm, o = T[:9], T[9:]
    W = lambda q: [q[0]*Rm[0]+q[1]*Rm[3]+q[2]*Rm[6]+o[0], q[0]*Rm[1]+q[1]*Rm[4]+q[2]*Rm[7]+o[1], q[0]*Rm[2]+q[1]*Rm[5]+q[2]*Rm[8]+o[2]]
    tris, ys = [], []
    for f in p["faces"]:
        for t in f["tris"]:
            w = [W(t[3*j:3*j+3]) for j in range(3)]
            ys += [v[1] for v in w]
            pg = Polygon([(v[0], v[2]) for v in w])
            if pg.area > 1e-9:
                tris.append(pg.buffer(1e-5))
    S = unary_union(tris).buffer(-1e-5).intersection(CLIP)
    yfaces = []
    for f in p["faces"]:
        nw = [f["normal"][0]*Rm[0]+f["normal"][1]*Rm[3]+f["normal"][2]*Rm[6], f["normal"][0]*Rm[1]+f["normal"][1]*Rm[4]+f["normal"][2]*Rm[7], f["normal"][0]*Rm[2]+f["normal"][1]*Rm[5]+f["normal"][2]*Rm[8]]
        if abs(abs(nw[1]) - 1) > 1e-6:
            continue
        ws = [[W(t[3*j:3*j+3]) for j in range(3)] for t in f["tris"]]
        G = unary_union([Polygon([(v[0], v[2]) for v in w]).buffer(1e-5) for w in ws]).buffer(-1e-5).intersection(CLIP)
        if G.is_empty:
            continue
        yfaces.append({"y_B": round(ws[0][0][1], 4), "normal_y": round(nw[1]), "area_in_box_mm2": round(G.area, 2), "region_B_xz": mapping(G.simplify(0.005))})
    rec = {"file": p["file"], "volume_mm3": p["volume_mm3"], "y_range_B": [round(min(ys), 3), round(max(ys), 3)],
           "silhouette_B_xz": mapping(S.simplify(0.005)), "y_faces": yfaces, "area_in_box_mm2": round(S.area, 2)}
    key = nm if nm in old else None
    if key:
        O = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in old[key]["silhouette_B_clipped"]]).intersection(CLIP)
        rec["vs_1130"] = {"old_area": round(O.area, 2), "added_mm2": round(S.difference(O).area, 2), "removed_mm2": round(O.difference(S).area, 2),
                          "old_y_range": old[key]["y_range_B"], "added_bounds": [round(v, 2) for v in S.difference(O).bounds] if not S.difference(O).is_empty else None}
    out[nm] = rec
    print(nm, [(q["y_B"], q["normal_y"], q["area_in_box_mm2"]) for q in yfaces])
    print(nm, rec["y_range_B"], rec["area_in_box_mm2"], rec.get("vs_1130"))
json.dump({"_labels": "geometry read from Gabriel's CAD 12-18 (SolidWorks face triangulation, chord error ~0.01 mm)", "frame": "B = PX2 world, Load, as saved", "plates": out},
          open("docs/sear_cad/plates_rb_s9.json", "w", encoding="utf-8", newline="\n"))
