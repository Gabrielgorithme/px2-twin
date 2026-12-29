"""FEWER-SCREWS, front limb holder: 2 mm thicker in the middle, on its outer side (6 mm plate instead of 4), the arms 2.7 thick instead of 3.0, 7075 instead of
6061, R0.5 in the four long inner corners (what his 4 mm end mill with R0.5 leaves). Both M4 stay, 10 long instead of 8. Flat back, all from one side.
Its pockets are drawn on the inner face, so TWO numbers do it: D1@Boss-Extrude1 4 -> 6 and D1@Cut-Extrude3 (arms' pocket) 1 -> 3.3.
LimbCushion: 2.3 mm taller at its base so that it still meets the limb at the same place, D1@Boss-Extrude1 7.5 -> 9.8; its stud's neck follows the thinner arm, Neck_L 3.1 -> 2.8.
A. Riser: holders and their M4 heads stand 2.0 further out, the cushions' bases 2.3; the limbs and the riser don't move. Its four M4x8 become M4x10.
The riser's two long edges under this holder must be broken 0.6 (they stand 0.05 from the pocket's walls); that and the hole depth go in with the riser's
own edit (docs/handoffs/FEWER-SCREWS.md). NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files.
V2 for POSTS-SCREWS-CAD (28 December): only the left pair's seed M4x8-2 is replaced by hand; -3 (pattern) and -6, -7 (MirrorComponent2) are copies and should follow. What is left over is replaced one by one.
Left is y < 0 in A. Riser's own frame (the old gap check had the sides crossed). EditRebuild3 only."""
import math

EDITS = ["Components/FrontLimbHolder.SLDPRT", "Components/LimbCushion.SLDPRT", "Assemblies/A. Riser.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT"]
V0 = 2340.043
DV = 472.35                                                            # 2 mm more over the outer face (777.597 mm2), 2.3 mm less under the arms (470.80 mm2)
ROUNDS = 3.65                                                          # mm3 of the four R0.5, 17 long
SEED = "M4x8-2"
OUT = 1.9319                                                           # 2.0 along the holder's outward normal, in y


