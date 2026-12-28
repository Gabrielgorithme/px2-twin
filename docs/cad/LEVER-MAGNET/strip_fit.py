"""LEVER-MAGNET: the strip in its two pockets, least distance on the solids (CAD plate + shape.py's pocket, its mirror, new_parts.py's outline at
asm_edit.py's place). It is what asm_edit.py's slider() will measure in SolidWorks.   -> strip_fit.json     Frame B, mm."""
import json
from pathlib import Path

import gmsh

import asm_edit
import new_parts as N
import shape

HERE = Path(__file__).resolve().parent
PX, PY, PZ = asm_edit.STRIP_AT[3]                                   # the plate's own frame
X0, Y0, Z0 = PY - 235.88673, 7.5 - PZ, -PX


def outline(bx, by, w=N.W, t=N.T):
    x, y = w / 2 - bx, t / 2 - by
    return [(-x, -t / 2), (x, -t / 2), (w / 2, -y), (w / 2, y), (x, t / 2), (-x, t / 2), (-w / 2, y), (-w / 2, -y)]


def main():
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    v = [q for q in occ.importShapes(shape.PLATE) if q[0] == 3]
    occ.synchronize()
    front, _ = occ.cut(v, [shape.pocket(gmsh)])
    back = occ.copy(front)
    occ.mirror(back, 0, 1, 0, 0)
    occ.synchronize()

    def fit(pts, dx=0.0, dz=0.0):
        """least distance to each plate, and the volume that cuts into them"""
        p = [occ.addPoint(X0 + dx + x, Y0 - N.L / 2, Z0 + dz + z) for x, z in pts]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(a, b) for a, b in zip(p, p[1:] + p[:1])])])
        s = [q for q in occ.extrude([(2, f)], 0, N.L, 0) if q[0] == 3]
        occ.synchronize()
        d = [round(occ.getDistance(3, s[0][1], 3, q[0][1])[0], 3) for q in (front, back)]
        c, _ = occ.intersect(s, front + back, removeObject=True, removeTool=False)
        occ.synchronize()
        cut = sum(occ.getMass(*q) for q in c if q[0] == 3)
        occ.remove([q for q in c if q[0] == 3], recursive=True)
        occ.synchronize()
        return dict(to_plates_mm=d, cuts_into_them_mm3=round(cut, 4))
    now = [N.OUTLINE[k][:2] for k in ("A", "B", "C1", "D1", "E", "F", "G", "H")]
    assert max(abs(a - b) for p, q in zip(now, outline(N.BREAK_X, N.BREAK_Y)) for a, b in zip(p, q)) < 1e-9
    rows = {"designed, centred (what asm_edit.py draws)": fit(now), "designed, 0.05 lower, on the pockets' lower wall": fit(now, 0, -0.05),
            "designed, on the lower wall and 0.05 to one end": fit(now, 0.05, -0.05)}
    for bx, by in ((1.1, 0.7), (1.0, 0.7), (0.7, 0.7)):
        n = f"breaks {bx} x {by}"
        rows[n + ", centred"], rows[n + ", on the lower wall"] = fit(outline(bx, by)), fit(outline(bx, by), 0, -0.05)
    gmsh.finalize()
    o = dict(label="computed on the CAD's solids", strip=dict(w=N.W, t=N.T, length=N.L, break_x=N.BREAK_X, break_y=N.BREAK_Y,
             volume_mm3=round((N.W * N.T - 2 * N.BREAK_X * N.BREAK_Y) * N.L, 2)), rows=rows)
    (HERE / "strip_fit.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))
    c, s = list(rows.values())[:2]
    assert all(0.03 < d < 0.11 for d in c["to_plates_mm"]) and c["cuts_into_them_mm3"] < 1e-4, "asm_edit.py's check would stop"
    assert s["cuts_into_them_mm3"] < 1e-4, "seated, it cuts into the pocket"


if __name__ == "__main__":
    main()
