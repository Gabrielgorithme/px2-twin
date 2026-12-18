import sys, json
sys.path.insert(0, ".")
from tools import cad_sync_sw as S
sw = S.connect()
path = str(S.PX2_ASM)
doc = sw.GetOpenDocumentByName(path)
opened = doc is None
if opened:
    doc, err, warn = sw.OpenDoc6(path, S.SW_DOC_ASM, S.OPEN_SILENT | S.OPEN_READONLY, "Load", 0, 0)
doc = S.cast(doc, "IModelDoc2")
sw.CommandInProgress = True
out = {}
try:
    asm = S.cast(doc, "IAssemblyDoc")
    for c in asm.GetComponents(False) or ():
        c = S.cast(c, "IComponent2")
        nm = c.Name2.split("/")[-1]
        if nm.startswith(("SearRoller", "SearNeedle", "Sear-", "TriggerLeft", "SearStopSleeve", "EccentricBush", "TriggerPivotPin")):
            md = S.cast(c.GetModelDoc2(), "IModelDoc2")
            rec = {"instance": c.Name2, "transform": S._transform(c), "cyl": S._cylinders(md, r_min_mm=0.5), "box": S._box(md)}
            out[nm] = rec
            print(nm, rec["transform"][9:], rec["cyl"][:6])
finally:
    sw.CommandInProgress = False
    if opened:
        S.close_doc(sw, doc)
json.dump(out, open("scratch/s9/roller.json", "w", encoding="utf-8", newline="\n"))
