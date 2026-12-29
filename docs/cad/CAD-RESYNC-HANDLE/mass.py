"""CAD-RESYNC-HANDLE: mass and centre of gravity of what the twin draws, old handle against new -> mass.json
The parts of mesh set px2_2026-12-27 (strings and hidden masters left out), CAD masses and centres (data/cad_sync/reference.json, before this task and now), Load, frame B, handle down; and the new one folded.
The other parts are the 12-27 read: CAD-RESYNC-BOW runs this again after its own read (python docs/cad/CAD-RESYNC-HANDLE/mass.py)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "px2_twin/web/3d/checks")]
import handle_fold as HF  # noqa: E402

BASE = "e5615b43"                                                     # the branch's start: the swivel handle
MASTER = re.compile(r"Stock$|Master|String|Cable[PM]_ext|\^")


def read(rev, f):
    return json.loads(subprocess.run(["git", "show", f"{rev}:{f}"], cwd=ROOT, capture_output=True, check=True).stdout) if rev else json.loads((ROOT / f).read_text(encoding="utf-8"))


def total(rev, folded=False):
    ref = read(rev, "data/cad_sync/reference.json")["parts"]
    shown = {p["product"] for p in read(rev, "data/meshes/px2_2026-12-27/parts.json")["parts"]}
    R = json.loads((HF.WEB / "twin/fold_rule_px2_2026-12-27.json").read_text(encoding="utf-8"))
    fold = HF.Fold()
    move = {c: HF.move(fold.pivots()[b["part"]], b["table"][-1]) for b in R["bodies"] for c in HF.GROUPS[b["part"]]} if folded else {}
    m = np.zeros(4)
    h, no = np.zeros(4), []
    for k, q in ref.items():
        base = k.split("@")[0]
        if base not in shown or MASTER.search(base):
            continue
        if not q.get("com_mm") or not q.get("mass_g"):
            no.append(k)
            continue
        for i in q["instances"]:
            t = np.array(i["transform"], float)
            c = t[:9].reshape(3, 3).T @ q["com_mm"] + t[9:12]
            name = i["name"].split("/")[-1]
            if name in move and i["name"].startswith("A. Handles-1/"):
                c = (move[name] @ [*c, 1])[:3]
            v = q["mass_g"] * np.array([1, *c])
            m += v
            if i["name"].startswith("A. Handles-1/") and (base.startswith(("Handle", "TopHandle")) or name in OWN):
                h += v
    say = lambda v: {"mass_g": round(v[0], 1), "centre_B_mm": [round(x / v[0], 2) for x in v[1:]]}  # noqa: E731
    return {"all_parts": say(m), "handle": say(h), "no_mass": no}


OWN = {*(c for g in HF.GROUPS.values() for c in g), "M4x30-1", "M4x30-3", "M4x30-4", "M4x30-5", "M4x30-6", *(f"M6x{n}-{i}" for n in (16, 20) for i in (1, 2, 3))}
o = {"label": "measured (CAD), parts not weighed", "old, swivel handle": total(BASE), "new, handle down": total(None), "new, handle folded": total(None, True)}
(HERE / "mass.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1))
