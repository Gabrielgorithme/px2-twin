"""DRYFIRE-GAINS session 2: LimbClamp has two configurations, Default (upper clamps) and Lower (lower clamps). Session 1's clamp edit and
clamp_shift_edit.py set their dimensions in the active configuration only, so the lower clamps kept the old shape. This gives Lower the
same three values: bore 8.0 -> 8.5 deep, Fillet1 R3 -> R8, wall D3@Sketch1 3.0 -> 3.1. Default stays, and stays the active one.
MirrorLimbClamp1 (SDSliderTest, used by MirrorA. Cam as Lower) is derived: open it, rebuild both configurations and save it after."""
EDITS = ["Components/LimbClamp.SLDPRT"]
WANT = {"D1@Cut-Extrude1": (8.0, 8.5), "D1@Fillet1": (3.0, 8.0), "D3@Sketch1": (3.0, 3.1)}
KEEP = {"D2@Sketch1": 5.1, "D7@Sketch1": 2.0, "D6@Sketch1": 1.95, "D2@Sketch2": 0.25, "D1@Sketch2": 6.05, "D1@BlindBoreCornerR0.5": 0.5}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    m = cast(d, "IModelDoc2")
    val = lambda k: cast(m.Parameter(k), "IDimension").SystemValue * 1e3  # noqa: E731

    def show(c):        # ShowConfiguration2 returns False when c is already active: check the name instead
        m.ShowConfiguration2(c)
        assert cast(cast(m.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name == c, c

    v = {"Default": [mass(d)["volume_mm3"]]}
    show("Lower")
    v["Lower"] = [mass(d)["volume_mm3"]]
    for k, (a, b) in WANT.items():
        assert abs(val(k) - a) < 1e-6, k
        cast(m.Parameter(k), "IDimension").SetSystemValue3(b / 1e3, 1, None)
    m.ForceRebuild3(False)
    for c in ("Lower", "Default"):
        show(c)
        m.ForceRebuild3(False)
        assert not whats_wrong(d), (c, whats_wrong(d))
        for k, a in {**KEEP, **{k: b for k, (_, b) in WANT.items()}}.items():
            assert abs(val(k) - a) < 1e-6, (c, k, val(k))
        v[c].append(mass(d)["volume_mm3"])
    return {"volume_mm3": v}
