"""Run on a copy, then on his files, 28 December. The coordinator settled the plate on 12-28. 0.3 round on the lever pivot hole's outer edge.
The spec says "middle plate". BODY-PINS' solve has the plates as one block and its worst place at 12.5 mm from the bow's middle: that is the OUTER plate's outer face
(SliderBody_OutPlateV2, 10.5 to 12.5), the one the arm stands against. The middle plate's hole edge is at 7.5. This script rounds the outer plate."""
import math

EDITS = ["Components/SliderBody_OutPlateV2.SLDPRT", "Components/MirrorSliderBody_OutPlateV2.SLDPRT"]
V0, HOLE, R, Q = 7881.621, (-6.0, 6.0), 1.5, 0.3                        # measured 2026-12-28, after LEVER-RING; part mm; part z 0 is the plate's outer face
TAKES = 2 * math.pi * (R + 0.2234 * Q) * Q * Q * (1 - math.pi / 4)     # 0.190, hand calculation


def edit(root):
    d, m = [open_doc(root + "/" + e) for e in EDITS]
    for q in (d, m):
        assert not whats_wrong(q) and abs(mass(q)["volume_mm3"] - V0) < 0.05, (q.GetTitle(), mass(q)["volume_mm3"])
    activate(d)
    r = fillet_named(d, "PivotHole_Mouth", Q, near=[(HOLE[0] + R, HOLE[1], 0)], radius_name="Mouth_R")
    assert not r["errors"], r
    activate(m)
    assert not rebuild(m), whats_wrong(m)
    v = [mass(q)["volume_mm3"] for q in (d, m)]
    assert all(abs(V0 - x - TAKES) < 0.03 for x in v), v
    return {"volume_mm3": v}
