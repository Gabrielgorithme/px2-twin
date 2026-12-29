"""CAD-RESYNC-BOW: docs/cad/BOW-EDITS-CAD/clamp_fe.py's shot solve once more with a finer mesh on the pocket's face over the axle's hole, where the twin's picture has its highest spot:
the old elements there were coarser (1.5 mm) than the twin's own facets. Same part, loads and contact.

    python docs/cad/CAD-RESYNC-BOW/clamp_solve.py      -> clamp_solve.json     (Winder)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "BOW-EDITS-CAD")]
import clamp_fe as C  # noqa: E402
from tools import fe  # noqa: E402

if __name__ == "__main__":
    c = C.case("shot", 2.0)
    c["name"], c["refine"] = "CRB_clamp_shot", [*c.get("refine", []), dict(at=[11.1, -2.45, -9.9], r=2.5, h=0.7)]
    r = fe.solve(c, where="winder", timeout_s=2400, quiet=True)
    f = r.fields()
    n = np.unique(f["tets"][f["body"] == 0])
    m = np.linalg.norm(f["nodes"][n] - [11.1, -2.45, -9.9], axis=1) < 1.5
    out = {"label": "simulated", "key": r["key"], "axle_N": 2020.0, "corner_R05": C.corner(f), "pocket_face_MPa": round(float(f["vm"][n][m].max()), 1), "n_nodes": r["n_nodes"], "solve_s": r["solve_s"], "warnings": r["warnings"]}
    (HERE / "clamp_solve.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, default=float))