def spot(c):
    return [v * 1e3 for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d) and abs(mass(d)["volume_mm3"] - V0) < 0.02, mass(d)
    for n, v in (("D1@Boss-Extrude1", 4.0), ("D1@Cut-Extrude1", 1.5), ("D1@Cut-Extrude3", 1.0), ("D1@Sketch2", 13.3), ("D1@Sketch3", 15.2)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-4, (n, dim(d, n))
    set_dim(d, "D1@Boss-Extrude1", value_mm=6.0)
    set_dim(d, "D1@Cut-Extrude3", value_mm=3.3)
    assert not rebuild(d), whats_wrong(d)
    v1 = mass(d)["volume_mm3"]
    assert abs(v1 - V0 - DV) < 0.05, (v1, "expected", V0 + DV, "do the pockets still start at the inner face?")
    z = sorted({round(f.GetClosestPointOn(0, 0, 0)[2] * 1e3, 3) for f, i in find_faces(d, type="plane") if abs(abs(i["normal"][2]) - 1) < 1e-6})
    assert z == [0.0, 2.7, 4.5, 6.0], z                                # outer face, seat, arms, lips
    dim_rename(d, "D1@Boss-Extrude1", "Plate_T")
    dim_rename(d, "D1@Cut-Extrude3", "ArmPocket_Depth")
    r = fillet_named(d, "Fillet_InnerCorners", 0.5, near=[(6.65, 0, 4.5), (-6.65, 0, 4.5), (9.8, 0, 2.7), (-9.8, 0, 2.7)], radius_name="InnerCorner_R", tangent=False)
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
    assert abs(dim(q, "D1@Boss-Extrude1")["value_mm"] - 7.5) < 1e-4, dim(q, "D1@Boss-Extrude1")
    c0 = mass(q)["volume_mm3"]
    assert abs(dim(q, "Neck_L@Sketch_Stud")["value_mm"] - 3.1) < 1e-4, dim(q, "Neck_L@Sketch_Stud")
    set_dim(q, "D1@Boss-Extrude1", value_mm=9.8)
    set_dim(q, "Neck_L@Sketch_Stud", value_mm=2.8)
    assert not rebuild(q), whats_wrong(q)
    c1 = mass(q)["volume_mm3"]
    assert abs(c1 - c0 - 2.3 * 239.55 + 0.3 * math.pi * 1.5 ** 2) < 0.1, (c0, c1)

    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    was = {c.Name2: spot(c) for c in components(a, top_only=True)}      # as saved
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: spot(c) for c in components(a, top_only=True)}
    moved = {k: round(math.dist(was[k], now[k]), 3) for k in now if math.dist(was[k], now[k]) > 1e-3}
    print("moved", moved)
    holders = [k for k in now if k.startswith("FrontLimbHolder")]
    front = [k for k in now if k.startswith("M4x8") and min(math.dist(was[k], was[h]) for h in holders) < 7]
    rubber = [k for k in now if k.startswith("LimbCushion")]
    assert len(holders) == 2 and len(front) == 4 and len(rubber) == 4, (holders, front, rubber)
    assert set(moved) == set(holders + front + rubber) and all(abs(v - (2.3 if k in rubber else 2.0)) < 0.005 for k, v in moved.items()), ("holders and screws go out 2.0, cushions 2.3, nothing else moves", moved)
    for k in moved:
        assert (now[k][1] - was[k][1]) * (1 if was[k][1] > 0 else -1) > OUT - 0.01, (k, "went the wrong way")
    # the four screws: 10 long, same head, same place
    new = root + "/Fasteners/M4/M4x10.SLDPRT"
    open_doc(new)
    activate(a)
    front_now = lambda: [c.Name2 for c in components(a, top_only=True) if c.Name2.startswith("M4x8") and any(math.dist(spot(c), now[k]) < 0.002 for k in front)]  # noqa: E731
    for i in range(len(front)):
        left = sorted(front_now(), key=lambda n: (n != SEED, n))
        if not left:
            break
        k = left[0]
        print("replacing", k, "still 8 long:", left)
        a.ClearSelection2(True)
        assert comp(a, k).Select4(False, None, False), k
        assert cast(a, "IAssemblyDoc").ReplaceComponents2(new.replace("/", "\\"), "", False, 0, True), k
        a.EditRebuild3()
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    assert not front_now(), front_now()
    after = {c.Name2: spot(c) for c in components(a, top_only=True)}
    longer = [k for k in after if k.startswith("M4x10")]
    assert len(longer) >= 4 and all(min(math.dist(now[k], after[q]) for q in longer) < 0.002 for k in front), ("an M4x10 is not where the M4x8 stood", longer)
    gaps = {h: {k: clearance(a, h, k) for k in ("RiserLeft-1", "RiserRight-1") if (now[h][1] < 0) == (k == "RiserLeft-1")} for h in holders}
    return {"volume_mm3": {"holder": [V0, v1, v2], "cushion": [c0, c1]}, "moved": moved, "gaps": gaps}


def cushion_edge(root):
    """Second step (FN="cushion_edge"): the cushion's straight base edge is rounded 0.6, so it doesn't stand on the holder's new R0.5 corner (0.16 mm3 of overlap each, found by the clash check on the copy). Printed part."""
    d = open_doc(root + "/" + EDITS[1])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 2128.913) < 0.05, v0
    r = fillet_named(d, "Fillet_BaseEdge", 0.6, near=[(7.5, 0, 0)], radius_name="BaseEdge_R", tangent=False)
    assert not r["errors"] and not rebuild(d), (r, whats_wrong(d))
    v1 = mass(d)["volume_mm3"]
    assert abs(v0 - v1 - (1 - math.pi / 4) * 0.36 * 17) < 0.02, (v0, v1)
    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    was = {c.Name2: spot(c) for c in components(a)}
    a.EditRebuild3()
    assert not whats_wrong(a) and all(math.dist(was[c.Name2], spot(c)) < 1e-3 for c in components(a)), whats_wrong(a)
    hits = {n: interference(a, "LimbCushion-%d" % n, ["FrontLimbHolder-%d" % h])["hits"] for n, h in ((1, 1), (2, 1), (3, 2), (4, 2))}
    assert not any(hits.values()), hits
    return {"volume_mm3": (v0, v1), "overlaps with the holder": 0}
