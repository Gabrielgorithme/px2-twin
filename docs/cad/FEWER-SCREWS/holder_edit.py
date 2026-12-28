"""FEWER-SCREWS, front limb holder: 1 mm thicker everywhere on its outer side (5 mm plate instead of 4), 7075 instead of 6061, R0.5 in the four long inner
corners (what his 4 mm end mill with R0.5 leaves). Both M4 stay. All its pockets are drawn on the inner face, so ONE number does it: D1@Boss-Extrude1 4 -> 5.
LimbCushion: the printed stud's neck grows with the holder's arm, Neck_L 3.1 -> 4.1. A. Riser: read back only; holders and M4 heads stand 1.0 further out.
The riser's two long edges under this holder must be broken 0.6 (they stand 0.05 from the pocket's walls); that and the hole depth go in with the riser's
own edit (docs/handoffs/FEWER-SCREWS.md). NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files."""
import math

EDITS = ["Components/FrontLimbHolder.SLDPRT", "Components/LimbCushion.SLDPRT", "Assemblies/A. Riser.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT"]
V0 = 2340.043
FACE = 777.597                                                         # mm2 of the outer face: what 1 mm adds
ROUNDS = 3.65                                                          # mm3 of the four R0.5, 17 long
OUT = 0.9659                                                           # 1.0 along the holder's outward normal, in y


def spot(c):
    return [v * 1e3 for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d) and abs(mass(d)["volume_mm3"] - V0) < 0.02, mass(d)
    for n, v in (("D1@Boss-Extrude1", 4.0), ("D1@Cut-Extrude1", 1.5), ("D1@Cut-Extrude3", 1.0), ("D1@Sketch2", 13.3), ("D1@Sketch3", 15.2)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-4, (n, dim(d, n))
    set_dim(d, "D1@Boss-Extrude1", value_mm=5.0)
    assert not rebuild(d), whats_wrong(d)
    v1 = mass(d)["volume_mm3"]
    assert abs(v1 - V0 - FACE) < 0.05, (v1, "expected", V0 + FACE, "do the pockets still start at the inner face?")
    z = sorted({round(i["origin"][2] * 1e3, 3) for _, i in find_faces(d, type="plane") if abs(abs(i["normal"][2]) - 1) < 1e-6})
    assert z == [0.0, 3.5, 4.0, 5.0], z                                # outer face, seat, arms, lips
    dim_rename(d, "D1@Boss-Extrude1", "Plate_T")
    r = fillet_named(d, "Fillet_InnerCorners", 0.5, near=[(6.65, 0, 3.5), (-6.65, 0, 3.5), (9.8, 0, 4.0), (-9.8, 0, 4.0)], radius_name="InnerCorner_R", tangent=False)
    assert not r["errors"], r
    v2 = mass(d)["volume_mm3"]
    assert abs(v2 - v1 - ROUNDS) < 0.2, (v1, v2)
    cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", "7075-T6 (SN)")
    m = mass(d)
    assert m["density_kg_m3"] > 2750 and abs(m["volume_mm3"] - v2) < 0.01, ("material not set", m)
    assert not whats_wrong(d) and len(body_list(d)) == 1, whats_wrong(d)

    q = open_doc(root + "/" + EDITS[1])
    activate(q)
    assert not whats_wrong(q), whats_wrong(q)
    assert abs(dim(q, "Neck_L@Sketch_Stud")["value_mm"] - 3.1) < 1e-4, dim(q, "Neck_L@Sketch_Stud")
    c0 = mass(q)["volume_mm3"]
    set_dim(q, "Neck_L@Sketch_Stud", value_mm=4.1)
    assert not rebuild(q), whats_wrong(q)
    c1 = mass(q)["volume_mm3"]
    assert abs(c1 - c0 - math.pi * 1.5 ** 2) < 0.05, (c0, c1)

    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    was = {c.Name2: spot(c) for c in components(a, top_only=True)}      # as saved
    a.ForceRebuild3(False)
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: spot(c) for c in components(a, top_only=True)}
    moved = {k: round(math.dist(was[k], now[k]), 3) for k in now if math.dist(was[k], now[k]) > 1e-3}
    print("moved", moved)
    holders = [k for k in now if k.startswith("FrontLimbHolder")]
    front = [k for k in now if k.startswith("M4x8") and min(math.dist(was[k], was[h]) for h in holders) < 7]
    assert len(holders) == 2 and len(front) == 4, (holders, front)
    assert set(moved) == set(holders + front) and all(abs(v - 1.0) < 0.005 for v in moved.values()), ("holders and their screws go out 1.0, nothing else moves", moved)
    for k in moved:
        assert (now[k][1] - was[k][1]) * (1 if was[k][1] > 0 else -1) > OUT - 0.01, (k, "went the wrong way")
    gaps = {h: {k: clearance(a, h, k) for k in ("RiserLeft-1", "RiserRight-1") if (now[h][1] > 0) == (k == "RiserLeft-1")} for h in holders}
    return {"volume_mm3": {"holder": [V0, v1, v2], "cushion": [c0, c1]}, "moved": moved, "gaps": gaps}
