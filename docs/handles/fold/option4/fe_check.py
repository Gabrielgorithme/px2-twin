"""HANDLE-DESIGN-4: CalculiX check of option 4's metal, both positions, two meshes each, on Winder -> fe_check.json.
400 N knock at the grip end (assumed). Left plate only: it has the stud's slot and the scoop, so it is the weaker one; half
the load. The bolt bears on the groove walls at its front end and at r 40 (its solid part), forces from balance.
  plate_down     lowered grip knocked rearward: nose pushed up, front end of the bolt on the thin upper wall
  plate_folded   folded grip knocked open: the same on the lower wall (cocking pulls this way too)
  plate_over     folded grip knocked further into the fold: spur on the stop screw, bolt free
  hub_down, hub_folded   nose on one slope of its notch, folding pin on its hole; held where the plate joins the bow
Run: python docs/handles/fold/option4/fe_check.py [names]"""
import hashlib
import inspect
import json
import math
import sys
import time

import gmsh
import numpy as np

import shapes as S
import solids as B
from shapes import I, M, P

sys.path.insert(0, str(I.ROOT))
from tools import fe  # noqa: E402

NAMES = [a for a in sys.argv[1:] if a not in ("one", "steps")]
W = I.ROOT / "scratch" / "opt4"
SHARE = 0.5
CURVED = {"high_order_optimize": 0, "second_order_linear": 1, "curvature": 18}   # curved edges made gmsh stop on the 1 mm radius of the groove: straight ones, more per round
TWO, H = "one" not in sys.argv, 2.4            # 'one': one mesh, for the choice of shapes only
N_ = np.array([-S.D[1], S.D[0]])                 # square to the bolt, up
END = np.array(I.g(S.U_END - 6, 20))             # where the knock lands
R_NOSE, R_FRONT, R_REAR = (S.TIP + 1.4 + S.R_HUB) / 2, 24.0, S.TIGHT - 5.0      # resultants of a contact that fades over 9 mm
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
cross = lambda r, q: r[0] * q[1] - r[1] * q[0]


def steps():
    """The two solids; written again only if something that shapes them changed (a new date changes the solve's key)."""
    src = lambda *fs: "".join(inspect.getsource(q) for q in fs)
    sig = {"plate": src(B.plate, B.grip_body, B.prism, B.round_edges) + S.plate().wkt + S.plate(9).wkt + S.groove().wkt + S.slot().wkt + S.scoop().wkt + S.joint(1).wkt
           + repr((S.PLATE_IN, S.PLATE_OUT, S.RIB_Y, S.EYE_Y, S.SCALE_Y, S.SCREWS, S.DOWEL_R, [(S.exponent(u), S.half_width(u), float(S.fb(u)), float(S.ff(u))) for u in range(-30, 126, 6)])),
           "mount": src(B.mount, B.prism, B.rod) + S.hub().wkt + M.base().wkt + repr(B.FOLD_STOP)}
    make = {"plate": lambda: B.plate("left", B.grip_body(), plain=True), "mount": B.mount}
    h = {k: hashlib.sha256(sig[k].encode()).hexdigest() for k in make}
    f = {k: W / f"fe_{k}_{h[k][:6]}.step" for k in make}               # a solve that is still running keeps its own file
    for k, q in f.items():
        if q.exists():
            continue
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        b = make[k]()
        gmsh.model.occ.synchronize()
        gmsh.model.occ.remove([e for e in gmsh.model.occ.getEntities(3) if e not in b], recursive=True)
        gmsh.model.occ.synchronize()
        gmsh.write(str(q))
        gmsh.finalize()
    return f


def wall(r, off, half, y0, y1):
    """Patch of a groove wall, r +- half along the bolt, off square to it."""
    c = S.at(r, off)
    big = c + N_ * math.copysign(600, off)
    lo, hi = np.min([S.at(r - half, off), S.at(r + half, off)], 0) - .3, np.max([S.at(r - half, off), S.at(r + half, off)], 0) + .3
    return {**fe.cyl([big[0], 0, big[1]], [0, 1, 0], 600.0, tol=0.06), **fe.box([lo[0], y0, lo[1]], [hi[0], y1, hi[1]], centroid=True)}


