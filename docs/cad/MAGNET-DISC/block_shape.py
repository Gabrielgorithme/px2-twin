"""MAGNET-DISC: the shape, one place for its numbers. Frame B, mm (plate's own frame: part x = -z, part y = x + 235.88673, inner face at part z 4).

    python docs/cad/MAGNET-DISC/block_shape.py  -> shape.json     (walls and volumes on the CAD's own solid; the block's fit with sizes as sold)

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
POCKET = dict(x=(-13.0, -8.2), z=(2.4, 4.6), depth=1.7, r=1.099)         # a slot with round ends (R1.1); part y 222.887 to 227.687, part x -4.6 to -2.4
BLOCK = dict(x=-10.6, w=3.0, t=2.0, length=10.0)                         # bought 10 x 3 x 2, long side across the bow, poles up and down
UNDER = dict(x=-10.1, d=6.0, t=2.0)                                      # today's 6 x 2, clings to the block's lower face, between the plates; 0.5 to the front, nearer to the bar's magnet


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


def plate(gmsh, kind="block", floor_round=0.1, patches=((-7.7, -6.3), (-13.0, -7.7)), y=(4.5, 7.5)):
    """tools/fe geometry for the lever's landing: LEVER-MAGNET's, with the block's pocket"""
    if kind != "block":
        return OLD.plate(gmsh, kind == "strip", floor_round, patches, y)
    was, OLD.pocket = OLD.pocket, pocket
    try:
        return OLD.plate(gmsh, True, floor_round, patches, y)
    finally:
        OLD.pocket = was


def fit():
    """The sharp-edged block against the slot's round ends, sizes as sold (0.1 mm either way): does it fit, and how much always stays in each plate."""
    (x0, x1), (z0, z1), dep = POCKET["x"], POCKET["z"], POCKET["depth"]
    r = (z1 - z0) / 2
    cx = (x1 - x0) / 2 - r
    rows = {}
    for w in (2.9, 3.0, 3.1):
        for t in (1.9, 2.0, 2.1):
            c = max(0.0, w / 2 - cx)
            up = math.sqrt(r * r - c * c)
            rows[f"section {w} x {t}"] = dict(fits=t / 2 <= up, stands_over_lower_wall=round(r - up, 2), play_up_down=round(2 * up - t, 2),
                                              play_along_bow=round(2 * (cx + math.sqrt(r * r - t * t / 4)) - w, 2))
    for length in (9.9, 10.0, 10.1):
        for gap, e in ((7.0, 0.0), (6.9, 0.05), (7.1, -0.05)):
            room = gap + 2 * (dep - e)
            rows[f"length {length}, plates {gap} apart, pockets {dep - e:.2f} deep"] = dict(fits=length <= room, play_across=round(room - length, 2), least_in_one_plate=round(length - gap - dep + e, 2))
    assert all(q["fits"] for q in rows.values())
    return rows


def main():
    import gmsh
    out = dict(label="computed on the CAD's solid", pocket=POCKET, block=BLOCK, under=UNDER)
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
    out["plate"] = dict(volume_mm3=dict(no_pocket=round(was, 2), strip_now=12631.14, block=round(occ.getMass(*c[0]), 2)), nearest_walls_mm=sorted(walls)[:6],
                        metal_left_behind_floor_mm=round(4 - POCKET["depth"], 2))
    block = occ.addBox(BLOCK["x"] - BLOCK["w"] / 2, -BLOCK["length"] / 2, (POCKET["z"][0] + POCKET["z"][1] - BLOCK["t"]) / 2, BLOCK["w"], BLOCK["length"], BLOCK["t"])
    occ.synchronize()
    i, _ = occ.intersect(c, [(3, block)], removeObject=False, removeTool=False)
    occ.synchronize()
    out["plate"]["block_drawn_mid_height_cuts_mm3"] = round(sum(occ.getMass(*q) for q in i if q[0] == 3), 4)
    out["plate"]["block_to_plate_mm"] = round(occ.getDistance(3, c[0][1], 3, block)[0], 3)
    gmsh.finalize()
    out["fit"] = fit()
    (HERE / "shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
