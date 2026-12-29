"""CAD-RESYNC-BOW: WebCorner_R 3.0 -> 2.25 in TriggerLeft's Sketch1 (TriggerRight follows). One size of the original sketch, nothing added.
Why: OTHER-EDGES-CAD's R3.0 brought the trigger's front to 1.81 mm from the mid arm at the rear stop; TRIGGER-TOUCH needs 1.90.
Sent with sw_run_script:  ROOT, SIZES, SAVE, OUT = ...; exec(open(this file).read())      (OUT: folder for the read-only STEPs)"""
EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]
R_CUTTER = 1.1            # his smallest wanted inside corner
assert SIZES.get("WebCorner_R", 3.0) >= R_CUTTER and not docs(), "documents open"
out = {"root": ROOT, "sizes": SIZES}


def seg(d):
    import sketch_intent as SI
    sk = cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch")
    pts, raw = SI._H()._sk_read(sk)
    return {s["name"]: {k: [pts[s[k]]["x"] * 1e3, pts[s[k]]["y"] * 1e3] for k in ("pc", "p0", "p1") if s.get(k) is not None} for s in raw}, sk.GetConstrainedStatus()


try:
    left, right = [open_doc(ROOT + "/" + e) for e in EDITS]
    for d in (left, right):
        d.EditRebuild3()
        assert not whats_wrong(d), whats_wrong(d)
    out["loaded"] = [d.GetPathName() for d in docs()]
    assert all(p.replace("\\", "/").lower().startswith(ROOT.lower() + "/") for p in out["loaded"]), out["loaded"]
    v0, s0 = [mass(d)["volume_mm3"] for d in (left, right)], seg(left)
    inv = [inventory(d) for d in (left, right)]
    activate(left)
    with quiet():
        for c in ("RightBlank", "Default"):                    # the size is held per configuration; the right half is made from RightBlank
            assert left.ShowConfiguration2(c)
            for n, x in SIZES.items():
                out.setdefault("set", {})[c + " " + n] = str(set_dim(left, n + "@Sketch1", value_mm=x))
            left.EditRebuild3()
            assert not whats_wrong(left), (c, whats_wrong(left))
        for c in ("RightBlank", "Default"):
            assert left.ShowConfiguration2(c) and all(abs(dim(left, n + "@Sketch1")["value_mm"] - x) < 1e-6 for n, x in SIZES.items()), c
        activate(right)
        right.EditRebuild3()
        assert not whats_wrong(right), whats_wrong(right)
    s1 = seg(left)
    assert s1[1] == 3, ("Sketch1 not fully defined", s1[1])
    out["sketch_points_moved"] = {n + "." + q: round(math.dist(p, s1[0][n][q]), 4) for n, s in s0[0].items() for q, p in s.items() if math.dist(p, s1[0][n][q]) > 5e-4}
    out["volume_mm3"] = [v0, [mass(d)["volume_mm3"] for d in (left, right)]]
    out["inventory_diff"] = [str(inventory_diff(a, inventory(d)))[:1500] for a, d in zip(inv, (left, right))]
    out["errors"] = [whats_wrong(d) for d in (left, right)]
    dv = [b - a for a, b in zip(*out["volume_mm3"])]
    assert all(-12 < x < -0.5 for x in dv) and abs(dv[0] - dv[1]) < 0.05, dv          # both halves lose the same sliver
    if SAVE:
        out["saved"] = [str(save_verified(d)) for d in (left, right)]
    os.makedirs(OUT, exist_ok=True)
    out["step"] = [str(export_step(d, OUT + "/" + os.path.basename(e).replace(".SLDPRT", ".step"))) for d, e in zip((left, right), EDITS)]
finally:
    close_own(discard=True)
out["still_open"] = [d.GetPathName() for d in docs()]
result = out
