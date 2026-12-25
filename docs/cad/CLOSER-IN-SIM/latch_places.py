"""CLOSER-IN-SIM: are the latch parts where the export latch_2026-12-25 has them, after PX2.SLDASM was saved again?

DRYFIRE-PARTS-CAD saved PX2 on 12-25 15:36 (new cable mount, lower right limb clamp). This opens the saved PX2 in Load by the
same calls as the read the export was cut from (2026-12-25_resynclast), never saves, and compares every instance of every part
file the export's row names: file hash, volume, and how far the corners of the part's box move. A file such as the 3x10 dowel is
also used outside the latch, so each node of the export is tied to its own instance (centre of mass); the limit is on those.

    python docs/cad/CLOSER-IN-SIM/latch_places.py            # read SolidWorks, compare, write latch_places.json
    python docs/cad/CLOSER-IN-SIM/latch_places.py --judge    # no SolidWorks: tie the nodes and judge the stored read again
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
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402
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
    opened = S.open_documents(sw)       # left as found; PX2 or unsaved work in memory would not be the file on disk
    if any(d["dirty"] or d["path"].lower().endswith("px2.sldasm") for d in opened):
        raise SystemExit(f"STOP: open in SolidWorks, not mine to close: {opened}")
    with S.no_redraw(sw):
        asm = None
        try:
            asm, err, warn, ok = S.open_px2(sw, "Load")
            info = dict(errors=err, warnings=warn, rebuild_ok=ok, whats_wrong=S.whats_wrong(asm))
            parts = S.read_parts(asm)
        finally:
            if asm is not None:
                S.close_doc(sw, asm)
    if (left := S.open_documents(sw)) != opened:
        print(f"open documents before {opened}, after {left}")
    if S.cad_file_list() != before:
        raise SystemExit("STOP: CAD files changed during the read")
    return info, parts


def node_instances(ref: dict) -> dict:
    """{export node: (instance name, distance between the two centres of mass in mm)}, places as the export's read has them."""
    sc, out = CC._scene(ROW.rsplit("/", 1)[1]), {}
    for node in CC.LATCH_NODES:
        c, p = CC._mesh(sc, node).center_mass, ref["parts"][node.split("#")[0]]
        d = {i["name"]: float(np.linalg.norm(places(i["transform"], [p["com_mm"]] * 2)[0] - c)) for i in p["instances"]}
        name = min(d, key=d.get)
        out[node] = (name, round(d[name], 4))
    return out


def judge(d: dict, ref: dict) -> int:
    nodes = node_instances(ref)
    shift = {r["instance"]: r["shift_mm"] for r in d["rows"]}
    d["nodes"] = {n: dict(instance=i, centre_apart_mm=a, shift_mm=shift.get(i)) for n, (i, a) in nodes.items()}
    bad = list(d["differences"])
    bad += [f"{n}: no instance at its place" for n, v in d["nodes"].items() if v["centre_apart_mm"] > 0.05 or v["shift_mm"] is None]
    if len({v["instance"] for v in d["nodes"].values()}) != len(nodes):
        bad.append("two nodes on one instance")
    top = max(v["shift_mm"] or 0.0 for v in d["nodes"].values())
    d["max_shift_mm"], d["same"] = top, not bad and top <= LIMIT
    d["moved_outside_the_latch"] = [r for r in d["rows"] if r["shift_mm"] > LIMIT and r["instance"] not in
                                    {v["instance"] for v in d["nodes"].values()}]
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("same" if d["same"] else "DIFFERENT", top, bad, "outside the latch:", d["moved_outside_the_latch"])
    for n, v in d["nodes"].items():
        print(f"  {n}: {v}")
    return 0 if d["same"] else 1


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
            f"re-stamped by CLOSER-IN-SIM after DRYFIRE-PARTS-CAD's save: the other {d['n_files']} source files are byte-identical and the "
            f"{len(d['nodes'])} latch parts of the export moved at most {d['max_shift_mm']} mm (docs/cad/CLOSER-IN-SIM/latch_places.json)"))
        CS.MANIFEST.write_text(json.dumps(der, indent=1) + "\n", encoding="utf-8", newline="\n")
        return 0
    ref = json.loads((REPO / REC).read_text(encoding="utf-8"))
    h0 = CS.sha256(cad / ASM)
    if "--judge" in sys.argv:
        return judge(json.loads(OUT.read_text(encoding="utf-8")), ref)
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
    return judge({
        "label": "measured in CAD (SolidWorks, read-only, Load, rebuilt in memory)", "read": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "before": REC, "after": "PX2.SLDASM on disk", "px2_sha256_at_export": ref["cad_files"]["files"][ASM]["sha256"], "px2_sha256": h0,
        "px2_mtime": dt.datetime.fromtimestamp((cad / ASM).stat().st_mtime).strftime("%Y-%m-%d %H:%M"), "open": info, "limit_mm": LIMIT,
        "n_files": len(files), "differences": bad, "rows": rows}, ref)


if __name__ == "__main__":
    sys.exit(main())
