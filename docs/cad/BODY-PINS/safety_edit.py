"""BODY-PINS 5 of 5, safety bolt: a screwdriver slot 0.8 wide and 0.8 deep across each outer end (sleeves S0 and S3 of SAFE-SOURCE's stack). One sketch in the plane
through the axis, one cut through all. NOT RUN YET: on a copy first (tools/cad_rehearse.py)."""
import math

EDITS = ["Components/SafetyBolt.SLDPRT"]
LENGTH, WIDE, DEEP = 32.0, 0.8, 0.8


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 310.61) < 0.5, v0
    rod = [i for _, i in find_faces(d, type="cylinder", radius_mm=2.0)]
    ax = max(range(3), key=lambda k: abs(rod[0]["axis"][k]))
    assert all(abs(abs(i["axis"][ax]) - 1) < 1e-6 for i in rod) and all(abs(i["origin"][k]) < 1e-6 for i in rod for k in range(3) if k != ax), "the bolt is not on a part axis"
    caps = sorted(cast(cast(f, "IFace2").GetSurface(), "ISurface").PlaneParams[3 + ax] * 1e3 for f, i in find_faces(d, type="plane") if abs(abs(i["normal"][ax]) - 1) < 1e-6)
    lo, hi = caps[0], caps[-1]
    assert abs(hi - lo - LENGTH) < 1e-3, (lo, hi)
    u, w = [k for k in range(3) if k != ax]                                                  # the slot is WIDE along u and runs through along w
    at = lambda a, b: tuple((a if k == ax else b if k == u else 0.0) for k in range(3))
    X = "xyz"[ax]
    pts, ent, rel, dims = {}, {}, [], {}
    for n, end, inn in (("L", lo, lo + DEEP), ("H", hi, hi - DEEP)):
        over = end + (end - inn)                                                             # the rectangle runs past the end by its own depth
        for k, (a, b) in {"1": (over, -WIDE / 2), "2": (inn, -WIDE / 2), "3": (inn, WIDE / 2), "4": (over, WIDE / 2)}.items():
            pts[n + k] = at(a, b)
        pts[n + "0"] = at(inn, 0)
        for k, (p, q) in {"a": "12", "b": "23", "c": "34", "d": "41"}.items():
            ent[n + k] = ("line", n + p, n + q)
        rel += [("along_" + X, n + "a"), ("along_" + X, n + "c"), ("along_" + "xyz"[u], n + "b"), ("along_" + "xyz"[u], n + "d"),
                ("same_" + "xyz"[u], n + "0", "O"), ("midpoint", n + "0", n + "b")]
        ent[n + "p"] = ("point", n + "0")
        dims["Slot_W_" + n] = ("len", n + "b", WIDE)
        dims["Slot_Bottom_" + n] = (X, "O", n + "0", abs(inn))
        dims["Slot_Over_" + n] = ("len", n + "a", 2 * DEEP)
    s = sketch_from_intent(d, "Sketch_TurnSlots", plane_facing(d, "xyz"[w]), points=pts, entities=ent, relations=rel, dims=dims)
    r = extrude_named(d, s, "TurnSlots", cut=True, through=True)
    assert r["bodies"] == 1 and not r["errors"], r
    v1 = mass(d)["volume_mm3"]
    full = 2 * DEEP * (WIDE * math.sqrt(4 - (WIDE / 2) ** 2) + 8 * math.asin(WIDE / 4))      # both slots without the end chamfers: 2 x 0.8 x the strip of a 4 mm circle
    assert 0.85 * full < v0 - v1 < full, (v0, v1, full)
    assert not whats_wrong(d), whats_wrong(d)
    print(sketch_quality_table(sketch_quality(d, sketches=["Sketch_TurnSlots"])))
    return {"volume_mm3": v1, "removed": v0 - v1}
