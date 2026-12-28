"""MAGNET-DISC: the shape, one place for its numbers. Frame B, mm (plate's own frame: part x = -z, part y = x + 235.88673, inner face at part z 4).

    python docs/cad/MAGNET-DISC/disc_shape.py  -> shape.json     (walls and volumes on the CAD's own solid; the disc's fit with sizes as sold)

The plate is LEVER-MAGNET's solid of 12-26 (volume 12641.65); his file since then has only got the strip's pocket (12631.14, same hash as in the
SMALL-EDITS-CAD record), which this shape replaces."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "LEVER-MAGNET"))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("lm_shape", HERE.parent / "LEVER-MAGNET" / "shape.py")
OLD = importlib.util.module_from_spec(_s)
_s.loader.exec_module(OLD)
PLATE, INNER_Y = OLD.PLATE, 3.5
POCKET = dict(x=(-14.237, -5.237), z=(1.0, 3.2), depth=1.7, r=1.099)     # a slot with round ends (R1.1); part y 221.65 to 230.65, part x -3.2 to -1.0
DISC = dict(x=-9.737, d=10.0, t=2.0)                                     # on the pocket's middle
TOP = dict(d=6.0, t=3.0)                                                 # clings to the disc's upper face, between the plates


def pocket(gmsh, floor_round=0.0):
    occ = gmsh.model.occ
    (x0, x1), (z0, z1), d = POCKET["x"], POCKET["z"], POCKET["depth"]
    b = occ.addBox(x0, INNER_Y - 1, z0, x1 - x0, 1 + d, z1 - z0)
    occ.synchronize()
    box = gmsh.model.getBoundingBox
    E = [e for _, e in gmsh.model.getEntities(1) if (3, b) and (lambda q: q[4] - q[1] > d and abs(q[1] - INNER_Y + 1) < 1e-3 and abs(q[4] - INNER_Y - d) < 1e-3
         and min(abs(q[0] - x0), abs(q[3] - x1)) < 1e-3 and min(abs(q[2] - z0), abs(q[5] - z1)) < 1e-3)(box(1, e))]
    assert len(E) == 4, E
    v = occ.fillet([b], E, [POCKET["r"]])[0][1]
    occ.synchronize()
    if floor_round:
        E = set()
        for _, s in gmsh.model.getBoundary([(3, v)], combined=False, oriented=False):
            if box(2, s)[1] > INNER_Y + d - 1e-3:
                E |= {q for _, q in gmsh.model.getBoundary([(2, s)], oriented=False)}
        v = occ.fillet([v], sorted(E), [floor_round])[0][1]
        occ.synchronize()
    return (3, v)


def plate(gmsh, kind="disc", floor_round=0.1, patches=((-7.7, -6.3), (-13.0, -7.7)), y=(4.5, 7.5)):
    """tools/fe geometry for the lever's landing: LEVER-MAGNET's, with the disc's pocket"""
    if kind != "disc":
        return OLD.plate(gmsh, kind == "strip", floor_round, patches, y)
    was, OLD.pocket = OLD.pocket, pocket
    try:
        return OLD.plate(gmsh, True, floor_round, patches, y)
    finally:
        OLD.pocket = was


def fit():
    """The sharp-edged disc against the pocket's R1.1 corners: how far it can slide to one plate, and what then still sits in the other one."""
    (x0, x1), (z0, z1), dep, r = POCKET["x"], POCKET["z"], POCKET["depth"], POCKET["r"]
    cx, half = (x1 - x0) / 2 - r, (z1 - z0) / 2

    def ok(D, t, gap, e, s):
        """disc pushed s to one side, no tilt, middle of the pocket's height"""
        for side in (s, -s):
            y = gap / 2 - side                                      # mouth of that pocket from the disc's middle
            if D / 2 > y + dep - e:
                return False
            c = math.sqrt(max(D * D / 4 - y * y, 0)) - cx
            if t / 2 > (half if c <= 0 else half - r + math.sqrt(r * r - c * c) if c < r else 0):
                return False
        return True
    rows = {}
    for D in (9.9, 10.0, 10.1):
        for t in (1.9, 2.0, 2.1):
            for gap, e in ((7.0, 0.0), (6.9, 0.05), (7.1, -0.05)):
                if not ok(D, t, gap, e, 0):
                    rows[f"disc {D} x {t}, plates {gap} apart, pocket depth {dep - e:.2f}"] = "DOES NOT FIT"
                    continue
                s = 0
                while ok(D, t, gap, e, s + 0.005):
                    s += 0.005
                c = max(0.0, math.sqrt(D * D / 4 - gap * gap / 4) - cx)
                rows[f"disc {D} x {t}, plates {gap} apart, pocket depth {dep - e:.2f}"] = dict(
                    slides_each_way=round(s, 2), least_in_one_plate=round(D / 2 - s - gap / 2, 2), end_play_at_floor=round(gap / 2 + dep - e - D / 2, 2),
                    stands_over_pocket_floor=round(r - math.sqrt(r * r - c * c), 2))
    return rows


def main():
    import gmsh
    out = dict(label="computed on the CAD's solid", pocket=POCKET, disc=DISC, top=TOP)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    v = [q for q in occ.importShapes(PLATE) if q[0] == 3]
    occ.synchronize()
    was = occ.getMass(*v[0])
    faces = gmsh.model.getBoundary(v, oriented=False)
    p = pocket(gmsh)
    walls = []
    for d, t in faces:
        b = gmsh.model.getBoundingBox(d, t)
        if b[4] - b[1] > 1e-3:
            q = occ.getDistance(3, p[1], 2, t)
            walls.append((round(q[0], 2), [round(c, 2) for c in q[4:7]]))
    c, _ = occ.cut(v, [p])
    occ.synchronize()
    assert len(c) == 1
    out["plate"] = dict(volume_mm3=dict(no_pocket=round(was, 2), strip_now=12631.14, disc=round(occ.getMass(*c[0]), 2)), nearest_walls_mm=sorted(walls)[:6],
                        metal_left_behind_floor_mm=round(4 - POCKET["depth"], 2))
    disc = occ.addCylinder(DISC["x"], 0, (POCKET["z"][0] + POCKET["z"][1] - DISC["t"]) / 2, 0, 0, DISC["t"], DISC["d"] / 2)
    occ.synchronize()
    i, _ = occ.intersect(c, [(3, disc)], removeObject=False, removeTool=False)
    occ.synchronize()
    out["plate"]["disc_drawn_mid_height_cuts_mm3"] = round(sum(occ.getMass(*q) for q in i if q[0] == 3), 4)
    out["plate"]["disc_to_plate_mm"] = round(occ.getDistance(3, c[0][1], 3, disc)[0], 3)
    gmsh.finalize()
    out["fit"] = fit()
    (HERE / "shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
