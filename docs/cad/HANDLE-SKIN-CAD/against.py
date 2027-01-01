"""HANDLE-SKIN-CAD: the part as drawn in SolidWorks (STEP, its own axes) against its target solid (frame B), both ways, mm. Outside SolidWorks; way of measuring: HANDLE-REAR-CAD/against.py.
against.py <name> <drawn.step> <target.step> [limit] -> scratch/cad/cmp/<name>.json (merged into compare.json by record.py). Simulated geometry."""
import importlib.util
import json
import sys
from pathlib import Path
import build123d as b
A = sys.argv[1:]
sys.argv = ["x"]
sys.path.insert(0, "docs/handles/rear")
import shapes as S
k = importlib.util.spec_from_file_location("rear_against", "docs/cad/HANDLE-REAR-CAD/against.py")
R = importlib.util.module_from_spec(k); k.loader.exec_module(R)
n, x, y = A[:3]
lim = float(A[3]) if len(A) > 3 else .05
o = Path("scratch/cad/cmp"); o.mkdir(exist_ok=True)
s = b.import_step(x)
assert len(s.solids()) == 1, len(s.solids())
s = s.solids()[0].moved(S.loc(n + "-1"))
b.export_step(s, str(o / f"{n}_B.step"))
(P, va), (Q, vb) = R.surf(str(o / f"{n}_B.step")), R.surf(y)
def real(o, f):
    """only for spots over the limit: is there material on one side of it? The target files of the metal sides carry two faces of no thickness (sharp corner drawn over its round); those spots are counted apart"""
    t = b.import_step(f).solids()[0]
    k = [w for w in o["worst"] if any(t.is_inside(b.Vector(w[0] + a, w[1] + c, w[2] + e)) for a in (.04, -.04) for c in (.05, -.05) for e in (.06, -.06))]
    o["worst with no material behind it"], o["worst"] = [w for w in o["worst"] if w not in k], k
    return o


r = {"limit": lim, "volume drawn": round(va, 1), "volume target": round(vb, 1), "drawn to target": real(R.far(P, Q, lim), str(o / f"{n}_B.step")), "target to drawn": real(R.far(Q, P, lim), y), "not meshed": R.HOLES}
print(n, json.dumps(r))
(o / f"{n}.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
