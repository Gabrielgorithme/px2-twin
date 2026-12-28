"""FRONT-SAFE, limb clamp (all 4 with its mirrors): the two tapped holes under the axle cap become M4. D1@Sketch4 and D2@Sketch4 2.5 -> 3.3 (tap drill),
same places, same 4.0 depth (D1@Cut-Extrude3), in both configurations, Default (upper clamps) and Lower (lower clamps).
If LIMBCLAMP-ONE's one-piece clamp is drawn first, this still holds: it changes nothing at the cap; only the volumes below are then others.
MirrorLimbClamp and SDSliderTest/MirrorLimbClamp1 are derived: open them, rebuild both configurations and save them after.

WAITS FOR CAP-SCREWS (Gabriel's answer on the heads standing 4 mm out). On his yes it runs in BOW-EDITS-CAD, together with LIMBCLAMP-ONE's clamp. Not for SMALL-EDITS-CAD.

NOT RUN YET."""

EDITS = ["Components/LimbClamp.SLDPRT"]
VOLUME = (4577.968, 4548.814)            # cap_shape.py, Default


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    m = cast(d, "IModelDoc2")
    out = {}
    for c in ("Lower", "Default"):
        m.ShowConfiguration2(c)
        assert cast(cast(m.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name == c, c
        m.ForceRebuild3(False)
        assert not whats_wrong(d), (c, whats_wrong(d))
        a = mass(d)["volume_mm3"]
        assert c == "Lower" or abs(a - VOLUME[0]) < 0.02, a
        assert abs(dim(d, "D1@Cut-Extrude3")["value_mm"] - 4.0) < 1e-5
        for k in ("D1@Sketch4", "D2@Sketch4"):
            assert abs(dim(d, k)["value_mm"] - 2.5) < 1e-5, (c, k)
            set_dim(d, k, value_mm=3.3)
        assert not whats_wrong(d), (c, whats_wrong(d))
        b = mass(d)["volume_mm3"]
        assert abs((a - b) - (VOLUME[0] - VOLUME[1])) < 0.05, (c, a, b)
        out[c] = [a, b]
    for k in ("D1@Sketch4", "D2@Sketch4"):
        assert abs(dim(d, k)["value_mm"] - 3.3) < 1e-5, k
    return {"volume_mm3": out}
