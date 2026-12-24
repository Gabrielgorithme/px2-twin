"""TWIN-TRUTH-FIX: the latch export's row in data/cad_sync/derived.json, and latch_contact's governing tag moved to it
(coordinator, 12-24). Run once after build_latch_export.py.

- data/latch_export/<id>: every part latch_contact reads, with the hash of the file it was read from, the three
  assemblies that place them, and the four parts whose spring and stop values the sim holds as typed numbers (they were
  sources of the searbush row, so a change to one of them still stops a latch merge).
- docs/sear_bush/searbush_asbuilt_spec.json: no longer governing, latch_contact does not read it. Still listed, still stale.
- data/meshes/px2_2026-12-22: its one governing tag was latch_contact's; the row stays live and stale for CAD-RESYNC-LAST.
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin import cad_stale as CS  # noqa: E402
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402

TYPED = ("TriggerSpring", "TriggerPlunger", "SafetyStopBolt", "SearSpring")
WHO = "px2_twin/sims/latch_contact"
d = CS.load_manifest()
by = {r["derived"]: r for r in d["rows"]}
new = f"data/latch_export/{CC.MESH_SET}"
assert new not in by
cad = CS.cad_dir()
p = json.loads((REPO / new / "parts.json").read_text(encoding="utf-8"))
bush, mesh = by["docs/sear_bush/searbush_asbuilt_spec.json"], by["data/meshes/px2_2026-12-22"]


def src(rel: str, h: str, why: str) -> dict:
    f = cad / rel
    assert CS.sha256(f) == h, f"{rel}: not today's file"
    return {"cad": rel, "sha256": h, "mtime": CS._mtime_iso(f.stat().st_mtime_ns), "why": why}


rows = [src(rel, h, "read by build_latch_export.py; positions" if rel.startswith("Assemblies/") else "read by build_latch_export.py")
        for rel, h in p["sources"].items()]
rows += [src(s["cad"], s["sha256"], "not read as geometry: the sim's typed spring or stop values belong to it (from the searbush row)")
         for s in bush["sources"] if s["cad"].split("/")[1][:-7] in TYPED]
assert len(rows) == len(p["sources"]) + len(TYPED)
row = {"derived": new, "what": "latch-only CAD export: the parts latch_contact takes outlines or positions from (cad_contact.LATCH_NODES), frame B, Load",
       "task": "TWIN-TRUTH-FIX", "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"),
       "readers": [f"{WHO} (cad_contact.py, latch_margin.py, mesh_clearance.py)", "docs/latch_margin/study.py"], "sources": rows,
       "governing": [f"{WHO} (the sear-trigger contact outlines, open stops, closer and midarm are cut from this export)"]}
for r in (bush, mesh):
    assert len(r["governing"]) == 1 and r["governing"][0].startswith(WHO)
    del r["governing"]
mesh["readers"] = [x for x in mesh["readers"] if WHO not in x]
bush["readers"] = [x for x in bush["readers"] if WHO not in x]
d["rows"].append(row)
CS.MANIFEST.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(rows), "sources")
