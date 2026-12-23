"""For the coordinator, AFTER the accepts in docs/handoffs/SLIDER-STOP-MATE.md: name A. Slider's new hash as the source.

Two rows of data/cad_sync/derived.json (reference.json and the px2_2026-12-22 mesh set) name A. Slider.SLDASM as Gabriel saved
it on 12-23 00:37. SLIDER-STOP-MATE changed one mate in it: every part file is byte-identical and the two parts sit 0.0003 mm
from where the mesh set has them. Only the hash, time and basis of those two sources change. It refuses unless the guard
passes on this task's read and A. Slider on disk is the file that read hashed.

    python docs/cad/SLIDER-STOP-MATE/restamp.py            # check only, writes nothing
    python docs/cad/SLIDER-STOP-MATE/restamp.py --write
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import sha256  # noqa: E402
from tools import cad_sync as cs  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

CAD = "Assemblies/A. Slider.SLDASM"
OLD = "35069f93326d304bc549e5419a9b2d825014db58ee111828359d47c8843951a2"
ROWS = ("data/cad_sync/reference.json", "data/meshes/px2_2026-12-22")
NAME = "2026-12-23_slidermate.json"


def main() -> int:
    rec = next(cs.read_json(d / NAME) for d in (cs.PENDING, cs.RECORDS) if (d / NAME).exists())
    g = cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())
    if g["verdict"] != "PASS":
        print("REFUSED, run the accepts first:", sorted({f["part"] for f in g["findings"] if f["refuse"]}))
        return 1
    new = rec["cad_files"]["files"][CAD]
    if sha256(S.PX2_DIR / CAD) != new["sha256"]:
        print("REFUSED: A. Slider on disk is not the file this task read")
        return 1
    path = REPO / "data/cad_sync/derived.json"
    der = json.loads(path.read_text(encoding="utf-8"))
    hits = [s for r in der["rows"] if r["derived"] in ROWS for s in r["sources"] if s["cad"] == CAD]
    assert len(hits) == len(ROWS) and all(s["sha256"] == OLD for s in hits), "rows are not the ones expected"
    for s in hits:
        s.update(sha256=new["sha256"], mtime=dt.datetime.fromtimestamp(new["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                 basis=s["basis"] + "; re-stamped after SLIDER-STOP-MATE (one mate replaced, part files byte-identical, stop block and "
                                    "backer within 0.0003 mm: docs/cad/SLIDER-STOP-MATE/)")
    print(f"{len(hits)} sources re-stamped" if "--write" in sys.argv else f"{len(hits)} sources would be re-stamped")
    if "--write" in sys.argv:
        path.write_text(json.dumps(der, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
