"""Read-only: BoltGuide-1 minimum distance to the primary strings in Load and Preload (IMeasure), PX2 closed
without saving, CAD file list checked identical."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import cad_sync_sw as S  # noqa: E402

PAIRS = {"Load": ["LoadPrimaryString_ext", "LoadCableP_ext", "LoadCableM_ext", "BoltFletch", "Bolt_B250"],
         "Preload": ["PreloadPrimaryString_ext"]}

before = S.cad_file_list()
sw = S.connect()
print("open docs:", len(S.open_documents(sw)))
asm, err, warn, ok = S.open_px2(sw, "Load")
out = {}
try:
    for cfg, others in PAIRS.items():
        if cfg != "Load":
            asm.ShowConfiguration2(cfg)
            asm.EditRebuild3()
        comps = [S.cast(c, "IComponent2") for c in (S.cast(asm, "IAssemblyDoc").GetComponents(False) or ())]
        byname = {}
        for c in comps:
            if c.IsSuppressed():
                continue
            byname.setdefault(c.Name2.split("/")[-1].rsplit("-", 1)[0], []).append(c)
        print(cfg, "BoltGuide:", [c.Name2 for c in byname.get("BoltGuide", [])])
        g = byname["BoltGuide"][0]
        ext = S.cast(asm.Extension, "IModelDocExtension")
        for o in others:
            for c in byname.get(o, []):
                asm.ClearSelection2(True)
                g.Select4(False, None, False)
                c.Select4(True, None, False)
                m = S.cast(ext.CreateMeasure(), "IMeasure")
                m.ArcOption = 0
                okc = m.Calculate(None)
                d = m.Distance * 1e3 if okc else None
                out[f"{cfg}: BoltGuide-1 vs {c.Name2}"] = None if d is None else round(d, 4)
                print(cfg, c.Name2, okc, d)
        asm.ClearSelection2(True)
finally:
    S.close_doc(sw, asm)
after = S.cad_file_list()
out["cad_identical"] = before == after
print(json.dumps(out, indent=1))
Path(__file__).with_suffix(".out.json").write_text(json.dumps(out, indent=1), newline="\n")
