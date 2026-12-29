"""Largest distance between two STEPs of the Tensioner, both ways, mm: at the root's four climbs and everywhere else (part frame).

    python docs/cad/TENSIONER-CHAMFER/distance.py A.step B.step [key]      -> distance.json, under key"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "DRYFIRE-PARTS-CAD"))
from compare import surface  # noqa: E402


def main(a, b, key=""):
    m = [surface(p, h=0.6, curv=120) for p in (a, b)]
    out = {"files": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (a, b)}, "volumes_mm3": [round(abs(q.volume), 2) for q in m]}
    for n, (p, q) in (("first to second", m), ("second to first", m[::-1])):
        x = np.unique(np.r_[p.vertices[np.unique(p.faces)], p.triangles_center], axis=0)
        d = np.concatenate([trimesh.proximity.closest_point(q, c)[1] for c in np.array_split(x, 80)])
        z = abs(x[:, 2])
        climb = (z > 15.4) & (z < 23.8) & (x[:, 1] > -7.1)
        out[n] = {k: [round(float(d[i]), 4), x[i].round(2).tolist()] for k, s in (("climbs", climb), ("elsewhere", ~climb)) for i in [np.where(s, d, -1).argmax()]}
    print(json.dumps(out, indent=1))
    if key:
        f = HERE / "distance.json"
        old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        f.write_text(json.dumps(old | {key: out}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
