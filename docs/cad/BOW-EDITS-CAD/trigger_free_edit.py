"""TriggerLeft's Sketch1: the new tip's place, radius and height were all given, and the back arc's centre hung on the tip, so none of the three could be
changed (edit_test failed on them). The back arc gets its own place, the tip's height only reads (it follows from the tangency). Nothing moves.
Run on a copy, then on his file, 28 December, after trigger_tip_edit.py."""
EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]


def edit(root):
    import sketch_intent as SI
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    v0 = [mass(d)["volume_mm3"] for d in (left, right)]
    activate(left)

    def places():
        return {s["name"]: [p for k in ("p0", "p1", "pc") if s.get(k) is not None for p in [SI._H()._sk_read(sk())[0][s[k]]]] for s in SI._H()._sk_read(sk())[1]}

    def sk():
        return cast(feature(left, "Sketch1").GetSpecificFeature2(), "ISketch")
    p0 = places()
    arc = next(s for s in SI._H()._sk_read(sk())[1] if s["name"] == "Arc20")
    c = SI._H()._sk_read(sk())[0][arc["pc"]]
    t = cast(cast(sk().ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    back_x = (c["x"] * t[0] + c["y"] * t[3] + t[9]) * 1e3
    assert abs(back_x - 25.3415) < 1e-3, back_x
    cast(left.Parameter("Tip_Y@Sketch1"), "IDimension").DrivenState = 1
    left.ForceRebuild3(False)
    r = sketch_edit(left, "Sketch1", dims={"BackArc_X": ("x", "O", "Arc20.center", back_x)},
                    why={"BackArc_X": "back arc where it was: was held by the tip only"})
    print({k: r[k] for k in ("status", "moved_mm", "relations_not_added")})
    assert not rebuild(left), whats_wrong(left)
    assert sk().GetConstrainedStatus() == 3, sk().GetConstrainedStatus()
    p1 = places()
    far = max(abs(p[k] - q[k]) for n in p0 for p, q in zip(p0[n], p1[n]) for k in ("x", "y")) * 1e3
    print('moved most', far, max(p0, key=lambda n: max(abs(p[k] - q[k]) for p, q in zip(p0[n], p1[n]) for k in ('x', 'y'))))
    assert far < 0.005, far
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    v1 = [mass(d)["volume_mm3"] for d in (left, right)]
    assert max(abs(a - b) for a, b in zip(v0, v1)) < 0.01, (v0, v1)
    activate(left)
    return {"volume_mm3": v1, "moved_most_mm": far}
