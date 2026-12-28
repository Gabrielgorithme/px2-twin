"""Run on a copy, then on his files, 28 December. New file Fasteners/Magnet 10x3x2 N52.SLDPRT (bought block, 1 per bow): x across the bow 10, y along it 3, z up 2, origin in its middle.
Makes a file, so not for run_edit.py: send with sw_run_script and add  result = make(ROOT)  (the copy's folder first). Method of docs/cad/LEVER-MAGNET/new_parts.py, which ran."""
import os

NEW = "Fasteners/Magnet 10x3x2 N52.SLDPRT"


def make(root):
    path = root + "/" + NEW
    assert not os.path.exists(path) and os.path.isdir(os.path.dirname(path)), path
    swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0)
    d = active_doc()
    globals_set(d, {"Half_T": 1.0})
    s = sketch_from_intent(d, "Sketch_Magnet", plane_facing(d, "z"),
                           {"a": (-5, -1.5, 0), "b": (5, -1.5, 0), "c": (5, 1.5, 0), "e": (-5, 1.5, 0)},
                           {"Rear": ("line", "a", "b"), "Right": ("line", "b", "c"), "Front": ("line", "c", "e"), "Left": ("line", "e", "a"), "Diag": ("c-line", "a", "c")},
                           [("along_x", "Rear"), ("along_y", "Right"), ("along_x", "Front"), ("along_y", "Left"), ("midpoint", "O", "Diag")],
                           {"Magnet_L": ("len", "Rear", 10), "Magnet_W": ("len", "Right", 3)})
    r = extrude_named(d, s, "Boss_Magnet", "=Half_T", "Half_T_Up", back_mm="=Half_T", back_name="Half_T_Down")
    assert not r["errors"] and abs(r["volume_mm3"] - 60.0) < 0.01, r
    d.SetUserPreferenceDoubleValue(C.swMaterialPropertyDensity, 7500.0)       # sintered neodymium, handbook
    q = sketch_quality_table(sketch_quality(d))
    assert not whats_wrong(d) and d.SaveAs3(path.replace("/", "\\"), 0, 0) == 0 and os.path.isfile(path), path
    swApp.CloseDoc(d.GetTitle())
    return q
