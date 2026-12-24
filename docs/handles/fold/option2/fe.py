"""HANDLE-DESIGN-2: CalculiX solves of the metal, both positions, two meshes each, on Winder. Writes fe.json.

Load: the 400 N knock at the grip end (assumed, once, no yield) = 55.4 N m at the folding pin. Cocking (21.5 N m, plus 2.1 for
the bow's weight = 23.6) runs the same way through the same parts as the folded knock, so its stresses are that solve x 23.6 / 55.4.
  bone_down      left bone, half the knock, folding way; the bolt presses the upper groove wall in front, the lower one behind
  bone_folded    same, unfolding way: the walls swap
  bone_stop      over-folding knock: the tail on its stop screw in the base plate
  block_down     hub and base plate: bolt on the lower slope of the "down" notch, plate held at its screw seats and top edge
  block_folded   the same with the "folded" notch, plate held at its screw seats and bottom edge
  bolt           the bolt between the hub's slope and the groove walls
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/fe.py [case ...]
"""
import hashlib
import json
import math
import sys

import gmsh
import numpy as np

import solids as S
from shape import D_, HERE, I, KW, M, NV, P, DV, at, screw_at, stop_point  # noqa: F401
from tools import fe

W = I.CACHE / "opt2"
RN = (D_["nose_tip_r"] + 1.4 + D_["hub_r"]) / 2           # middle of the slope on the hub
RA, RB = D_["slope_end_r"] + 1.7, 35.0                    # where the bolt bears in the grooves
END = np.array(I.g(I.U_END, 21))
TK = 400.0 * float(np.linalg.norm(END - P))
TC = 23.6e3
C45 = {"E": 210000.0, "nu": 0.3, "Sy": 370.0}
cross = lambda r, q: r[0] * q[1] - r[1] * q[0]
v3 = lambda p, y=0.0: [float(p[0]), float(y), float(p[1])]


def knock():
    """400 N at the grip end, square to the line from the folding pin, folding way (rearward and up)."""
    v = END - P
    return 400.0 * np.array([v[1], -v[0]]) / np.linalg.norm(v)


def turned(p, on):
    a = -math.radians(I.FOLD if on else 0.0)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ np.asarray(p, float)


def step(name, make):
    """STEP written once per shape: its bytes are part of the solve's cache key."""
    src = hashlib.sha256((repr(D_) + (HERE / "shape.py").read_text(encoding="utf-8") + name).encode()).hexdigest()
    f, tag = W / f"fe_{name}.step", W / f"fe_{name}.sha"
    if f.exists() and tag.exists() and tag.read_text() == src:
        return str(f)
    S.begin(name)
    b = make()
    S.occ.remove([e for e in S.occ.getEntities(3) if e not in b], recursive=True)
    S.occ.synchronize()
    assert len(b) == 1, name
    gmsh.write(str(f))
    gmsh.finalize()
    tag.write_text(src)
    return str(f)


def wall(r0, r1, off, y0, y1, side, turn=False):
    """The straight wall off mm beside the bolt's middle, between r0 and r1, as part of a 600 mm cylinder."""
    a, b = at(r0, off), at(r1, off)
    n = NV * side
    if turn:
        a, b, n = P + turned(a - P, True), P + turned(b - P, True), turned(n, True)
    c, lo, hi = (a + b) / 2 - n * 600.0, np.minimum(a, b) - 0.4, np.maximum(a, b) + 0.4
    return {**fe.cyl(v3(c), [0, 1, 0], 600.0, tol=0.05), **fe.box([lo[0], y0, lo[1]], [hi[0], y1, hi[1]], centroid=True)}


def flat_side(yi, near_pin):
    """Sideways hold on the bone's inner face, clear of the pin's bore (its nodes are turned to cylindrical directions)."""
    sel = [fe.plane("y", yi, **fe.box([c[0] - k, yi - 0.1, c[1] - k], [c[0] + k, yi + 0.1, c[1] + k])) for c, k in ((near_pin, 3.6), *((q, 7) for q in screw_at()))]
    return fe.fix(sel, "y")


