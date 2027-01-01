"""Stress in the grip halves where the soft strip's two holes and the glue sit, from the finished halves solve (400 N knock) -> pegs.json. simulated; hole factor 3 by hand.   Run: pegs.py KEY [KEY]"""
import json
import sys
sys.path.insert(0, ".")
import numpy as np
from tools.fe import api
res = {"label": "simulated, one density, 400 N knock at the toe; highest von Mises within 2.5 mm of the hole's middle; the hole itself is not in the model: x 3 by hand (round hole in a pulled plate)"}
for key in sys.argv[1:]:
    r = api.load(key); F = r.fields(); print({k: getattr(v, "shape", None) for k, v in F.items()})
    X = next(F[k] for k in ("nodes", "X", "xyz") if k in F); vm = next(F[k] for k in ("vm", "von_mises", "vm_node") if k in F)
    res[key] = {"case": r["name"]}
    for n, s, y in (("left", 1, 6.65), ("right", -1, -7.35)):
        q = np.linalg.norm(X - np.array([-258.5, y, -3.47 - 21 - 1.4]), axis=1) < 2.5
        res[key][n] = {"nodes": int(q.sum()), "MPa": round(float(vm[q].max()), 1), "u with the hole": round(float(vm[q].max()) * 3 / 460, 3)} if q.any() else None
json.dump(res, open("docs/fe/handle_rear/pegs.json", "w", encoding="utf-8", newline="\n"), indent=1); print(json.dumps(res, indent=1))
