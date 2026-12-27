"""LEVER-MAGNET, the two new files: Components/MagnetStrip.SLDPRT (steel, 4.8 x 2.0 x 9.0, long edges broken 0.7) and
Fasteners/Magnet 6x2 N52.SLDPRT (bought, used twice). Makes files, so tools/cad_rehearse.py can't run it: send this file with sw_run_script and add
    result = make(ROOT)          # ROOT: the copies' folder first, then his CAD folder
It refuses to write over a file that exists. NOT RUN YET."""
import math
import os

STRIP, MAGNET = "Components/MagnetStrip.SLDPRT", "Fasteners/Magnet 6x2 N52.SLDPRT"


def fresh():
    swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0)
    return active_doc()


def keep(d, path):
    title = d.GetTitle()
    assert not whats_wrong(d), whats_wrong(d)
    assert d.SaveAs3(path.replace("/", "\\"), 0, 0) == 0 and os.path.isfile(path), path
    print(title, "->", path)
    swApp.CloseDoc(d.GetTitle())


def strip(path):
    """x along the bow, y up, z across; the origin is its middle."""
    d = fresh()
    globals_set(d, {"Strip_Half_L": 4.5})
    s = sketch_from_intent(d, "Sketch_Strip", plane_facing(d, "z"),
                           points={"A": (-1.7, -1, 0), "B": (1.7, -1, 0), "C1": (2.4, -0.3, 0), "D1": (2.4, 0.3, 0), "E": (1.7, 1, 0), "F": (-1.7, 1, 0),
                                   "G": (-2.4, 0.3, 0), "H": (-2.4, -0.3, 0), "AX": (2.4, 0, 0), "AY": (0, 1, 0)},
                           entities={"Bottom": ("line", "A", "B"), "Break1": ("line", "B", "C1"), "Front": ("line", "C1", "D1"), "Break2": ("line", "D1", "E"),
                                     "Top": ("line", "E", "F"), "Break3": ("line", "F", "G"), "Rear": ("line", "G", "H"), "Break4": ("line", "H", "A"),
                                     "Level": ("c-line", "O", "AX"), "Upright": ("c-line", "O", "AY")},
                           relations=[("along_x", "Level"), ("along_y", "Upright"), ("same_x", "AX", "C1"), ("same_y", "AY", "E"),
                                      ("symmetric", "A", "B", "Upright"), ("symmetric", "F", "E", "Upright"), ("symmetric", "H", "C1", "Upright"),
                                      ("symmetric", "G", "D1", "Upright"), ("symmetric", "C1", "D1", "Level"), ("symmetric", "B", "E", "Level")],
                           dims={"Strip_W": ("dist", "Front", "Rear", 4.8), "Strip_T": ("dist", "Bottom", "Top", 2.0), "Break_X": ("x", "B", "C1", 0.7),
                                 "Break_Y": ("y", "B", "C1", 0.7)})
    r = extrude_named(d, s, "Boss_Strip", "=Strip_Half_L", "Half_L", back_mm="=Strip_Half_L", back_name="Half_L_Back")
    v = (4.8 * 2.0 - 4 * 0.7**2 / 2) * 9.0
    assert not r["errors"] and abs(r["volume_mm3"] - v) < 0.01, (r, v)
    cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", "Plain Carbon Steel")
    assert abs(mass(d)["density_kg_m3"] - 7800) < 100, mass(d)
    q = sketch_quality_table(sketch_quality(d))
    keep(d, path)
    return q


def magnet(path):
    """z is its axis, from 0 to 2."""
    d = fresh()
    s = sketch_from_intent(d, "Sketch_Magnet", plane_facing(d, "z"), points={}, entities={"Rim": ("circle", "O", 6)}, dims={"Magnet_D": ("dia", "Rim", 6)})
    r = extrude_named(d, s, "Boss_Magnet", 2.0, "Magnet_T", toward="+z")
    assert not r["errors"] and abs(r["volume_mm3"] - math.pi * 9 * 2) < 0.01, r
    d.SetUserPreferenceDoubleValue(C.swMaterialPropertyDensity, 7500.0)         # sintered neodymium, handbook; his libraries have no such material
    q = sketch_quality_table(sketch_quality(d))
    keep(d, path)
    return q


def make(root):
    for r in (STRIP, MAGNET):
        assert not os.path.exists(root + "/" + r), (r, "exists")
        assert os.path.isdir(os.path.dirname(root + "/" + r)), r
    return {STRIP: strip(root + "/" + STRIP), MAGNET: magnet(root + "/" + MAGNET)}