def bone_case(name, way):
    """way +1: knock folds the lowered handle; -1: knock unfolds the folded one (drawn in the lowered pose)."""
    f = knock() * way / 2
    ym, yi, yg = (D_["bone_in"] + D_["bone_neck_out"]) / 2, D_["bone_in"], D_["groove_out"]
    h1, h2 = screw_at()[1:]
    k = float((END - h1) @ (h2 - h1)) / float((h2 - h1) @ (h2 - h1))
    N = TK / 2 / RN
    r1 = N * (RB - RN) / (RB - RA)                        # in front, and behind the other way: together N on the hub
    r2 = r1 - N
    h = D_["groove_half"][0]
    loads = [fe.force(fe.cyl(v3(c, ym), [0, 1, 0], 2.5, tol=0.05), v3(q)) for c, q in ((h2, f * k), (h1, f * (1 - k)))]
    loads += [fe.force(wall(RA - 1.7, RA + 1.7, h * way, yi, yg, way), v3(NV * r1 * way)), fe.force(wall(RB - 1.7, RB + 1.7, -h * way, yi, yg, -way), v3(-NV * r2 * way))]
    # the couple at the grip is exact, so its turning effect is the knock's; what is left over sits on the folding pin
    fix = [fe.fix(fe.cyl(v3(P, ym), [0, 1, 0], 4.0, tol=0.05), "x", cyl=[v3(P, ym), [0, 1, 0]]), fe.stabilize(v3(I.g(110, 18), yi), "x"),
           flat_side(yi, P + (-9.2, 0))]
    return dict(name=name, geometry=step("bone", lambda: S.bone(1, plain=True)), material="7075-T6", fix=fix, loads=loads, h=1.6 if way > 0 else 1.7, converge=True)


def bone_stop():
    f = knock() / 2
    ym, yi = (D_["bone_in"] + D_["bone_neck_out"]) / 2, D_["bone_in"]
    h1, h2 = screw_at()[1:]
    k = float((END - h1) @ (h2 - h1)) / float((h2 - h1) @ (h2 - h1))
    s = P + turned_back(stop_point() - P)
    n = turned_back(M.N)                                   # out of the base plate, in the handle's own frame
    F = TK / 2 / D_["stop_screw_s"]
    c = s - n * -600.0
    lo, hi = s - 2.6, s + 2.6
    face = {**fe.cyl(v3(c), [0, 1, 0], 600.0, tol=0.05), **fe.box([lo[0], ym - 2.6, lo[1]], [hi[0], ym + 2.6, hi[1]], centroid=True)}
    loads = [fe.force(fe.cyl(v3(q, ym), [0, 1, 0], 2.5, tol=0.05), v3(g)) for q, g in ((h2, f * k), (h1, f * (1 - k)))] + [fe.force(face, v3(n * F))]
    fix = [fe.fix(fe.cyl(v3(P, ym), [0, 1, 0], 4.0, tol=0.05), "x", cyl=[v3(P, ym), [0, 1, 0]]), fe.stabilize(v3(I.g(110, 18), yi), "x"),
           flat_side(yi, P + (0, 9.2))]
    return dict(name="o2_bone_stop", geometry=step("bone", lambda: S.bone(1, plain=True)), material="7075-T6", fix=fix, loads=loads, h=1.6, converge=True)


def turned_back(p):
    a = math.radians(I.FOLD)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ np.asarray(p, float)


def block_case(name, on):
    """on: folded. The knock folds a lowered handle, unfolds a folded one."""
    way = -1 if on else 1
    h = D_["hub_half"]
    hold = lambda r: D_["nose_half"] + KW * (r - D_["nose_tip_r"])
    n = -NV * way * math.cos(math.atan(KW)) - DV * math.sin(math.atan(KW))      # what the bolt does to the slope
    F = n * TK / abs(cross(at(RN) - P, n))
    r0, r1 = D_["nose_tip_r"] + 0.3, D_["hub_r"] - 0.6
    a, b = at(r0, -way * hold(r0)), at(r1, -way * hold(r1))
    m = (a + b) / 2
    ext = knock() * way
    if on:
        a, b, m, F, ext, nn = *(P + turned(q - P, True) for q in (a, b, m)), turned(F, True), turned(ext, True), turned(n, True)
    else:
        nn = n
    pin = ext - F
    c, lo, hi = m - nn * 600.0, np.minimum(a, b) - 0.3, np.maximum(a, b) + 0.3
    slope = {**fe.cyl(v3(c), [0, 1, 0], 600.0, tol=0.04), **fe.box([lo[0], -h - 1, lo[1]], [hi[0], h + 1, hi[1]], centroid=True)}
    loads = [fe.force(slope, v3(F)), fe.bearing(fe.cyl(v3(P), [0, 1, 0], D_["pivot_d"] / 2, tol=0.05), v3(pin))]
    # held at the ring under each M6 head, and where the plate tips: its top edge (down), its bottom edge (folded)
    fix = []
    for y in I.M6_Y:
        o = M.face_pt(I.M6_Z, D_["base_t_screws"] - 4.0)
        fix.append(fe.fix({**fe.box([o[0] - 6, y - 5.6, o[1] - 6], [o[0] + 6, y + 5.6, o[1] + 6], centroid=True), "normal": [float(M.N[0]), 0.0, float(M.N[1])],
                           }, "xyz"))
    z = (19.5, 22.5) if not on else (-7.5, -4.0)
    e0, e1 = M.face_pt(z[0]), M.face_pt(z[1])
    fix.append(fe.fix({**fe.box([min(e0[0], e1[0]) - 0.3, -21, z[0]], [max(e0[0], e1[0]) + 0.3, 21, z[1]], centroid=True), "normal": [-float(M.N[0]), 0.0, -float(M.N[1])]}, "x", rect=[[float(M.N[0]), 0.0, float(M.N[1])], [0.0, 1.0, 0.0]]))
    return dict(name=name, geometry=step("block", S.fixed_block), material="7075-T6", fix=fix, loads=loads, h=1.8, converge=True)


