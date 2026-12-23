"""BOLT-GUIDE-WALL-CAD: the BoltGuide's wall top 1.78 -> 1.98 mm above the trough bottom (D4@Sketch1), nothing else.

Both 20 deg slopes are cut by Sketch_ZoneA, which already reaches z 2.2, so they carry on to the new top; Fillet1 (R5)
follows its four top edges.
"""
import math

EDITS = ["Components/BoltGuide.SLDPRT"]
DIM = "D4@Sketch1"
OLD = 1.78
NEW = 1.98


def all_dims(d):
    """Every dimension of every feature, by name, in SI units."""
    out = {}
    for f in features(d):
        f = cast(f, "IFeature")
        dd = f.GetFirstDisplayDimension()
        while dd is not None:
            m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            out[m.FullName] = round(m.SystemValue, 9)
            dd = f.GetNextDisplayDimension(dd)
    return out


def surfaces(d):
    """Planes that lean along the bar (angle from flat, deg) and cylinders across it (radius, axis x and z), mm."""
    lean, rounds, box = [], [], None
    bs = bodies(d)
    assert len(bs) == 1, "not one body"
    for f in bs[0].GetFaces():
        f = cast(f, "IFace2")
        s = cast(f.GetSurface(), "ISurface")
        b = [round(v * 1e3, 3) for v in f.GetBox()]
        if s.IsPlane():
            n = s.PlaneParams[:3]
            a = math.degrees(math.acos(min(abs(n[2]), 1.0)))
            if abs(n[1]) < 1e-6 and a < 85:
                lean.append([round(a, 3), b[0], b[3], b[2], b[5], round(b[4] - b[1], 3)])
        elif s.IsCylinder():
            p = s.CylinderParams
            if abs(p[4]) > 0.999:
                rounds.append([round(p[6] * 1e3, 3), round(p[0] * 1e3, 3), round(p[2] * 1e3, 3), b[0], b[3]])
    return {"planes_angle_x0_x1_z0_z1_width": sorted(lean), "rounds_R_x_z_x0_x1": sorted(rounds)}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), "rebuild errors before the edit"
    before, shape0, v0 = all_dims(d), surfaces(d), mass(d)["volume_mm3"]
    assert abs(d.Parameter(DIM).SystemValue * 1e3 - OLD) < 1e-6, "D4@Sketch1 is not 1.78"
    set_dim(d, DIM, value_mm=NEW)
    assert d.ForceRebuild3(False), "the rebuild failed"
    assert not whats_wrong(d), "rebuild errors after the edit"
    after = all_dims(d)
    changed = {k: [before.get(k), after.get(k)] for k in set(before) | set(after) if before.get(k) != after.get(k)}
    assert len(changed) == 1 and list(changed)[0].startswith(DIM), "other dimensions changed: " + str(changed)
    for n in ("Sketch1", "Sketch_ZoneA"):
        assert cast(feature(d, n).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, n + " is not fully defined"
    v = mass(d)["volume_mm3"]
    assert v > v0, "no metal was added"
    return {"dims_changed": changed, "n_dims": len(after), "volume_mm3": [v0, v], "before": shape0, "after": surfaces(d)}
