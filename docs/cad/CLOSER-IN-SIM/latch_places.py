"""CLOSER-IN-SIM: are the latch parts where the export latch_2026-12-25 has them, after PX2.SLDASM was saved again?

DRYFIRE-PARTS-CAD saved PX2 on 12-25 15:36 (new cable mount, lower right limb clamp). This opens the saved PX2 in Load by the
same calls as the read the export was cut from (2026-12-25_resynclast), never saves, and compares every instance of every part
file the export's row names: file hash, configuration, volume, and how far the corners of the part's box move.

    python docs/cad/CLOSER-IN-SIM/latch_places.py            # read SolidWorks, compare, write latch_places.json
    python docs/cad/CLOSER-IN-SIM/latch_places.py --stamp    # then PX2's new hash into the row, only if the check passed
"""
import datetime as dt
import itertools
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin import cad_stale as CS  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

OUT = Path(__file__).with_name("latch_places.json")
ROW, ASM, LIMIT = "data/latch_export/latch_2026-12-25", "Assemblies/PX2.SLDASM", 0.001
REC = "data/cad_sync/pending/2026-12-25_resynclast.json"


def places(T, box):
    """The box's 8 corners in PX2. T: SolidWorks' order, rotation then origin in mm (row vectors: p R + t)."""
    p = np.array(list(itertools.product(*zip(*box))))
    return p @ np.array(T[:9]).reshape(3, 3) + np.array(T[9:12])


def read() -> tuple[dict, dict]:
    before = S.cad_file_list()
    sw = S.connect()
    if S.open_documents(sw):
        raise SystemExit(f"STOP: documents are open in SolidWorks, not mine to close: {S.open_documents(sw)}")
    with S.no_redraw(sw):
        asm = None
        try:
            asm, err, warn, ok = S.open_px2(sw, "Load")
            info = dict(errors=err, warnings=warn, rebuild_ok=ok, whats_wrong=S.whats_wrong(asm))
            parts = S.read_parts(asm)
        finally:
            if asm is not None:
                S.close_doc(sw, asm)
    if S.cad_file_list() != before:
        raise SystemExit("STOP: CAD files changed during the read")
    return info, parts


def main() -> int:
    der = CS.load_manifest()
    row = next(r for r in der["rows"] if r["derived"] == ROW)
    cad = CS.cad_dir()
    if "--stamp" in sys.argv:
        d = json.loads(OUT.read_text(encoding="utf-8"))
        src = next(s for s in row["sources"] if s["cad"] == ASM)
        if not d["same"] or CS.sha256(cad / ASM) != d["px2_sha256"] or src["sha256"] != d["px2_sha256_at_export"]:
            raise SystemExit("REFUSED: check not passed, PX2 saved again since the read, or already stamped")
        src.update(sha256=d["px2_sha256"], mtime=d["px2_mtime"], basis=(
            f"re-stamped by CLOSER-IN-SIM after DRYFIRE-PARTS-CAD's save: the {d['n_files']} part files are byte-identical and their "
            f"{d['n_instances']} places in Load moved at most {d['max_shift_mm']} mm (docs/cad/CLOSER-IN-SIM/latch_places.json)"))
        CS.MANIFEST.write_text(json.dumps(der, indent=1) + "\n", encoding="utf-8", newline="\n")
        return 0
    ref = json.loads((REPO / REC).read_text(encoding="utf-8"))
    h0 = CS.sha256(cad / ASM)
    files = {s["cad"]: CS.sha256(cad / s["cad"]) == s["sha256"] for s in row["sources"] if s["cad"] != ASM}
    info, now = read()
    if CS.sha256(cad / ASM) != h0:
        raise SystemExit("STOP: PX2 changed during the read")
    old = {k: v for k, v in ref["parts"].items() if v["file"] in files}
    new = {k: v for k, v in now.items() if v["file"] in files}
    rows, bad = [], []
    if set(old) != set(new):
        bad.append(f"parts differ: {sorted(set(old) ^ set(new))}")
    for k in sorted(set(old) & set(new)):
        a, b = old[k], new[k]
        if abs(a["volume_mm3"] - b["volume_mm3"]) > 0.001:
            bad.append(f"{k}: volume {a['volume_mm3']} -> {b['volume_mm3']}")
        ia, ib = ({i["name"]: i["transform"] for i in x["instances"]} for x in (a, b))
        if set(ia) != set(ib):
            bad.append(f"{k}: instances differ: {sorted(set(ia) ^ set(ib))}")
        for n in sorted(set(ia) & set(ib)):
            s = float(np.linalg.norm(places(ia[n], a["box_mm"]) - places(ib[n], a["box_mm"]), axis=1).max())
            rows.append(dict(part=k, instance=n, shift_mm=round(s, 6)))
    bad += [f"{f}: file changed" for f, same in files.items() if not same]
    top = max(r["shift_mm"] for r in rows)
    same = not bad and top <= LIMIT
    OUT.write_text(json.dumps({
        "label": "measured in CAD (SolidWorks, read-only, Load, rebuilt in memory)", "read": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "before": REC, "after": "PX2.SLDASM on disk", "px2_sha256_at_export": ref["cad_files"]["files"][ASM]["sha256"], "px2_sha256": h0,
        "px2_mtime": dt.datetime.fromtimestamp((cad / ASM).stat().st_mtime).strftime("%Y-%m-%d %H:%M"), "open": info, "limit_mm": LIMIT,
        "n_files": len(files), "n_instances": len(rows), "max_shift_mm": top, "same": same, "differences": bad, "rows": rows},
        indent=1) + "\n", encoding="utf-8", newline="\n")
    print("same" if same else "DIFFERENT", top, bad, [r for r in rows if r["shift_mm"] > LIMIT], info)
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
