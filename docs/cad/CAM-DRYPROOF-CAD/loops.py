"""CAM-DRYPROOF-CAD: the outlines of shape d13 (docs/cam_dryproof/shapes.py: d12 with the rib tip off the cutter's head), written for edit.py,
which draws them in SolidWorks. Each loop: [[x, y, centre or null], ...], the centre being that of the arc from this point to the next.
  python -m docs.cad.CAM-DRYPROOF-CAD.loops   (or run the file)   -> loops.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from docs.cam_dryproof import shapes as S  # noqa: E402

out, name, _poly = {}, [""], S._poly


def rec(occ, segs, z0, z1):
    n = len(segs)
    out.setdefault(name[0], []).append(dict(z=[z0, z1], loop=[[segs[i][0], segs[i][1], list(segs[(i + 1) % n][2:]) or None] for i in range(n)]))
    return _poly(occ, segs, z0, z1)


S._poly = rec
for f in ("_arm", "_neckwall", "_low2", "_window", "_rib2"):
    def wrap(g, k):
        def h(*a):
            name[0] = k
            return g(*a)
        return h
    setattr(S, f, wrap(getattr(S, f), f[1:]))
S.build("d13")
Path(__file__).with_name("loops.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for k, v in out.items():
    for q in v:
        print(k, q["z"], [[round(a, 4), round(b, 4), c and [round(t, 4) for t in c]] for a, b, c in q["loop"]])
