"""Gabriel's 11:13 Tensioner vs the 12-04 reshape (and CAD-A3's STEP), placed in frame B as sync_fe does.
Boolean differences and the faces near the root point B(-217.67, 10.5, 17.99). Read-only on STEP copies."""
import json, math, sys
import gmsh
P = (-217.67, 10.5, 17.99)
ORIGIN = (-247.487, -0.05, 23.0)
steps = dict(old=sys.argv[1], new=sys.argv[2])
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ
tags = {}
for k, s in steps.items():
    ents = occ.importShapes(s); v = [e for e in ents if e[0] == 3]
    occ.rotate(v, 0, 0, 0, 1, 0, 0, math.pi / 2); occ.translate(v, *ORIGIN); tags[k] = v
occ.synchronize()
out = {}
for k, v in tags.items():
    out[k + "_volume_mm3"] = round(sum(occ.getMass(3, t) for _, t in v), 3)
def diff(a, b, name):
    aa = occ.copy(tags[a]); bb = occ.copy(tags[b])
    r, _ = occ.cut(aa, bb); occ.synchronize()
    pieces = []
    for _, t in r:
        m = occ.getMass(3, t)
        if m < 0.01: continue
        bx = occ.getBoundingBox(3, t); c = occ.getCenterOfMass(3, t)
        pieces.append(dict(vol=round(m, 3), centre=[round(x, 2) for x in c], box=[round(x, 2) for x in bx]))
    out[name] = sorted(pieces, key=lambda p: -p["vol"])
    occ.remove(r, recursive=True); occ.synchronize()
diff("new", "old", "added_new_minus_old"); diff("old", "new", "removed_old_minus_new")
# faces within 2.5 mm of P, per shape
for k, v in tags.items():
    fl = []
    for _, f in gmsh.model.getBoundary(v, oriented=False, combined=False):
        bx = occ.getBoundingBox(2, f)
        if all(bx[i] - 2.5 <= P[i] <= bx[i + 3] + 2.5 for i in range(3)):
            fl.append(dict(face=f, type=gmsh.model.getType(2, f), box=[round(x, 2) for x in bx]))
    out[k + "_faces_near_P"] = fl
gmsh.finalize()
print(json.dumps(out, indent=1))
