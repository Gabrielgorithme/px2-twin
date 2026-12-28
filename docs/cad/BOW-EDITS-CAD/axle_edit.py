"""Run on a copy, then on his files, 28 December. Cam axles 26.1 -> 26.2 long, drawn so that the ends just touch the bores' floors (AXLE-PLAY). The real ones are cut to 26.3 to 26.4 on the measured clamps:
the note goes on the dimension. Mirror6X25 is derived. Same method as docs/cad/AXLE-LENGTH-CAD/edit.py, which ran. Mid-plane extrusion: stays centred on the cam."""
import math

EDITS = ["Bearings/6X25.SLDPRT", "Bearings/Mirror6X25.SLDPRT"]
V = (730.472, 730.472 + math.pi * 9 * 0.1)                              # measured in SolidWorks; hand calculation


def edit(root):
    d, m = [open_doc(root + "/" + e) for e in EDITS]
    for q in (d, m):
        assert not whats_wrong(q) and abs(mass(q)["volume_mm3"] - V[0]) < 0.01, (q.GetTitle(), mass(q)["volume_mm3"])
    assert abs(dim(d, "D1@Boss-Extrude1")["value_mm"] - 26.1) < 1e-6 and abs(dim(d, "D1@Fillet1")["value_mm"] - 1.0) < 1e-6 and abs(dim(d, "D1@Sketch1")["value_mm"] - 6.0) < 1e-6
    set_dim(d, "D1@Boss-Extrude1", value_mm=26.2, all_configs=True)
    dim_rename(d, "D1@Boss-Extrude1", "Axle_L", why="drawn 26.2 = both bores' floors just touched; cut 26.3 to 26.4 to the measured clamps, never under 26.2, 0.025 loose in the bore all round (AXLE-PLAY)")
    activate(m)
    out = {}
    for q in (d, m):
        assert not rebuild(q), whats_wrong(q)
        out[q.GetTitle()] = mass(q)["volume_mm3"]
        assert abs(out[q.GetTitle()] - V[1]) < 0.01, out
    return out
