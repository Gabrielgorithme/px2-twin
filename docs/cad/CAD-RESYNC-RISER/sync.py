"""CAD-RESYNC-RISER: the two parts' accepts of the whole-bow read of 12-30 and data/cad_sync/derived.json after it. No SolidWorks. Run once.

    python docs/cad/CAD-RESYNC-RISER/sync.py accept | derived      (in this order; derived after mesh_set.py and derived_files.py)

The guard passed on the read as it is (no refusal): the edits are RISER-CORNER-CAD's and TENSIONER-EDGE-CAD's, audited; the three parts' new values become the reference."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402

TASK, DAY, REC = "CAD-RESYNC-RISER", "2026-12-30", "2026-12-30_resyncriser"
WHY = {"RISER-CORNER-CAD": ["RiserLeft", "RiserRight"], "TENSIONER-EDGE-CAD": ["Tensioner"]}


def accept():
    ref, reg, rec = cs.load_reference(), cs.load_registry(), cs.read_json(cs.RECORDS / f"{REC}.json")
    assert cs.guard(rec["parts"], ref, reg)["verdict"] == "PASS"
    for t, parts in WHY.items():
        for p in parts:                                  # the part itself, not its registry group
            ref["parts"][p] = dict(rec["parts"][p], source=f"{rec['date']} {rec['tag']} read, accepted by {TASK} (judged by {t})")
    ref["updated"] = dt.date.today().isoformat()
    cs.write_json(cs.REFERENCE, ref)
    print(cs.guard(rec["parts"], ref, reg)["verdict"])


def derived():
    rec = cs.read_json(cs.RECORDS / f"{REC}.json")
    assert cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())["verdict"] == "PASS"
    F, DER = rec["cad_files"]["files"], ROOT / "data/cad_sync/derived.json"
    d = json.loads(DER.read_text(encoding="utf-8"))
    rows, by, now = d["rows"], {r["derived"]: r for r in d["rows"]}, dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    H = f"hashed by the {TASK} cad_sync read (record {REC})"

    def src(cad, basis=H):
        return {"cad": cad, "sha256": F[cad]["sha256"], "mtime": dt.datetime.fromtimestamp(F[cad]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}

    def add(new, old, why, what, basis=H):
        assert new not in by and (ROOT / new).exists(), new
        o = by[old]
        rows.append({"derived": new, "what": what, "task": TASK, "read_on": now, "readers": o["readers"], "sources": [src(s["cad"], basis) for s in o["sources"]]})
        o["superseded_by"] = f"{new} ({TASK}, {DAY}: {why})"

    add(f"data/meshes/px2_{DAY}", "data/meshes/px2_2026-12-29", "p2_sized moved onto the 12-30 set, FE fields re-mapped; kept, nothing reads it as a build",
        f"the twin's 3D mesh set and FE part map (p2_sized, front page): risers and Tensioner from the whole-bow read of 12-30, the other parts' triangles as on 12-29 (docs/cad/{TASK}/mesh_set.py)")
    v = json.loads((ROOT / f"docs/cad/{TASK}/derived_files.json").read_text(encoding="utf-8"))["steps"]["Tensioner"]["volume_mm3_old_new"]
    add(f"docs/fe/inputs/Tensioner_{DAY}.step", "docs/fe/inputs/Tensioner_2026-12-29.step", "TENSIONER-EDGE-CAD's rib and low edge; kept: input of committed FE results",
        f"Tensioner STEP copy exported read-only from the part saved in his CAD ({v[1]} mm3; {v[0]} before), part frame as the old copy", H + f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)")
    add(f"docs/cad/CAD-STALE/trigger_zone_envelope_{DAY}.json", "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-29.json", "TENSIONER-EDGE-CAD's rib", by["docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-29.json"]["what"],
        H + f"; silhouette from mesh set px2_{DAY}")
    r = by["data/cad_sync/reference.json"]
    r["sources"] = [src(c, H + f"; guard PASS {len(rec['parts'])}/{len(rec['parts'])} parts against the reference after the accepts") for c in sorted(F)]
    r["task"], r["read_on"] = r["task"] + f", {TASK}", now
    for r in rows:
        if not r.get("superseded_by") and not r.get("pinned"):
            off = [s["cad"] for s in r["sources"] if s["cad"] not in F or F[s["cad"]]["sha256"] != s["sha256"]]
            if off:
                print("STILL BEHIND:", r["derived"], off)
    DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"accept": accept, "derived": derived}[sys.argv[1]]()
