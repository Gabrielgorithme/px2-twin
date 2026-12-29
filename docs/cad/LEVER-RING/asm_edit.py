"""LEVER-RING, A. Arm: run last, after arms_edit, midarm_edit and pin_edit. The crank hole's faces are new and the old pin head's recess is gone:
Concentric7, Concentric11 and Concentric21 get the new bores, Coincident18 (pin end on the recess floor) becomes CrankPin_Middle: pin end 2.5 inside
the right arm's outer face, so the 24 pin stands from 12 to 12 either side of the middle. Nothing else moves except the rear M3x8, which follows its hole.
Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: how each concentric reads its lost face; the script gives both faces again, so it does not depend on it."""
import math

EDITS = ["Assemblies/A. Arm.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]
PIN = "3x27 Dowel-1"
RIGHT = "PlateArm_ M-1"
CONCENTRIC = {"Concentric7": ("PlateArm_ M-1", "PlateMidarmV2_M-1"), "Concentric11": ("PlateArm_ M-1", "3x27 Dowel-1"), "Concentric21": ("PlateArm-1", "3x27 Dowel-1")}
CRANK = (86.4, 0.0)                                                    # crank axis in A. Arm, x and z
MID_R = "PlateMidarmV2_M-1"
SCREW = "M3x8-1"                                                       # the rear tie screw
SCREW_HOLES = ((12.6364, -36.1676), (9.0864, -40.6676))                # its hole in the right mid arm's own x, y: old, new (midarm_edit.py)
PIN_Y = (-14.5, -13.0)                                                 # the pin file's origin, old and new; its body runs 1 to 25 below it


def in_asm(c, p, vec=False):
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + k] for i in range(3)) + (0 if vec else t[9 + k] * 1e3) for k in range(3)]


def surfaces(c):
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            yield f, cast(cast(f, "IFace2").GetSurface(), "ISurface")


def on_crank(c):
    """The component's 3 mm cylinder on the crank axis (the largest, if several)."""
    out = []
    for f, s in surfaces(c):
        if s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.5) < 0.06:
            p = in_asm(c, [v * 1e3 for v in s.CylinderParams[:3]])
            if math.dist((p[0], p[2]), CRANK) < 0.1:
                out.append((cast(f, "IFace2").GetArea(), f))
    assert out, (c.Name2, "no bore on the crank axis")
    return max(out, key=lambda q: q[0])[1]


def flat_at(c, y):
    """The component's largest plane square to y at that height."""
    out = []
    for f, s in surfaces(c):
        if s.IsPlane():
            n, p = in_asm(c, s.PlaneParams[:3], True), in_asm(c, [v * 1e3 for v in s.PlaneParams[3:6]])
            if abs(abs(n[1]) - 1) < 1e-6 and abs(p[1] - y) < 0.01:
                out.append((cast(f, "IFace2").GetArea(), f))
    assert out, (c.Name2, "no plane at y", y)
    return max(out, key=lambda q: q[0])[1]


def places(d):
    return {c.Name2: [v * (1e3 if 9 <= i < 12 else 1) for i, v in enumerate(cast(c.Transform2, "IMathTransform").ArrayData[:12])] for c in components(d, top_only=True)}


def off_axis(top, now, hole):
    """How far the rear screw stands from a hole of the right mid arm, across their common y axis, mm."""
    h = in_asm(top[MID_R], (hole[0], hole[1], 0.0))
    return math.dist((h[0], h[2]), (now[SCREW][9], now[SCREW][11]))


def way(d):
    """Which way the pin points: turned end for end, its mates hold just as well, so it is looked at each time."""
    return places(d)[PIN][6:9]


def same_way(a, b):
    return sum(u * v for u, v in zip(a, b)) > 0.999


