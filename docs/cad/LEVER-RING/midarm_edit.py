"""LEVER-RING, mid arms: the rear M3 tie screw moves 5.7 away from the trigger pocket, so its head recess no longer opens into it.
Two numbers of PlateMidarmV2's Sketch10; the right half (clear hole, recess) is derived from it and must follow. NOT RUN YET: on a copy first."""
import math

EDITS = ["Components/PlateMidarmV2.SLDPRT", "Components/PlateMidarmV2_M.SLDPRT"]
OLD = (-12.95, 22.0)                                                   # part mm
NEW = (-16.5, 17.5)
FRONT = (37.0705, 4.2221)
TO_M = (25.5864, -58.1676)                                             # left half's x, y -> right half's (reference.json, both screws)


def holes(d, r):
    """Places (x, y) of the holes of radius r along the part's z."""
    return sorted({(round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for _, i in find_faces(d, type="cylinder", radius_mm=r)
                   if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6})


def has(places, p, tol=0.005):
    return sum(math.dist(p, q) < tol for q in places)


def m(p):
    return p[0] + TO_M[0], p[1] + TO_M[1]


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    activate(left)
    for d, v in ((left, 7775.004), (right, 7575.706)):
        assert not whats_wrong(d), whats_wrong(d)
        assert abs(mass(d)["volume_mm3"] - v) < 0.05, ("not the mid arm this was worked out on", mass(d))
    for n, v in (("D3@Sketch10", 22.0), ("D4@Sketch10", 12.95)):
        assert abs(dim(left, n)["value_mm"] - v) < 1e-4, (n, dim(left, n))
    assert has(holes(left, 1.25), OLD) == has(holes(left, 1.25), FRONT) == 1, holes(left, 1.25)
    for r in (1.55, 3.1):
        assert has(holes(right, r), m(OLD)) == has(holes(right, r), m(FRONT)) == 1, (r, holes(right, r))

    set_dim(left, "D3@Sketch10", value_mm=NEW[1])
    set_dim(left, "D4@Sketch10", value_mm=-NEW[0])
    dim_rename(left, "D3@Sketch10", "RearScrew_Y")
    dim_rename(left, "D4@Sketch10", "RearScrew_X")
    assert not rebuild(left), whats_wrong(left)
    activate(right)
    assert not rebuild(right), whats_wrong(right)

    assert holes(left, 1.25) and has(holes(left, 1.25), NEW) == 1 and has(holes(left, 1.25), FRONT) == 1 and not has(holes(left, 1.25), OLD, 1.0), holes(left, 1.25)
    for r in (1.55, 3.1):
        got = holes(right, r)
        assert has(got, m(NEW)) == 1 and has(got, m(FRONT)) == 1 and not has(got, m(OLD), 1.0), (r, got, "the right half must follow")
    v = [mass(d)["volume_mm3"] for d in (left, right)]
    assert abs(v[0] - 7775.004) < 0.05, v                              # same 2.5 hole through the same 6.45
    walls = [i["area_mm2"] for _, i in find_faces(right, type="cylinder", radius_mm=3.1)
             if math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), m(NEW)) < 0.005]
    assert abs(sum(walls) - 2 * math.pi * 3.1 * 3.0) < 0.05, ("the recess is still open on one side", walls)       # a whole wall, 3.0 deep
    assert abs(v[1] - RIGHT_NEW) < 0.25, v
    return {"volume_mm3": v, "recess_wall_mm2": sum(walls)}


RIGHT_NEW = 7572.85                     # today 7575.706; the recess is whole now, on the export's own solid
