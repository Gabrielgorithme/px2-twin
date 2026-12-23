"""tools/cad_rehearse.py with the rehearsal on a scratch copy on this PC (coordinator 12-23: Winder is reserved; a local rehearsal counts).
Same SolidWorks half, same checks and the same comparison of the replay with the rehearsal; only the place of the copies differs.
    <mcp python> docs/cad/AXLE-LENGTH-CAD/local.py rehearse | replay"""
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_rehearse as cr  # noqa: E402

TASK, EDIT = "AXLE-LENGTH-CAD", Path(__file__).with_name("edit.py")
ASM = ["Assemblies/A. Cam.SLDASM", "Assemblies/MirrorA. Cam.SLDASM"]       # copied for the read-back, not edited


def rehearse():
    src, script_sha, edits, files = cr.read_edit(EDIT)
    cad, root = Path(cr.ws.LOCAL_CAD), REPO / "scratch" / TASK / time.strftime("r_%Y%m%d_%H%M%S")
    for r in files + ASM:
        (root / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(cad / r, root / r)
    start = {r: cr.sha(cad / r) for r in files}
    spec = {"root": root.as_posix(), "edits": edits, "files": files, "start": start, "expect": None}
    res = cr.outcome(cr.run_local(cr.compose(src, spec), TASK))
    rec = {"task": TASK, "made": cr.now(), "script": EDIT.name, "script_sha256": script_sha, "sw_half_sha256": cr.sha(cr.SW_HALF),
           "edits": edits, "start": start, "job_dir": root.relative_to(REPO).as_posix(), "where": "this PC, scratch copy", **res}
    cr.write(cr.beside(EDIT, "rehearsal"), rec)
    return rec


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rec = rehearse() if sys.argv[1] == "rehearse" else cr.replay(TASK, EDIT)
    cr.show(rec)
    print(sys.argv[1], "passed" if rec["ok"] else "NOT passed", rec.get("job_dir", rec.get("state")))
    sys.exit(0 if rec["ok"] else 1)
