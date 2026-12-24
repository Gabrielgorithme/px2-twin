"""HANDLE-DESIGN-2: CalculiX solves of the metal, both positions, two meshes each, on Winder. Writes fe.json.

Load: the 400 N knock at the grip end (assumed, once, no yield) = 55.4 N m at the folding pin. Cocking (21.5 N m, plus 2.1 for
the bow's weight = 23.6) runs the same way through the same parts as the folded knock, so its stresses are that solve x 23.6 / 55.4.
  lock_down      left bone with half the bolt, contact without friction, half the knock at the grip end, folding way
  lock_folded    same, unfolding way: the bolt presses the lower groove wall
  bone_stop      over-folding knock: the tail on its stop screw in the base plate
  block_down     hub and base plate: bolt on the lower slope of the "down" notch, plate held at its screw seats and top edge
  block_folded   the same with the "folded" notch, plate held at its screw seats and pressed on a block of the bow by contact
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/fe.py [case ...]
"""
import hashlib
import json
import math
import sys

import gmsh
import numpy as np

import solids as S
from shapely.geometry import Polygon

from shape import D_, HERE, I, KW, M, NV, P, DV, at, bow_line, screw_at, strip, stop_point  # noqa: F401
from tools import fe

W = I.CACHE / "opt2"
OVER, KC = 0.004, 2.0e5                                  # the bolt starts 0.004 mm into the wall, or it floats off before it touches; contact stiffness, MPa/mm
RN = (D_["nose_tip_r"] + 1.4 + D_["hub_r"]) / 2           # middle of the slope on the hub
END = np.array(I.g(I.U_END, 21))
TK = 400.0 * float(np.linalg.norm(END - P))
TC = 23.6e3
cross = lambda r, q: r[0] * q[1] - r[1] * q[0]
v3 = lambda p, y=0.0: [float(p[0]), float(y), float(p[1])]


def knock():
    """400 N at the grip end, square to the line from the folding pin, folding way (rearward and up)."""
    v = END - P
    return 400.0 * np.array([v[1], -v[0]]) / np.linalg.norm(v)


def turned(p, on):
    a = -math.radians(I.FOLD if on else 0.0)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ np.asarray(p, float)


def step(name, make, n=1):
    """STEP written once per shape: its bytes are part of the solve's cache key."""
    src = hashlib.sha256((repr(D_) + (HERE / "shape.py").read_text(encoding="utf-8") + (HERE / "solids.py").read_text(encoding="utf-8") + name).encode()).hexdigest()
    f, tag = W / f"fe_{name}.step", W / f"fe_{name}.sha"
    if f.exists() and tag.exists() and tag.read_text() == src:
        return str(f)
    S.begin(name)
    b = make()
    S.occ.remove([e for e in S.occ.getEntities(3) if e not in b], recursive=True)
    S.occ.synchronize()
    assert len(b) == n, name
    gmsh.write(str(f))
    gmsh.finalize()
    tag.write_text(src)
    return str(f)


def wall(r0, r1, off, y0, y1, side, turn=False):
    """The straight wall off mm beside the bolt's middle, between r0 and r1, as part of a 20 m cylinder (at 600 mm its ends, 12 mm from the
    middle, were 0.12 mm off and dropped out: the contact stopped at r 15.7 and that false edge set the peak)."""
    a, b = at(r0, off), at(r1, off)
    n = NV * side
    if turn:
        a, b, n = P + turned(a - P, True), P + turned(b - P, True), turned(n, True)
    c, lo, hi = (a + b) / 2 - n * 2.0e4, np.minimum(a, b) - 0.4, np.maximum(a, b) + 0.4
    return {**fe.cyl(v3(c), [0, 1, 0], 2.0e4, tol=0.05), **fe.box([lo[0], y0, lo[1]], [hi[0], y1, hi[1]], centroid=True)}


def flat_side(yi, near_pin):
    """Sideways hold on the bone's inner face, clear of the pin's bore (its nodes are turned to cylindrical directions)."""
    sel = [fe.plane("y", yi, **fe.box([c[0] - k, yi - 0.1, c[1] - k], [c[0] + k, yi + 0.1, c[1] + k])) for c, k in ((near_pin, 3.6), *((q, 7) for q in screw_at()))]
    return fe.fix(sel, "y")


def pair(way):
    """Left bone and the left half of the bolt, the bolt already touching the groove wall it is pressed on."""
    occ = S.occ
    b = S.bone(1, seam=True)                               # R3 along the seam to the outer wood too, 40 mm from the lock: without it the mesher stops there
    k = S.both(S.bolt(), S.plate(strip(5, D_["rib_to_r"] - 0.2, 9), 0, 40))      # its tail carries nothing
    o = NV * way * (D_["groove_half"][0] - D_["rib_front_half"] + OVER)
    occ.translate(k, o[0], 0, o[1])
    return b + k


