import json, sys
import numpy as np, trimesh
from shapely.geometry import Polygon
sys.path.insert(0, ".")
d = json.load(open("docs/fe/crosscheck/inputs/midbr_groove_outline.json"))
prisms = []
for key, (y0, y1) in (("groove_inner", (3.4, 6.2)), ("outer_through", (6.2, 7.6))):
    for pc in d[key]["pieces"]:
        pg = Polygon(pc["outline_B"]).buffer(0.02, join_style="mitre", mitre_limit=2.0).simplify(0.003)   # +0.02 mm: no face coplanar with the slot flank (gmsh fails on the slivers)
        print(key, round(pg.area, 2), pc["area_mm2"])
        pr = trimesh.creation.extrude_polygon(pg, y1 - y0)
        pr.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0], [0, 0, 0, 1]], float))
        prisms.append(pr)
g = trimesh.boolean.union(prisms, engine="manifold")
print("volume", round(g.volume, 2), g.is_volume, g.bounds)
g.export("docs/fe/crosscheck/inputs/groove_drawn_68p41_prism.stl")
