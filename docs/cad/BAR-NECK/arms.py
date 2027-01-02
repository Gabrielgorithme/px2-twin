"""BAR-NECK: the body that replaces `Skin_Arms` in his part, drawn by neck.py without any hole (his own sketches cut those), with the same joint as today, x 21.8 of the part. Outside SolidWorks.

    PYTHONPATH=scratch/ocp python -m docs.tens_topo.whole.neck plain=1      (after a full run of neck.py)
    PYTHONPATH=scratch/ocp python docs/cad/BAR-NECK/arms.py                 -> Skin_Arms_neck.step, arms.json

Joint at 21.8: there the underside is his own R3.5 and the side his own R8, which the new neck carries on past it. So the body begins with 1.19 mm of the mount itself (its cross screw hole closed), then the neck."""
import json
import sys
from pathlib import Path

import build123d as b
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO)]
from docs.tens_topo import build as B  # noqa: E402
from docs.tens_topo.whole.neck import NECK, SIDE  # noqa: E402

J, NEW = 21.8 - 247.486682, NECK["joint"]


def box(x0, x1, y0, y1, z0, z1):
    return b.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * b.Box(x1 - x0, y1 - y0, z1 - z0)


def rim(v, x, side):
    """Direction of every face that reaches the plane x, on 9 points of each of its edges there."""
    q = []
    for f in v.faces():
        bb = f.bounding_box()
        if bb.size.X < 1e-3 or not (bb.max.X > x + .01 if side > 0 else bb.min.X < x - .01):
            continue
        for e in f.edges():
            k = e.bounding_box()
            if abs(k.min.X - x) < 2e-3 and abs(k.max.X - x) < 2e-3 and e.length > .05:
                q += [(np.array([p.Y, p.Z]), np.array([*f.normal_at(p)])) for p in (e @ float(u) for u in np.linspace(.05, .95, 9))]
    return q


def main():
    arms, mount = (b.Solid(b.import_brep(str(REPO / f"scratch/neck/neck_{k}.brep")).solids()[0].wrapped) for k in ("plain", "mount"))
    far = box(J, NEW, -30, 30, 0, 50)
    plug = box(J, NEW, -12, 12, 15.3, 20.5)                      # the slice's own section across the cross screw: his R8 sides, straight up and down
    for h in (1, -1):
        plug -= b.Pos(SIDE["x"], B.YM + h * (SIDE["y"] - B.YM), 18) * b.Cylinder(SIDE["r"], 20)
    part = max(plug.solids(), key=lambda s: -abs(s.center().Y - B.YM))
    v = ((mount & far) + part) + (arms & box(NEW, -100, -80, 80, 0, 50))
    v = v.clean()
    s = v.solids()
    print([(x.is_valid, round(x.volume, 2), len(x.faces())) for x in s], flush=True)
    assert len(s) == 1 and s[0].is_valid
    M = np.linalg.inv(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4))
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_Transform
    from nanocct.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(*M[:3].ravel().tolist())
    w = b.Solid(BRepBuilderAPI_Transform(s[0].wrapped, t, True).Shape())
    out = HERE / "Skin_Arms_neck.step"
    b.export_step(w, str(out))
    out.write_bytes(out.read_bytes().replace(b"\r\n", b"\n"))
    back = b.import_step(str(out)).solids()
    assert len(back) == 1 and back[0].is_valid
    bb = back[0].bounding_box()

    def across(x, a, c):
        A, C, worst = rim(a, x, 1), rim(c, x, -1), (0, None)
        P = np.array([p for p, _ in C])
        for p, n in A:
            d = np.hypot(*(P - p).T)
            i = np.flatnonzero(d < d.min() + .02)
            t = min(float(np.degrees(np.arccos(np.clip(n @ C[j][1], -1, 1)))) for j in i)
            if d.min() < .15 and t > worst[0]:
                worst = (t, np.round(p, 2).tolist())
        return {"points": len(A), "direction off, worst, deg": round(worst[0], 2), "at y z, frame B": worst[1]}
    r = {"_label": "computed from the STEP file, mm", "part's frame, x from to": [round(bb.min.X, 3), round(bb.max.X, 3)], "mm3": round(back[0].volume, 1), "faces": len(back[0].faces()),
         "across the joint with his mount, x 21.8": across(J, s[0], mount & box(-262, J, -30, 30, 0, 50))}
    (HERE / "arms.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r))


if __name__ == "__main__":
    main()
