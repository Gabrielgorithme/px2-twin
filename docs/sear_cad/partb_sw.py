"""SEAR-CAD Part B: SolidWorks edit scripts for the WORKING COPIES (scratch/s5/wc), sent through the MCP's
sw_run_script as text: `python docs/sear_cad/partb_sw.py trigger|sear` prints the script to paste/send.
Never points at Gabriel's files: the paths below are the working copies; Gabriel's own parts get only the edits he
approves, after the unblock, with the same script and his path.

Read-back facts used (session 6, working copies opened read-only and closed unsaved):
- TriggerLeft: split face part z -5.25, outer face z 0 (box z -5.25..0.822), volume 3399.314 mm3, Sketch1
  ModelToSketch = rows [0,-1,0],[1,0,0],[0,0,1] (sketch (sx, sy) = (y_m, -x_m), a proper rotation: arcs keep their
  sense). partb_geom.json is in model (x_m, y_m), as trigger_d3_entities.json.
- Sear: three bodies (centre plate z 1.75..8.75 485.650 mm3, cheek +Y z 0..1.75 204.850, cheek -Y z 8.75..10.5
  198.275), pivot bore r 1.5 at the part origin, lock pin hole r 0.75 at (4.041, -1.471) through all three (B(-199.474,
  11.061), pivot3d's LOCK), material 1.7225 (42CrMo4) -> 7075-T6 (SN). Ref plane "Sear mid plane" z 5.25.
Session 8: the TRIGGER part of this script is superseded (patch bands rejected by Gabriel; redraw in place, handoff Next
steps 1); the sear steps were done by hand calls (Combine at mark 2, Split with plane mark 1 / body mark 2). Paths below point
at worktree w1: change WC before use.
Status (session 6): drafted while Gate A's latch draws ran; not yet run (no CAD before Gate A). Each step checks its result
(volume, box, rebuild errors) and stops on a surprise; nothing is saved by these scripts.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WC = r"C:\PX2work\wt2\w1\scratch\s5\wc"

COMMON = r'''
import math
def errs(doc):
    out = []
    f = doc.FirstFeature()
    while f is not None:
        f = cast(f, "IFeature")
        e = f.GetErrorCode2()
        e = e[0] if isinstance(e, tuple) else e
        if e:
            out.append((f.Name, e))
        f = f.GetNextFeature()
    return out
def vol_box(pd):
    bs = pd.GetBodies2(0, True)
    return [(b.Name, round(b.GetMassProperties(1.0)[3] * 1e9, 3), [round(v * 1e3, 3) for v in b.GetBodyBox()]) for b in bs]
'''

TRIGGER = COMMON + r'''
G = json.loads(open(r"C:\PX2work\wt2\w1\docs\sear_cad\partb_geom.json", encoding="utf-8").read())
PATH = r"%s\TriggerLeft.SLDPRT"
doc, e, w = swApp.OpenDoc6(PATH, 1, 1, "", 0, 0)
pd = as_specific(doc)
sm = doc.SketchManager
fm = doc.FeatureManager
ext = cast(doc.Extension, "IModelDocExtension")
before = vol_box(pd)
def sk(p):          # model mm -> sketch m (Sketch1's frame on the same plane)
    return (p[1] * 1e-3, -p[0] * 1e-3)
def draw(ents):
    sm.AddToDB = True
    for en in ents:
        if en["t"] == "line":
            a, b = sk(en["p0"]), sk(en["p1"])
            sm.CreateLine(a[0], a[1], 0, b[0], b[1], 0)
        else:
            c, a, b = sk(en["c"]), sk(en["p0"]), sk(en["p1"])
            sm.CreateArc(c[0], c[1], 0, a[0], a[1], 0, b[0], b[1], 0, 1 if en["ccw"] else -1)
    sm.AddToDB = False
def band_feature(name, ents, z0, depth, cut):
    ext.SelectByID2("Sketch1", "SKETCH", 0, 0, 0, False, 0, None, 0)
    plane = cast(cast(pd.FeatureByName("Sketch1"), "IFeature").GetSpecificFeature2(), "ISketch")
    # sketch on the same plane as Sketch1 (its reference plane)
    ext.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, None, 0)
    sm.InsertSketch(True)
    draw(ents)
    sm.InsertSketch(True)
    skf = cast(doc.SelectionManager.GetSelectedObject6(1, -1), "IFeature") if doc.SelectionManager.GetSelectedObjectCount2(-1) else None
    # T0 = 1 (start offset), start offset |z0|, then blind depth; direction checked on the box afterwards
    if cut:
        f = fm.FeatureCut4(True, False, False, 0, 0, depth * 1e-3, 0, False, False, False, False, 0, 0, False, False,
                           False, False, False, True, True, True, True, False, 1, abs(z0) * 1e-3, False, False)
    else:
        f = fm.FeatureExtrusion3(True, False, False, 0, 0, depth * 1e-3, 0, False, False, False, False, 0, 0, False,
                                 False, False, False, True, True, True, 1, abs(z0) * 1e-3, False)
    if f is not None:
        cast(f, "IFeature").Name = name
    return f is not None
ok = {}
ok["hook_centre"] = band_feature("Hook_centre", G["centre"], -1.75, 3.5, False)
ok["hook_cheek"] = band_feature("Hook_cheek", G["cheek"], 0.0, 1.75, False)
ok["liner_pocket"] = band_feature("Liner_pocket", G["pocket"], -1.75, 3.5, True)
doc.EditRebuild3()
print(json.dumps({"ok": ok, "before": before, "after": vol_box(pd), "errors": errs(doc)}))
# NOT saved. Next: check box z stays -5.25..0.822 (flip the start offset / direction if a band went to +z), the
# R1.5 fillets on the vertical edges at G["fillet_points"], the close-stop pad (Pad_074: the trigger edge grown 0.74
# within 1.5 mm of G["pad"]["contact_model"], full thickness), then the same on TriggerRight (mirror: y_m -> check
# its own Sketch transform first).
''' % WC

SEAR = COMMON + r'''
PATH = r"%s\Sear.SLDPRT"
doc, e, w = swApp.OpenDoc6(PATH, 1, 1, "", 0, 0)
pd = as_specific(doc)
fm = doc.FeatureManager
ext = cast(doc.Extension, "IModelDocExtension")
before = vol_box(pd)
res = {}
# 1. split the centre plate at the Sear mid plane
ext.SelectByID2("Sear mid plane", "PLANE", 0, 0, 0, False, 0, None, 0)
bodies = fm.PreSplitBody2()
res["split_pieces"] = len(bodies) if bodies else 0
if bodies:
    fm.PostSplitBody2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, list(bodies)), False,
                      VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_VARIANT, [None] * len(bodies)),
                      VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, [""] * len(bodies)), "")
doc.EditRebuild3()
# 2. combine each centre half with the cheek on its side (z < 5.25 with cheek +Y, z > 5.25 with cheek -Y)
bs = list(pd.GetBodies2(0, True))
def zc(b):
    bx = b.GetBodyBox(); return 0.5 * (bx[2] + bx[5]) * 1e3
cheeks = {b.Name: b for b in bs if "cheek" in b.Name}
halves = [b for b in bs if "cheek" not in b.Name]
for h in halves:
    ck = cheeks["Sear cheek +Y"] if zc(h) < 5.25 else cheeks["Sear cheek -Y"]
    fm.InsertCombineFeature(15903, h, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [ck]))  # swBodyOperationType_e ADD
doc.EditRebuild3()
# 3. bosses Ø6 x 0.18 round the pivot bore on both outer faces (z 0 and z 10.5), bore Ø3 kept: sketched next session
#    on the outer faces (select by point (0, 2.5, z)), circle r 3.0 + r 1.5, extrude 0.18 outward, merge with its half.
# 4. material 7075-T6 (SN)
pd.SetMaterialPropertyName2("", "SOLIDWORKS Materials", "7075-T6 (SN)")
res["material"] = list(pd.GetMaterialPropertyName2("", ""))
res.update({"before": before, "after": vol_box(pd), "errors": errs(doc)})
print(json.dumps(res))
# NOT saved. Expected: two bodies, 5.25 thick each, volumes centre/2 + cheek (242.825 + 204.850 = 447.675 and
# 242.825 + 198.275 = 441.100 mm3 before the bosses); zero rebuild errors.
''' % WC

if __name__ == "__main__":
    print({"trigger": TRIGGER, "sear": SEAR}[sys.argv[1]])
