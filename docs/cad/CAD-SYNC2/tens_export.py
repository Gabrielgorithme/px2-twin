"""Read-only: Gabriel's 11:13 Tensioner feature list and a STEP copy to scratch/. CAD file list checked identical."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import cad_sync_sw as S  # noqa: E402

before = S.cad_file_list()
sw = S.connect()
d = S.open_part(sw, S.PX2_DIR / "Components" / "Tensioner.SLDPRT")
feats = []
try:
    f = d.FirstFeature()
    while f is not None:
        f = S.cast(f, "IFeature")
        feats.append([f.Name, f.GetTypeName2(), bool(f.IsSuppressed2(1, None)[0]) if False else None])
        f = f.GetNextFeature()
    out = Path(__file__).resolve().parents[3] / "scratch" / "Tensioner_2026-12-12_b.step"
    print("export", S.export_step(sw, d, out))
finally:
    S.close_doc(sw, d)
after = S.cad_file_list()
print("cad_identical", before == after)
print(json.dumps([x[:2] for x in feats if x[1] not in ("Comments", "Favorites", "Selection Sets", "SensorFolder",
                  "DocsFolder", "DetailCabinet", "EnvFolder", "InkMarkupFolder", "EqnFolder", "MaterialFolder",
                  "HistoryFolder", "SurfaceBodyFolder", "SolidBodyFolder", "MateReferenceGroupFolder",
                  "AmbientLight", "DirectionLight", "OriginProfileFeature", "RefPlane")]))
