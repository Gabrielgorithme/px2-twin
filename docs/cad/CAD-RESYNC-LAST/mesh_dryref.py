"""CAD-RESYNC-LAST: build the new mesh set from this task's read with the guard run against a SCRATCH copy of
data/cad_sync/reference.json into which the accepts written for the coordinator are applied (the committed reference
is not touched; the guard code, thresholds and registry are the committed ones). The guard must PASS on that copy,
exactly as it will once the coordinator runs the same accept commands.

    python docs/cad/CAD-RESYNC-LAST/mesh_dryref.py <record.json> <mesh_id> <accept-group> [<accept-group> ...]
    each accept-group is "Part1,Part2,...@record.json" (the record the coordinator's accept will use)
"""
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

rec_path, mesh_id, groups = sys.argv[1], sys.argv[2], sys.argv[3:]
assert not (REPO / "data" / "meshes" / mesh_id).exists(), f"mesh id {mesh_id} exists already"
scratch_ref = REPO / "scratch" / "reference_after_accepts.json"
shutil.copyfile(cs.REFERENCE, scratch_ref)
committed_hash = cs.sha256(cs.REFERENCE)
cs.REFERENCE = scratch_ref  # load_reference() / accept writes go to the scratch copy only
reg = cs.load_registry()
ref = cs.read_json(scratch_ref)
for g in groups:
    parts, rp = g.rsplit("@", 1)
    acc = cs.accept_parts(ref, cs.read_json(rp), parts.split(","), "CAD-RESYNC-LAST (scratch dry run)", reg)
    print("scratch accept:", acc)
cs.write_json(scratch_ref, ref)
gd = cs.guard(cs.read_json(rec_path)["parts"], ref, reg)
print("guard on scratch reference:", gd["verdict"], [f["message"] for f in gd["findings"] if f["refuse"]])
if gd["verdict"] != "PASS":
    sys.exit(1)
rc = cs.main(["cosmetic", "--record", rec_path, "--mesh-id", mesh_id, "--task", "CAD-RESYNC-LAST", "--no-viewer"])
assert cs.sha256(REPO / "data" / "cad_sync" / "reference.json") == committed_hash, "committed reference changed!"
print("committed reference unchanged:", committed_hash)
sys.exit(rc)