def pair_case(name, way, size=0.65, stiff=1.0):
    """The lock under the knock, by contact. way +1: knock folds the lowered handle, the hub presses the bolt up against the upper
    groove wall; -1: it unfolds the folded one (drawn in the lowered pose), bolt on the lower wall."""
    f = knock() * way / 2
    ym, yi, yo, h = (D_["bone_in"] + D_["bone_neck_out"]) / 2, D_["bone_in"], D_["groove_front_out"], D_["groove_half"][0]
    h1, h2 = screw_at()[1:]
    k = float((END - h1) @ (h2 - h1)) / float((h2 - h1) @ (h2 - h1))
    hold = lambda r: D_["nose_half"] + KW * (r - D_["nose_tip_r"])
    sh = NV * way * (h - D_["rib_front_half"] + OVER)
    # the hub's slope on the lower (down) or upper (folded) side of the nose
    r0, r1 = D_["nose_tip_r"] + 1.4, D_["hub_r"]
    n = NV * way * math.cos(math.atan(KW)) + DV * math.sin(math.atan(KW))       # what the hub does to the bolt
    F = n * TK / 2 / abs(cross(at((r0 + r1) / 2) - P, n))
    a, b = at(D_["nose_tip_r"], -way * hold(D_["nose_tip_r"])) + sh, at(D_["slope_end_r"], -way * hold(D_["slope_end_r"])) + sh
    c, lo, hi = (a + b) / 2 + n * 600.0, np.minimum(at(r0, -way * hold(r0)), at(r1, -way * hold(r1))) + sh, np.maximum(at(r0, -way * hold(r0)), at(r1, -way * hold(r1))) + sh
    nose = {**fe.cyl(v3(c), [0, 1, 0], 600.0, tol=0.05), **fe.box([lo[0] - 0.3, -0.1, lo[1] - 0.3], [hi[0] + 0.3, 6.3, hi[1] + 0.3], centroid=True), "body": 1}
    loads = [fe.force(fe.cyl(v3(c_, ym), [0, 1, 0], 2.5, tol=0.05, body=0), v3(q)) for c_, q in ((h2, f * k), (h1, f * (1 - k)))] + [fe.force(nose, v3(F))]

    def face(off, side, body, y1, move):
        s = wall(D_["rib_from_r"], 35.5, off, yi - 0.02, y1, side)
        c = np.array(s["cyl"][0]) + v3(move)
        out = (1 if body == 1 else -1) * side * NV             # the rounds at the ribs' ends and edges touch too: everything within 60 degrees of the wall
        return {**s, "cyl": [c.tolist(), *s["cyl"][1:]], "tol": 1.5, "normal": v3(out), "body": body}
    con = [fe.contact(face(way * D_["rib_front_half"], way, 1, yo, sh), face(way * h, way, 0, yo, (0, 0)), mu=0.0, k=KC * stiff)]
    end = fe.plane("y", 0.0, body=1)
    tail = {**fe.box(v3(at(D_["rib_to_r"], 0) - 6, -0.1), v3(at(D_["rib_to_r"], 0) + 6, 12), centroid=True), "normal": v3(DV), "body": 1}
    fix = [fe.fix(fe.cyl(v3(P, ym), [0, 1, 0], 4.0, tol=0.05, body=0), "x", cyl=[v3(P, ym), [0, 1, 0]]), fe.stabilize(v3(I.g(110, 18), yi), "x", body=0),
           flat_side(yi, P + (-9.2, 0)), fe.fix(end, "y"), fe.fix(tail, "x", rect=[v3(DV), [0.0, 1.0, 0.0]])]
    return dict(name=name, geometry=step(f"pair{way}_over", lambda: pair(way), 2), material=["7075-T6", "7075-T6"], fix=fix, loads=loads, contacts=con, first_inc=1.0, h=2.4, curvature=6,
                refine=[{"at": v3(at(r, way * h), 7.7), "r": 3.5, "h": size} for r in (11.0, 13.5, 16.5, 19.5)] + [{"at": v3(at(r, 0), 7.7), "r": 5.0, "h": 1.2} for r in (27, 34)], converge=False)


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


