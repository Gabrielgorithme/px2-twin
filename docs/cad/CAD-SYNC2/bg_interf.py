"""Read-only: interference of BoltGuide-1 with the rest of PX2 in Load and Preload, plus minimum distances to the
parts around its front end. PX2 closed without saving, CAD file list checked identical."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import cad_sync_sw as S  # noqa: E402

NEAR = ("FrontLock", "FrontSpacer", "SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2", "NutV2", "OutPlateV2",
        "BoltHoldArm", "BoltHoldBracket", "SafetyBar", "Safety")
before = S.cad_file_list()
sw = S.connect()
asm, err, warn, ok = S.open_px2(sw, "Load")
out = {}
try:
    for cfg in ("Load", "Preload"):
        if cfg != "Load":
            asm.ShowConfiguration2(cfg)
            asm.EditRebuild3()
        ad = S.cast(asm, "IAssemblyDoc")
        comps = [S.cast(c, "IComponent2") for c in (ad.GetComponents(False) or ())]
        comps = [c for c in comps if not c.IsSuppressed()]
        g = [c for c in comps if c.Name2.endswith("/BoltGuide-1")][0]
        idm = S.cast(ad.InterferenceDetectionManager, "IInterferenceDetectionMgr")
        idm.TreatCoincidenceAsInterference = False
        idm.TreatSubAssembliesAsComponents = False
        idm.IncludeMultibodyPartInterferences = False
        idm.MakeInterferingPartsTransparent = False
        idm.CreateFastenersFolder = False
        idm.IgnoreHiddenBodies = True
        idm.ShowIgnoredInterferences = False
        idm.UseTransform = True
        ints = idm.GetInterferences() or ()
        hits = []
        for it in ints:
            it = S.cast(it, "IInterference")
            names = [S.cast(c, "IComponent2").Name2 for c in (it.Components or ())]
            if any(n.endswith("/BoltGuide-1") for n in names):
                hits.append([names, round(it.Volume * 1e9, 4)])
        idm.Done()
        out[f"{cfg} interference with BoltGuide-1 (mm3)"] = hits
        print(cfg, "interference count", len(ints), "with guide:", hits)
        ext = S.cast(asm.Extension, "IModelDocExtension")
        dist = {}
        for c in comps:
            leaf = c.Name2.split("/")[-1].rsplit("-", 1)[0]
            if leaf not in NEAR:
                continue
            asm.ClearSelection2(True)
            g.Select4(False, None, False)
            c.Select4(True, None, False)
            m = S.cast(ext.CreateMeasure(), "IMeasure")
            m.ArcOption = 0
            if m.Calculate(None):
                dist[c.Name2] = round(m.Distance * 1e3, 4)
        asm.ClearSelection2(True)
        out[f"{cfg} min distance BoltGuide-1 to (mm, -1000 = touching)"] = dist
        print(cfg, dist)
finally:
    S.close_doc(sw, asm)
out["cad_identical"] = S.cad_file_list() == before
print("cad_identical", out["cad_identical"])
Path(__file__).with_suffix(".out.json").write_text(json.dumps(out, indent=1), newline="\n")
