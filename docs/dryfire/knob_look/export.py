"""KNOB-LOOK: STEP drafts of the shapes, whole bar with both hands, in the frame of his Tensioner part (B's knob on its own axis, foot at 0). Volumes and grams -> export.json.

    python -m docs.dryfire.knob_look.export"""
import json

import gmsh
import numpy as np

from docs.dryfire.knob_look import model as M

A_GEO, B_GEO = dict(floor=16.6), M.PICK_B
RHO, FE = 2.81e-3, 7.85e-3
a = M.G.AFFINE
R = np.array([a[0:3], a[4:7], a[8:11]], float)
t = np.array([a[3], a[7], a[11]])
BACK = [*np.c_[R.T, -R.T @ t].ravel()]


def whole(occ, half):
    """The other hand is the mirror image about the bar's middle."""
    c = occ.copy([(3, half)])
    occ.mirror(c, 0, 1, 0, -M.G.Y_SYM)
    w, _ = occ.fuse([(3, half)], c)
    occ.affineTransform(w, BACK)
    return M.one(w, "whole bar")


def run(name, build, geo):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    build(gmsh, **geo)
    ids = [q for _, q in gmsh.model.getEntities(3)]
    vol = [occ.getMass(3, i) for i in ids]
    if len(ids) > 1:
        occ.remove([(3, ids[2])], recursive=True)
        k = [(3, ids[1])]
        occ.translate(k, -M.S[0], -M.S[1], -M.Z1)
        spare = occ.copy(k)
        occ.remove(k, recursive=True)
    w = whole(occ, ids[0])
    occ.synchronize()
    out = dict(bar_mm3=round(occ.getMass(3, w[0][1]), 1), bar_g=round(occ.getMass(3, w[0][1]) * RHO, 2))
    if len(ids) > 1:
        out |= dict(knob_mm3=round(vol[1], 1), knob_g=round(vol[1] * RHO, 2), screw_g_about=round(vol[2] * FE, 2))
    bb = gmsh.model.occ.getBoundingBox(*w[0])
    out["bar_box"] = [round(v, 2) for v in bb]
    keep = w[0]
    if len(ids) > 1:
        occ.remove([keep], recursive=True)
        occ.synchronize()
        gmsh.write(str(M.HERE / f"CableKnob_{name}.step"))
        gmsh.finalize()
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        build(gmsh, **geo)
        occ = gmsh.model.occ
        occ.remove([(3, ids[1]), (3, ids[2])], recursive=True)
        whole(occ, ids[0])
        occ.synchronize()
    gmsh.write(str(M.HERE / f"Tensioner_{name}.step"))
    gmsh.finalize()
    return out


if __name__ == "__main__":
    o = dict(label="computed from the shapes; 7075 2.81, steel 7.85 g/cm3", A=run("A", M.post, A_GEO), B=run("B", M.knob, B_GEO))
    old = dict(bar=80.16, knob=1.80, screw=22.94, washer=6.22, nut=5.96)      # his part's mass, and the twin's volumes of 12-30
    o["today"] = old | dict(all_g=round(old["bar"] + 2 * (old["knob"] + old["screw"] + old["washer"] + old["nut"]), 1))
    o["A"]["all_g"] = o["A"]["bar_g"]
    o["B"]["all_g"] = round(o["B"]["bar_g"] + 2 * (o["B"]["knob_g"] + o["B"]["screw_g_about"]), 1)
    (M.HERE / "export.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o))
