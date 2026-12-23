"""AXLE-LENGTH-CAD: cam axle 25 -> 26.1 long (mid-plane extrusion, so it stays centred on the cam), end rounds R0.5 -> R1.
Mirror6X25 is derived from 6X25: rebuilt and saved after it. NOT APPLIED: see docs/handoffs/AXLE-LENGTH-CAD.md."""
EDITS = ["Bearings/6X25.SLDPRT", "Bearings/Mirror6X25.SLDPRT"]
WANT = {"D1@Boss-Extrude1": (25.0, 26.1), "D1@Fillet1": (0.5, 1.0)}
V_OLD = 704.911
V_NEW = 730.472


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    assert abs(mass(d)["volume_mm3"] - V_OLD) < 0.01
    for k, (a, b) in WANT.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
        set_dim(d, k, value_mm=b)
    assert abs(dim(d, "D1@Sketch1")["value_mm"] - 6.0) < 1e-6
    m = open_doc(root + "/" + EDITS[1])
    cast(m, "IModelDoc2").ForceRebuild3(False)
    out = {}
    for x, n in ((d, "6X25"), (m, "Mirror6X25")):
        assert not whats_wrong(x), whats_wrong(x)
        out[n] = mass(x)["volume_mm3"]
        assert abs(out[n] - V_NEW) < 0.01, (n, out[n])
    return out
