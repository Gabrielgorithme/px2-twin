"""LEVER-RING, crank pin: 27 -> 24 long, cut from the same 3 x 40 stock. His trim sketch carries the length. The file keeps its name
(3x27 Dowel): the assembly, the twin and the lists find it by it. Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md): on a copy first."""
import math

EDITS = ["Fasteners/3mm/3x27 Dowel.SLDPRT"]


def ends(d):
    z = [v for e, _ in find_edges(d, kind="circle", radius_mm=1.5) for v in [cast(e.GetCurve(), "ICurve").CircleParams[2] * 1e3]]
    return round(min(z), 4), round(max(z), 4)


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - math.pi * 2.25 * 27) < 0.01 and ends(d) == (-28.0, -1.0), (mass(d), ends(d))
    n = "D5@ISO8734_Trim_Sketch"
    assert abs(dim(d, n)["value_mm"] - 28.0) < 1e-4, dim(d, n)
    # the trim's outline is 5 long, the stock runs past 25 + 5: longer first, or a sliver stays (seen on the copy, 2026-12-28)
    assert abs(dim(d, "D8@ISO8734_Trim_Sketch")["value_mm"] - 5.0) < 1e-4
    set_dim(d, "D8@ISO8734_Trim_Sketch", value_mm=8.0)
    dim_rename(d, "D8@ISO8734_Trim_Sketch", "Trim_L")
    set_dim(d, n, value_mm=25.0)
    dim_rename(d, n, "Pin_End")
    assert not rebuild(d), whats_wrong(d)
    assert len(body_list(d)) == 1, "a piece is left behind the trim"
    assert abs(mass(d)["volume_mm3"] - math.pi * 2.25 * 24) < 0.01 and ends(d) == (-25.0, -1.0), (mass(d), ends(d))
    return {"volume_mm3": mass(d)["volume_mm3"], "ends_z": ends(d)}
