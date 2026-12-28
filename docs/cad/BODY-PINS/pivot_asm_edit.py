"""BODY-PINS 3 of 5, A. Arm: the drawn pivot (3x33 Dowel-1, head and clip) goes out, the plain 3 x 31.4 pin comes in, on the hinge axis and centred on the bow's middle.
Run after pivot_pin_edit.py, pivot_arms_edit.py and LEVER-RING's asm_edit.py. NOT RUN YET: on a copy of the CAD folder first (sw_run_script)."""
import math

EDITS = ["Assemblies/A. Arm.SLDASM"]
NEEDS = ["Fasteners/3mm/3x31.4 Dowel.SLDPRT", "Components/PlateArm.SLDPRT", "Components/PlateArm_ M.SLDPRT"]
OLD, RIGHT, LEFT = "3x33 Dowel-1", "PlateArm_ M-1", "PlateArm-1"
OUT_Y, END_Y = 16.9, 15.7


def in_asm(c, p, vec=False):
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + k] for i in range(3)) + (0 if vec else t[9 + k] * 1e3) for k in range(3)]


def faces(c, test):
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if test(s):
                out.append((cast(f, "IFace2").GetArea(), f))
    assert out, c.Name2
    return max(out, key=lambda q: q[0])[1]


def plane_y(c, y):
    def t(s):
        if not s.IsPlane():
            return False
        n, p = in_asm(c, s.PlaneParams[:3], True), in_asm(c, [v * 1e3 for v in s.PlaneParams[3:6]])
        return abs(abs(n[1]) - 1) < 1e-6 and abs(p[1] - y) < 0.01
    return faces(c, t)


def places(a):
    return {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(a, top_only=True)}


def mate(a, kind, e1, e2, name, dist=0.0, flip=False):
    old = {m["name"] for m in mates(a)}
    a.ClearSelection2(True)
    assert cast(e1, "IEntity").Select4(False, None) and cast(e2, "IEntity").Select4(True, None), name
    m, err = cast(a, "IAssemblyDoc").AddMate5(kind, 2, flip, dist, dist, dist, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), (name, err)
    new = [m for m in mates(a) if m["name"] not in old]
    assert len(new) == 1, new
    new[0]["feature"].Name = name


def unmate(a, name):
    a.ClearSelection2(True)
    assert [m for m in mates(a) if m["name"] == name][0]["feature"].Select2(False, 0)
    assert cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), name


def edit(root):
    path = root + "/" + NEEDS[0]
    open_doc(path)
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    top = {c.Name2: c for c in components(a, top_only=True)}
    was = places(a)
    hinge = in_asm(top[RIGHT], (-111.5, 0, 0))

    def bore(s):                                                                              # the hinge's own hole: by size and by place
        if not s.IsCylinder() or abs(s.CylinderParams[6] * 1e3 - 1.525) > 0.001:
            return False
        p = in_asm(top[RIGHT], [v * 1e3 for v in s.CylinderParams[:3]])
        return math.dist((p[0], p[2]), (hinge[0], hinge[2])) < 0.1
    bad = {m["name"] for m in mates(a) if (m["error"] or {}).get("code", 0)}
    print("in error on opening:", bad)
    assert bad <= {"Concentric10", "Coincident17"}, bad                                       # the old pivot's own two mates, whose faces changed
    a.ClearSelection2(True)
    assert comp(a, OLD).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), OLD
    assert not {"Concentric10", "Coincident17"} & {m["name"] for m in mates(a)}
    c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", hinge[0] / 1e3, 0, hinge[2] / 1e3), "IComponent2")
    assert c is not None, path
    mate(a, 1, faces(top[RIGHT], bore), faces(c, lambda s: s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.5) < 0.001), "Concentric_LeverPivot")
    for flip in (False, True):                                                                # pin's end 1.2 inside the right arm's outer face; the side is read back
        end = [in_asm(c, (0, 0, z)) for z in (-1.0, -32.4)]
        near = min(end, key=lambda p: p[1])[1]
        mate(a, 5, plane_y(c, near), plane_y(top[RIGHT], -OUT_Y), "LeverPivot_Middle", (OUT_Y - END_Y) / 1e3, flip)
        a.EditRebuild3()
        y = sorted(in_asm(c, (0, 0, z))[1] for z in (-1.0, -32.4))
        if max(abs(y[0] + END_Y), abs(y[1] - END_Y)) < 1e-3:
            break
        unmate(a, "LeverPivot_Middle")
    assert max(abs(y[0] + END_Y), abs(y[1] - END_Y)) < 1e-3, ("the pin is not in the middle", y)
    at = in_asm(c, (0, 0, -1.0))
    assert math.dist((at[0], at[2]), (hinge[0], hinge[2])) < 0.01, ("the pin is not on the hinge", at, hinge)
    a.ForceRebuild3(False)
    assert not whats_wrong(a), whats_wrong(a)
    now = places(a)
    moved = [k for k in was if k != OLD and max(abs(p - q) for p, q in zip(was[k], now[k])) > 1e-6]
    assert not moved and len(now) == len(was), moved
    gaps = {k: clearance(a, c.Name2, k) for k in (LEFT, RIGHT)}
    assert not any(g["interferes"] for g in gaps.values()), gaps
    return {"pin": c.Name2, "ends_y": y, "gaps": {k: g["distance_mm"] for k, g in gaps.items()}}
