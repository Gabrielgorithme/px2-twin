"""CAD-RESYNC-TRIM: docs/cad/CAD-STALE/trigger_zone_envelope_2027-01-01_trim.json from mesh set px2_2027-01-01_trim, with docs/cad/CAD-RESYNC-KNOB/derived_files.py's recipe -> derived_files.json.
    python docs/cad/CAD-RESYNC-TRIM/derived_files.py"""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
K = importlib.import_module("docs.cad.CAD-RESYNC-KNOB.derived_files")
src = Path(K.__file__).read_text(encoding="utf-8")
for a, b in (('"px2_2026-12-30", part + "#1"', '"px2_2027-01-01", part + "#1"'), ('CC._scene("px2_2027-01-01")', 'CC._scene("px2_2027-01-01_trim")'), ("the 12-30 file with", "the file before with")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(compile(src.split('if __name__ == "__main__"')[0], K.__file__, "exec"), K.__dict__)     # noqa: S102  the same functions, on the two sets of this task
K.TASK, K.OLD, K.DAY = "CAD-RESYNC-TRIM", "2027-01-01", "2027-01-01_trim"
r = {"envelope": K.envelope()}
(HERE / "derived_files.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(r, indent=1))