def block_on_bow():
    """Base and hub, and the piece of the bow they sit on."""
    q = np.array(bow_line().exterior.coords)                # its flat face, corner to corner
    a, b = (q[np.argmin(np.linalg.norm(q - c, axis=1))] for c in ((-320.08, -9.99), (-306.25, 22.24)))
    return S.fixed_block() + S.plate(Polygon([a, b, b - M.N * 14, a - M.N * 14]), -20.5, 20.5)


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
    if on:                                                # pressed on the bow: contact with the whole face, not a held strip whose end gives a false peak
        n3 = [float(M.N[0]), 0.0, float(M.N[1])]
        face = lambda body, s: {**fe.box([-326, -21, -11], [-305, 21, 4], centroid=True), "normal": [s * q for q in n3], "body": body}
        fix = [{**q, "on": {**q["on"], "body": 0}} for q in fix] + [fe.fix({**fe.box([-316, -21, -20], [-285, 21, 20], centroid=True), "normal": [-q for q in n3], "body": 1}, "xyz")]
        for q in loads:
            q["on"]["body"] = 0
        return dict(name=name, geometry=step("block_on_flat", block_on_bow, 2), material=["7075-T6", "7075-T6"], fix=fix, loads=loads, h=2.6, curvature=8, first_inc=1.0,
                    contacts=[fe.contact(face(0, -1), face(1, 1), mu=0.0, k=KC)], refine=[{"at": [-319.5, y, -8.5], "r": 3.0, "h": 0.9} for y in (-5, 0, 5)], converge=True)
    z = (19.5, 22.5)
    e0, e1 = M.face_pt(z[0]), M.face_pt(z[1])
    fix.append(fe.fix({**fe.box([min(e0[0], e1[0]) - 0.3, -21, z[0]], [max(e0[0], e1[0]) + 0.3, 21, z[1]], centroid=True), "normal": [-float(M.N[0]), 0.0, -float(M.N[1])]}, "x", rect=[[float(M.N[0]), 0.0, float(M.N[1])], [0.0, 1.0, 0.0]]))
    return dict(name=name, geometry=step("block", S.fixed_block), material="7075-T6", fix=fix, loads=loads, h=1.8, converge=True)


CASES = {"lock_down": lambda: pair_case("o2_lock4_down", 1), "lock_folded": lambda: pair_case("o2_lock3_folded", -1), "bone_stop": bone_stop,
         "lock_down_fine": lambda: pair_case("o2_lock4_down_fine", 1, 0.45), "lock_folded_fine": lambda: pair_case("o2_lock3_folded_fine", -1, 0.45),
         "lock_down_stiff": lambda: pair_case("o2_lock4_down_stiff", 1, 0.65, 3.0),
         "block_down": lambda: block_case("o2_block_down", False), "block_folded": lambda: block_case("o2_block_bow_folded", True)}


def short_lane(secs, gb):
    """Tell Winder's queue how long these contact solves take, so that they run beside a long solve and not behind it."""
    from tools.fe import api
    run = api.ccx.run_ccx
    api.ccx.run_ccx = lambda inp, where, timeout_s, hint=None: run(inp, where, timeout_s, hint={**(hint or {}), "expect_s": secs, "peak_gb": gb})


def main():
    if sys.argv[1:2] == ["--short"]:
        short_lane(280.0, 4.0)
        del sys.argv[1]
    W.mkdir(parents=True, exist_ok=True)
    f = HERE / "fe.json"
    if sys.argv[1:] == ["steps"]:
        return [print(step(n, m)) for n, m in (("bone", lambda: S.bone(1, plain=True)), ("block", S.fixed_block), ("bolt", S.bolt))]
    for n in sys.argv[1:] or CASES:
        try:
            r = fe.solve(CASES[n](), timeout_s=900.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:900], flush=True)
            continue
        sy, fat = 460.0, 338.0
        pk = float(r.peak_vm)
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n] = {"key": r["key"], "peak_vm_MPa": round(pk, 1), "u_knock": round(pk / sy, 3), "u_cocking": round(pk * TC / TK / fat, 3) if n != "bone_stop" else None,
                  "peak_at_B": [round(float(v), 1) for v in r.peak_at], "converged": bool(r.converged), "change_pct": None if r.get("change_pct") is None else round(float(r["change_pct"]), 1),
                  "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:300] for w in (r.warnings or [])]}
        if n.startswith("lock"):                          # two bodies, two limits: the largest of each
            q = r.fields()
            X, vm, body = q["nodes"], q["vm"], np.asarray(q["body"])
            out[n]["parts"] = {}
            for i, (part, s1, s2) in enumerate((("bone", 460.0, 338.0), ("bolt", 460.0, 338.0))):
                nd = np.unique(q["tets"][body == i])
                t = nd[np.argsort(-vm[nd])[:400]]
                far = [t[0]]
                for j in t:
                    if all(np.linalg.norm(X[j] - X[m]) > 2.0 for m in far) and len(far) < 5:
                        far.append(j)
                out[n]["parts"][part] = {"u_knock": round(float(vm[t[0]]) / s1, 3), "u_cocking": round(float(vm[t[0]]) * TC / TK / s2, 3),
                                         "highest_MPa_at_r_off_y": [[round(float(vm[j]), 0), *(round(float(z), 1) for z in ((X[j][[0, 2]] - P) @ DV, (X[j][[0, 2]] - P) @ NV, X[j][1]))] for j in far]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, out[n], flush=True)
        print(str(r)[:1800], flush=True)


if __name__ == "__main__":
    main()
