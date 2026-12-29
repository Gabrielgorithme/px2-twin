"""EAR-AND-NECK's edge break on the lever's middle arm, both halves: R0.25 on the edge that peaks at (-38.8, 7.9, 0). The stress there climbs with every finer mesh; the study asks 0.2 to 0.3."""
import math

EDITS = ["Components/PlateMidarmV2.SLDPRT", "Components/PlateMidarmV2_M.SLDPRT", "Assemblies/A. Arm.SLDASM"]


def edit(root):
    left, right = (open_doc(root + "/" + e) for e in EDITS[:2])
    v = [mass(q)["volume_mm3"] for q in (left, right)]
    activate(left)
    r = fillet_named(left, "NeckEdgeBreak", 0.25, near=[(-38.8, 7.9, 0)], radius_name="NeckEdge_R", tangent=False)
    assert not r["errors"] and not rebuild(left), (r, whats_wrong(left))
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    w = [mass(q)["volume_mm3"] for q in (left, right)]
    assert all(0.15 < a - b < 0.25 for a, b in zip(v, w)), (v, w)
    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    f = [i for _, i in find_faces(left, feature_name="NeckEdgeBreak")]
    return {"volume_mm3": list(zip(v, w)), "faces": [(i["type"], round(i["area_mm2"], 2)) for i in f]}
