"""BODY-PINS 1 of 5, new part: the lever pivot as a plain pin 3 x 31.4, copied from his 3x27 Dowel (whose trim sketch already cuts a dowel to length).
It gets a file of its own because the drawn pivot shares its file with the front carriage pin. NOT RUN YET. Run on a copy of the CAD folder first (sw_run_script)."""
import math, os, shutil

SRC, NEW = "Fasteners/3mm/3x27 Dowel.SLDPRT", "Fasteners/3mm/3x31.4 Dowel.SLDPRT"
EDITS, NEEDS = [NEW], [SRC]
LENGTH = 31.4


def ends(d):
    z = [cast(e.GetCurve(), "ICurve").CircleParams[2] * 1e3 for e, _ in find_edges(d, kind="circle", radius_mm=1.5)]
    return round(min(z), 4), round(max(z), 4)


def edit(root):
    assert not os.path.exists(root + "/" + NEW), "the new pin is already there"
    shutil.copyfile(root + "/" + SRC, root + "/" + NEW)
    d = open_doc(root + "/" + NEW)
    activate(d)
    assert not whats_wrong(d) and ends(d) in ((-28.0, -1.0), (-25.0, -1.0)), ends(d)          # 27 as drawn, 24 after LEVER-RING
    trim = "Pin_End@ISO8734_Trim_Sketch" if ends(d)[0] == -25.0 else "D5@ISO8734_Trim_Sketch"
    set_dim(d, "D7@Sketch1", value_mm=33.0)                 # the shank under the trim, as in his 3x33 Dowel
    set_dim(d, trim, value_mm=1.0 + LENGTH)
    if trim.startswith("D5"):
        dim_rename(d, trim, "Pin_End")
    assert not rebuild(d), whats_wrong(d)
    assert len(body_list(d)) == 1, "a piece is left behind the trim: its rectangle is shorter than 4.6"
    assert ends(d) == (-1.0 - LENGTH, -1.0) and abs(mass(d)["volume_mm3"] - math.pi * 2.25 * LENGTH) < 0.01, (ends(d), mass(d))
    return {"ends_z": ends(d), "volume_mm3": mass(d)["volume_mm3"]}
