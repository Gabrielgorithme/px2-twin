"""LEVER-MAGNET, hand bar (ArmSpacer): the magnet's round pocket 2.8 -> 2.2 deep, in its own cut. 1.26 mm then stays over the front screw hole (0.66 today).
The circle (Sketch8, D1 6.2, D3 14.893) stays as it is. The records name the sketch, not the cut: the script finds the cut that uses it.
Run it after LEVER-RING's arms_edit.py: this part is built on PlateArm.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: the cut's depth may be held by something else than one 2.8 dimension; then the script stops before any change."""
import math

EDITS = ["Components/ArmSpacer.SLDPRT"]
NEEDS = ["Components/PlateArm.SLDPRT"]
VOLUME = (1096.793, 1114.907)            # shape.json


def pocket(d):
    """(wall area, floor area) of the 6.2 pocket."""
    wall = [i for _, i in find_faces(d, type="cylinder", radius_mm=3.1) if i["concave"]]
    assert wall, "no 6.2 pocket"
    ax = wall[0]["axis"]
    floor = [i for _, i in find_faces(d, type="plane") if abs(abs(sum(a * b for a, b in zip(i["normal"], ax))) - 1) < 1e-6 and abs(i["area_mm2"] - math.pi * 3.1**2) < 0.01]
    assert len(floor) == 1, floor
    return round(sum(i["area_mm2"] for i in wall), 3), floor[0]["area_mm2"]


def lengths(f):
    """{name: mm} of the feature's own length dimensions."""
    out, x = {}, f.GetFirstDisplayDimension()
    while x is not None:
        q = cast(cast(x, "IDisplayDimension").GetDimension2(0), "IDimension")
        if q is not None and q.GetType() == 0:
            out["@".join(q.FullName.split("@")[:2])] = q.SystemValue * 1e3
        x = f.GetNextDisplayDimension(x)
    return out


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)

    # 1. the bar this was worked out on
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    assert abs(dim(d, "D1@Sketch8")["value_mm"] - 6.2) < 1e-5 and abs(dim(d, "D3@Sketch8")["value_mm"] - 14.892854) < 1e-4
    wall, _ = pocket(d)
    assert abs(wall - math.pi * 6.2 * 2.8) < 0.02, wall
    tree = [f.Name for f in features(d)]

    # 2. the cut that uses Sketch8, and its one 2.8
    cuts = []
    for f in features(d):
        s = cast(f.GetFirstSubFeature(), "IFeature")
        while s is not None:
            if s.Name == "Sketch8":
                cuts.append(f)
            s = cast(s.GetNextSubFeature(), "IFeature")
    assert len(cuts) == 1, [f.Name for f in cuts]
    depth = {k: v for k, v in lengths(cuts[0]).items() if k.endswith("@" + cuts[0].Name)}
    print("cut", cuts[0].Name, cuts[0].GetTypeName2(), depth)
    hit = [k for k, v in depth.items() if abs(v - 2.8) < 1e-4]
    assert len(hit) == 1, depth
    set_dim(d, hit[0], value_mm=2.2)
    dim_rename(d, hit[0], "MagnetPocket_Depth")
    dim_rename(d, "D1@Sketch8", "MagnetPocket_D")
    assert not rebuild(d), whats_wrong(d)

    # 3. read back
    assert [f.Name for f in features(d)] == tree, "the tree changed"
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.02, v
    wall, floor = pocket(d)
    assert abs(wall - math.pi * 6.2 * 2.2) < 0.02, wall
    assert len(body_list(d)) == 1
    return {"volume_mm3": v, "pocket_wall_mm2": wall, "pocket_floor_mm2": floor}
