"""CAD-RESYNC-1220 (copy of CAD-RESYNC-1219 sw_export.py, MidPlateV2 pair added): read-only STEP copies of single parts from Gabriel's CAD, with each part's volume.

Each part is opened read-only (OpenDoc6 silent + read-only), the selection is cleared first (a live selection exports
only the selected body), a STEP AP214 copy is written OUTSIDE the CAD folder (scratch/), the part's mass properties
and bodies are read, and the document is closed without saving. Nothing in the CAD folder is written.

    python docs/cad/CAD-RESYNC-1219/sw_export.py <out_dir> <out.json> Part1 Part2 ...
Labels: measured (CAD read-back).
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from tools import cad_sync_sw as S  # noqa: E402

FILES = {"SliderBody_MidPlate2": "Components/SliderBody_MidPlate2.SLDPRT",
         "SliderBody_OutPlateV2": "Components/SliderBody_OutPlateV2.SLDPRT",
         "Tensioner": "Components/Tensioner.SLDPRT", "TriggerLeft": "Components/TriggerLeft.SLDPRT",
         "TriggerRight": "Components/TriggerRight.SLDPRT", "Sear": "Components/Sear.SLDPRT",
         "SliderBody_MidPlateV2": "Components/SliderBody_MidPlateV2.SLDPRT",
         "MirrorSliderBody_MidPlateV2": "Components/MirrorSliderBody_MidPlateV2.SLDPRT"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(out_dir, out_json, *parts):
    out_dir = Path(out_dir).resolve()
    before = S.cad_file_list()
    sw = S.connect()
    if [d for d in S.open_documents(sw) if d["dirty"]]:
        raise SystemExit("STOP: unsaved documents open in SolidWorks; not touching them")
    res = {}
    for name in parts:
        path = S.PX2_DIR / FILES[name]
        h0 = sha(path)
        doc = S.open_part(sw, path)
        try:
            doc.ClearSelection2(True)
            mp = S._mass_props(doc)
            bodies = []
            for b in S._bodies(doc):
                try:
                    v = list(b.GetMassProperties(1000.0))
                    bodies.append({"name": b.Name, "volume_mm3": round(v[3] * 1e9, 4)})
                except Exception as exc:  # noqa: BLE001
                    bodies.append({"name": getattr(b, "Name", "?"), "err": str(exc)[:80]})
            doc.ClearSelection2(True)
            step = out_dir / f"{name}.step"
            ok = S.export_step(sw, doc, step)
            res[name] = {"cad": FILES[name], "sha256": h0, "mass_props": mp, "bodies": bodies,
                         "step": str(step), "step_ok": ok, "step_sha256": sha(step) if ok else None}
            print(name, "ok" if ok else "EXPORT FAILED", mp.get("volume_mm3"), [b.get("volume_mm3") for b in bodies],
                  flush=True)
        finally:
            S.close_doc(sw, doc)
    after = S.cad_file_list()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    res["_cad_identical_after"] = not changed
    res["_changed"] = changed
    Path(out_json).write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print("CAD identical after:", not changed, changed[:5])


if __name__ == "__main__":
    main(*sys.argv[1:])