def bolt_case():
    N = TK / RN
    r1 = N * (RB - RN) / (RB - RA)
    r2 = r1 - N
    h, e = D_["hub_half"], D_["rib_out"]
    hold = lambda r: D_["nose_half"] + KW * (r - D_["nose_tip_r"])
    r0, r9 = D_["nose_tip_r"] + 1.4, D_["hub_r"]
    a, b = at(r0, -hold(r0)), at(r9, -hold(r9))
    n = -NV * math.cos(math.atan(KW)) 
    c, lo, hi = (a + b) / 2 - n / np.linalg.norm(n) * 600, np.minimum(a, b) - 0.3, np.maximum(a, b) + 0.3
    nose = {**fe.cyl(v3(c), [0, 1, 0], 600.0, tol=0.2), **fe.box([lo[0], -h - 1, lo[1]], [hi[0], h + 1, hi[1]], centroid=True)}
    w = D_["bolt_half"]
    loads = [fe.force(nose, v3(NV * N))]
    for s in (1, -1):
        y0, y1 = sorted((s * (h + 0.01), s * (e + 0.05)))
        loads += [fe.force(wall(RA - 1.7, RA + 1.7, w, y0, y1, 1), v3(-NV * r1 / 2)), fe.force(wall(RB - 1.7, RB + 1.7, -w, y0, y1, -1), v3(NV * r2 / 2))]
    fix = fe.stabilize_321(v3(at(75.9, 5), e), v3(at(75.9, -5), e), v3(at(75.9, 0), -e))
    return dict(name="o2_bolt", geometry=step("bolt", S.bolt), material=C45, fix=fix, loads=loads, h=1.4, converge=True)


CASES = {"bone_down": lambda: bone_case("o2_bone_down", 1), "bone_folded": lambda: bone_case("o2_bone_folded", -1), "bone_stop": bone_stop,
         "block_down": lambda: block_case("o2_block_down", False), "block_folded": lambda: block_case("o2_block_folded", True), "bolt": bolt_case}


def main():
    W.mkdir(parents=True, exist_ok=True)
    f = HERE / "fe.json"
    if sys.argv[1:] == ["steps"]:
        return [print(step(n, m)) for n, m in (("bone", lambda: S.bone(1, plain=True)), ("block", S.fixed_block), ("bolt", S.bolt))]
    for n in sys.argv[1:] or CASES:
        try:
            r = fe.solve(CASES[n]())
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:900], flush=True)
            continue
        sy = 370.0 if n == "bolt" else 460.0
        fat = 300.0 if n == "bolt" else 338.0
        pk = float(r.peak_vm)
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n] = {"key": r["key"], "peak_vm_MPa": round(pk, 1), "u_knock": round(pk / sy, 3), "u_cocking": round(pk * TC / TK / fat, 3) if n != "bone_stop" else None,
                  "peak_at_B": [round(float(v), 1) for v in r.peak_at], "converged": bool(r.converged), "change_pct": round(float(r["change_pct"]), 1),
                  "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:300] for w in (r.warnings or [])]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, out[n], flush=True)
        print(str(r)[:1800], flush=True)


if __name__ == "__main__":
    main()