def plate_case(name, step, kind):
    y0, y1 = S.PLATE_IN, S.RIB_Y + .1
    v = END - P
    knock = unit([v[1], -v[0]]) * 400.0 * SHARE                       # rearward: folding
    if kind == "open":
        knock = -knock
    T = cross(v, knock)
    loads, fix = [], []
    c = END
    loads.append(fe.force(fe.box([c[0] - 60, S.PLATE_IN - .1, c[1] - 9], [c[0] + 60, S.SCALE_Y + .1, c[1] + 9], centroid=True), [knock[0], 0, knock[1]]))
    if kind in ("down", "open"):
        s = 1.0 if kind == "down" else -1.0                           # the hub pushes the nose up when down, down when folded
        F = abs(T) / R_NOSE
        R1 = F * (R_REAR - R_NOSE) / (R_REAR - R_FRONT)
        for r, off, half, f in ((R_FRONT, s * 4.05, 3.6, s * R1), (R_REAR, -s * 4.05, 3.6, -s * (R1 - F))):
            loads.append(fe.force(wall(r, off, half, y0, y1), [*(N_ * f)[:1], 0, (N_ * f)[1]]))
    else:
        n = turned_back(M.N)                                          # the base pushes the spur outwards, seen in the lowered handle
        k = turned_back(M.face_pt(B.FOLD_STOP[0], M.BASE_T) - P) + P
        f = -T / cross(k - P, n) * n
        big = k - n * 600
        loads.append(fe.force({**fe.cyl([big[0], 0, big[1]], [0, 1, 0], 600.0, tol=0.06),
                               **fe.box([k[0] - 2.6, S.PLATE_IN - .1, k[1] - 2.6], [k[0] + 2.6, S.PLATE_OUT + .1, k[1] + 2.6], centroid=True)}, [f[0], 0, f[1]]))
    ym = (S.PLATE_IN + S.PLATE_OUT) / 2
    fix.append(fe.fix(fe.cyl([P[0], ym, P[1]], [0, 1, 0], 4.0, tol=0.05), "x", cyl=[[P[0], ym, P[1]], [0, 1, 0]]))
    tip = I.g(S.U_END, 20)
    fix.append(fe.stabilize([tip[0], ym, tip[1]], "x"))
    faces = [fe.plane("y", y, **fe.box([P[0] + a, y - .1, P[1] - 7], [P[0] + b, y + .1, P[1] + 7])) for y in (S.PLATE_IN, S.EYE_Y) for a, b in ((-7.3, -4.5), (4.5, 7.3))]
    fix.append(fe.fix(faces, "y"))                                    # hub inside, washer and head of the pivot screw outside
    for q in S.SCREWS:                                                # wood on both sides of the plate at the screws
        x, z = I.g(*q)
        fix.append(fe.fix([fe.plane("y", S.PLATE_IN, **fe.box([x - 6, S.PLATE_IN - .1, z - 6], [x + 6, S.PLATE_IN + .1, z + 6]))], "y"))
    return dict(name=name, geometry=str(step), material="7075-T6", fix=fix, loads=loads, h=H, converge=TWO, **CURVED)


def turned_back(v):
    a = math.radians(I.FOLD)                                          # handle frame when folded -> handle frame when lowered
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ np.asarray(v, float)


def hub_case(name, step, folded):
    s = 1.0 if folded else -1.0                                       # slope that carries: upper when folded, lower when down
    w = math.radians(S.WEDGE)
    k = S.at(R_NOSE, s * (S.HALF_TIP + S.K * (R_NOSE - S.TIP)))
    n = unit(N_ * s * math.cos(w) - S.D * math.sin(w))                # into the hub
    v = END - P
    ext = unit([v[1], -v[0]]) * 400.0 * (-1 if folded else 1)
    f = abs(cross(v, ext)) / abs(cross(k - P, n)) * n
    a = -math.radians(I.FOLD if folded else 0.0)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    k, n, f, ext = P + R @ (k - P), R @ n, R @ f, R @ ext
    pin = ext - f
    big = k - n * 600
    y = S.HUB_Y
    loads = [fe.force({**fe.cyl([big[0], 0, big[1]], [0, 1, 0], 600.0, tol=0.05), **fe.box([k[0] - 2.4, -y - .1, k[1] - 2.4], [k[0] + 2.4, y + .1, k[1] + 2.4], centroid=True)}, [f[0], 0, f[1]]),
             fe.bearing(fe.cyl([P[0], 0, P[1]], [0, 1, 0], 4.0, tol=0.05), [pin[0], 0, pin[1]])]
    fix = [fe.fix(fe.cyl([M.face_pt(I.M6_Z, 4)[0], yy, M.face_pt(I.M6_Z, 4)[1]], [M.N[0], 0, M.N[1]], 3.3, tol=.05), "xyz") for yy in I.M6_Y]
    face = -np.asarray(M.N)
    fix.append(fe.fix([{**fe.box([-330, -24, -8], [-300, 24, 24], centroid=True), "normal": [face[0], 0, face[1]]}], "xyz"))
    return dict(name=name, geometry=str(step), material="7075-T6", fix=fix, loads=loads, h=H, converge=TWO, **CURVED)


def cases():
    f = steps()
    return {"plate_down": plate_case("d4_plate_down", f["plate"], "down"), "plate_folded": plate_case("d4_plate_folded", f["plate"], "open"),
            "plate_over": plate_case("d4_plate_over", f["plate"], "over"), "hub_down": hub_case("d4_hub_down", f["mount"], False),
            "hub_folded": hub_case("d4_hub_folded", f["mount"], True)}


def main():
    if "steps" in sys.argv:                           # only the solids: this part goes through the catalogue's slot.py
        return print(steps())
    f = S.HERE / "fe_check.json"
    out = json.loads(f.read_text(encoding="utf-8")) if len(NAMES) > 0 and f.exists() else {}
    for k, c in cases().items():
        if len(NAMES) > 0 and k not in NAMES:
            continue
        t = time.time()
        r = None
        for _ in range(4):
            try:
                r = fe.solve(c)
                break
            except fe.FEError as err:                             # the queue folder is briefly locked now and then
                print(k, "FEError", str(err)[:600], flush=True)
                if "Permission denied" not in str(err):
                    break
                time.sleep(10)
        if r is None:
            continue
        out[k] = {"key": r["key"], "peak_vm_MPa": round(float(r.peak_vm), 1), "u_knock_460": round(float(r.peak_vm) / 460, 3),
                  "u_cocking_23.6Nm_338": float(round(float(r.peak_vm) * 23.6 / (0.4 * np.linalg.norm(END - P)) / 338, 3)), "u_jammed_33.1Nm_460": float(round(float(r.peak_vm) * 33.1 / (0.4 * np.linalg.norm(END - P)) / 460, 3)),
                  "peak_at_B": [round(float(v), 1) for v in r.peak_at], "converged": bool(r.converged), "change_pct": round(float(r["change_pct"] or 0), 1),
                  "max_disp_mm": round(float(r["max_disp"]), 3), "meshes": 2 if TWO else 1, "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        print(k, round(time.time() - t), "s", out[k], flush=True)
        print(str(r)[:1200], flush=True)
        out = {**(json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}), k: out[k]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
