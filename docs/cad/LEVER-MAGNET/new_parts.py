"""LEVER-MAGNET, the two new files: Components/MagnetStrip.SLDPRT (steel, 4.8 x 2.0 x 9.0, long edges broken 1.2 x 0.8) and
Fasteners/Magnet 6x2 N52.SLDPRT (bought, used twice). Makes files, so tools/cad_rehearse.py can't run it: send this file with sw_run_script and add
    result = make(ROOT)          # ROOT: the copies' folder first, then his CAD folder
It refuses to write over a file that exists. Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md)."""
import math
import os

STRIP, MAGNET = "Components/MagnetStrip.SLDPRT", "Fasteners/Magnet 6x2 N52.SLDPRT"
W, T, L = 4.8, 2.0, 9.0                 # strip: along the bow, up, across
BREAK_X, BREAK_Y = 1.2, 0.8             # its long edges, so that it goes into the pockets' round ends (R1.05): strip_fit.py
_x, _y = W / 2 - BREAK_X, T / 2 - BREAK_Y
OUTLINE = {"A": (-_x, -T / 2, 0), "B": (_x, -T / 2, 0), "C1": (W / 2, -_y, 0), "D1": (W / 2, _y, 0), "E": (_x, T / 2, 0), "F": (-_x, T / 2, 0),
           "G": (-W / 2, _y, 0), "H": (-W / 2, -_y, 0)}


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
    globals_set(d, {"Strip_Half_L": L / 2})
    s = sketch_from_intent(d, "Sketch_Strip", plane_facing(d, "z"),
                           points={**OUTLINE, "AX": (W / 2, 0, 0), "AY": (0, T / 2, 0)},
                           entities={"Bottom": ("line", "A", "B"), "Break1": ("line", "B", "C1"), "Front": ("line", "C1", "D1"), "Break2": ("line", "D1", "E"),
                                     "Top": ("line", "E", "F"), "Break3": ("line", "F", "G"), "Rear": ("line", "G", "H"), "Break4": ("line", "H", "A"),
                                     "Level": ("c-line", "O", "AX"), "Upright": ("c-line", "O", "AY")},
                           relations=[("along_x", "Level"), ("along_y", "Upright"), ("same_x", "AX", "C1"), ("same_y", "AY", "E"),
                                      ("symmetric", "A", "B", "Upright"), ("symmetric", "F", "E", "Upright"), ("symmetric", "H", "C1", "Upright"),
                                      ("symmetric", "G", "D1", "Upright"), ("symmetric", "C1", "D1", "Level"), ("symmetric", "B", "E", "Level")],
                           dims={"Strip_W": ("dist", "Front", "Rear", W), "Strip_T": ("dist", "Bottom", "Top", T), "Break_X": ("x", "B", "C1", BREAK_X),
                                 "Break_Y": ("y", "B", "C1", BREAK_Y)})
    r = extrude_named(d, s, "Boss_Strip", "=Strip_Half_L", "Half_L", back_mm="=Strip_Half_L", back_name="Half_L_Back")
    v = (W * T - 2 * BREAK_X * BREAK_Y) * L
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
