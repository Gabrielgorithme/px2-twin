"""Run 28-29 December, on a copy, then on his files. New file Fasteners/5mm/5x13.5 Dowel.SLDPRT (4 per bow, cut from bought 5 m6 x 36, hardened): axis z, origin in its middle, ends rounded.
Makes a file, so not for run_edit.py: send with sw_run_script and add  result = make(ROOT)  (the copy's folder first)."""
import os
import math

NEW = "Fasteners/5mm/5x13.5 Dowel.SLDPRT"
END_R = 0.4                                                                # middle of 0.3 to 0.5 (POST-ONE-KIND)
NOTE = ("Cut from dowel 5 m6 x 36, hardened: cut off both tapered ends, two pins per piece. Length 13.5 (+0.1 / 0). Both ends rounded R0.3 to R0.5, "
        "straight side left 12.6 to 12.9. Pushed in so that 4.2 to 4.3 stands out on each side of the riser.")


def make(root):
    path = root + "/" + NEW
    os.makedirs(os.path.dirname(path), exist_ok=True)
    assert not os.path.exists(path), path
    swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0)
    d = active_doc()
    globals_set(d, {"Half_L": 6.75})
    s = sketch_from_intent(d, "Sketch_Pin", plane_facing(d, "z"), {}, {"Pin": ("circle", "O", 5)}, [], {"Pin_D": ("dia", "Pin", 5.0)})
    r = extrude_named(d, s, "Boss-Pin", "=Half_L", "Half_L_Up", back_mm="=Half_L", back_name="Half_L_Down")
    assert not r["errors"], r
    r = fillet_named(d, "EndRound", END_R, near=[(2.5, 0, 6.75), (2.5, 0, -6.75)], radius_name="End_R")
    assert not r["errors"] and abs(r["volume_mm3"] - 264.03) < 0.1, r       # computed on the solid
    cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", "Alloy Steel")
    pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
    pm.Add3("Description", 30, "Dowel 5 m6 x 13.5, hardened, limb post", 2)
    pm.Add3("AssemblyNote", 30, NOTE, 2)
    q = sketch_quality_table(sketch_quality(d))
    assert not whats_wrong(d) and d.SaveAs3(path.replace("/", "\\"), 0, 0) == 0 and os.path.isfile(path), path
    swApp.CloseDoc(d.GetTitle())
    return q