def bad(d):
    return [m["name"] for m in mates(d) if (m["error"] or {}).get("code", 0)]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    top = {c.Name2: c for c in components(d, top_only=True)}
    was = places(d)                                                    # as saved: the lost mates let nothing move by themselves
    assert math.dist(was[PIN][9:12], (CRANK[0], PIN_Y[0], CRANK[1])) < 0.01, was[PIN]
    # the rear screw may still be over its old hole or have followed already when the file opens: both are right here
    assert min(off_axis(top, was, h) for h in SCREW_HOLES) < 0.01, (SCREW, was[SCREW], "is not the rear screw")
    byname = {m["name"]: m for m in mates(d)}
    print("in error on opening:", bad(d))
    assert set(bad(d)) <= set(CONCENTRIC) | {"Coincident18"}, bad(d)

    # the pin's old end mate goes first, or it pulls the pin while the bores are given back
    d.ClearSelection2(True)
    assert byname["Coincident18"]["feature"].Select2(False, 0)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), "Coincident18 stays"
    for n, (a, b) in CONCENTRIC.items():
        f = [m for m in mates(d) if m["name"] == n][0]["feature"]
        x = cast(f.GetDefinition(), "IConcentricMateFeatureData")
        first = x.MateAlignment
        for turn in (first, 1 - first if first in (0, 1) else 0):
            x.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [on_crank(top[a]), on_crank(top[b])])
            x.MateAlignment = turn
            f.ModifyDefinition(x, d, None)
            d.EditRebuild3()
            if n not in bad(d) and same_way(way(d), was[PIN][6:9]):
                break
            x = cast(f.GetDefinition(), "IConcentricMateFeatureData")
        assert n not in bad(d) and same_way(way(d), was[PIN][6:9]), (n, "still in error, or the pin is turned", way(d))
        moved = turned(was, places(d))
        assert not [k for k in moved if k not in (PIN, SCREW)], (n, moved)

    # pin end 2.5 inside the right arm's outer face: the side is read back, not trusted
    old = {m["name"] for m in mates(d)}
    end = in_asm(top[PIN], (0, 0, -1.0))[1]
    out_y = -14.5
    for align, flip in ((0, False), (0, True), (1, False), (1, True)):
        d.ClearSelection2(True)
        assert cast(flat_at(top[PIN], end), "IEntity").Select4(False, None) and cast(flat_at(top[RIGHT], out_y), "IEntity").Select4(True, None)
        m, err = cast(d, "IAssemblyDoc").AddMate5(5, align, flip, 0.0025, 0.0025, 0.0025, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
        if m is None:
            continue
        d.EditRebuild3()
        y = places(d)[PIN][10]
        new = [q for q in mates(d) if q["name"] not in old]
        assert len(new) == 1, new
        print("pin end mate", align, flip, err, y, bad(d))
        if abs(y - PIN_Y[1]) < 1e-3 and same_way(way(d), was[PIN][6:9]) and not bad(d):
            break
        d.ClearSelection2(True)
        assert new[0]["feature"].Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
        end = in_asm(top[PIN], (0, 0, -1.0))[1]
    assert abs(y - PIN_Y[1]) < 1e-3 and same_way(way(d), was[PIN][6:9]), ("the pin is not in the middle", y)
    new[0]["feature"].Name = "CrankPin_Middle"

    d.ClearSelection2(True)
    d.ForceRebuild3(False)
    now = places(d)
    moved = turned(was, now)
    assert set(moved) <= {PIN, SCREW}, moved
    assert off_axis(top, now, SCREW_HOLES[1]) < 0.01, ("the rear screw is not in its new hole", now[SCREW])
    assert abs(now[SCREW][10] - was[SCREW][10]) < 1e-3 and abs(abs(now[SCREW][7]) - 1) < 1e-6, ("the rear screw's height or direction", now[SCREW])
    assert not bad(d) and not whats_wrong(d), (bad(d), whats_wrong(d))
    gaps = {"%s / %s" % (a, b): clearance(d, a, b) for a, b in
            ((LEFT_ARM, "PlateMidarmV2-2"), (RIGHT, "PlateMidarmV2_M-1"), (PIN, LEFT_ARM), (PIN, RIGHT))}
    return {"moved_mm": moved, "gaps": {k: (v["distance_mm"], v["interferes"]) for k, v in gaps.items()}}


LEFT_ARM = "PlateArm-1"


def turned(a, b):
    """Components whose place or direction changed: name -> mm. The pin's and the rear screw's own spin do not count."""
    out = {}
    for k in a:
        go = math.dist(a[k][9:12], b[k][9:12])
        spin = 0 if k in (PIN, SCREW) else max(abs(p - q) for p, q in zip(a[k][:9], b[k][:9]))
        if go > 1e-3 or spin > 1e-5:
            out[k] = round(go, 4)
    return out
