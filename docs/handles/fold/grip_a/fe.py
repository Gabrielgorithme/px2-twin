"""HANDLE-GRIP: option6's CalculiX solves again on the picked grip (Winder) -> fe.json. All of them WITHOUT the wood: glue and wood carry nothing.

The cases, contacts and supports are option6/fe.py's own; only these change:
  bones   the real new ones, whole (solid.py): option6 cut them off below the second screw
  knock   400 N on the toe's face of the butt, the farthest place from the hinge (assumed, once); half per bone; the pins' forces from loads.py with that lever
New cases:
  grip_left, grip_right   one bone held at its two pins and its top, 200 N square to the grip at the toe: the bending of the grip at its worst angle
  side_*_right            150 N sideways on the right bone
  half_left, half_right   the bow body's halves (new outside, metal front): the bow piece's M6 pull and its push on the rear face
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/fe.py [case ...] [--fine] [--mesh]
"""
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

import grip_a as A                                                 # first: it puts the new outline and screws into links.py
import grip_p as P
from grip_a import D, L

import bodies as S
import loads as Q
from tools import fe

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("fe6", HERE.parent / "option6" / "fe.py")
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
SOL = Path(P.OUT) / "solids"
F.W = W = Path(P.OUT) / "fe"
W.mkdir(parents=True, exist_ok=True)
FINE, v3 = F.FINE, F.v3
b0, b1 = np.array(A.BUTT)
BN = A._bn[0] * A.I.AX + A._bn[1] * A.I.NRM                        # out of the butt, side view
Q.END = np.array([-284.2, -162.7])                                # where the toe load lands (middle of the loaded faces, read from the mesh): u 125, v 45
SIDE = {"left": "left"}


def bone_file():
    return SOL / f"fe_{SIDE['left']}.brep"


def bone_part():
    b = [e for e in S.occ.importShapes(str(bone_file())) if e[0] == 3]
    assert len(b) == 1
    return b


def step(name, make, n):
    """written once per bone and hinge: the bytes are part of the solve's cache key"""
    src = hashlib.sha256((b"" if name.startswith(("body", "bow")) else bone_file().read_bytes()) + json.dumps(D, sort_keys=True).encode()).hexdigest()[:12]
    f = W / f"{name}_{src}.brep"
    if not f.exists():
        S.begin(name)
        b = make()
        S.occ.remove([e for e in S.occ.getEntities(3) if e not in b], recursive=True)
        S.occ.synchronize()
        assert len(b) == n, (name, len(b))
        gmsh.write(str(f))
        gmsh.finalize()
    return {"brep": str(f)}


def toe():
    """the butt's front third on body 0"""
    lo, hi = Q.END - [11, 11], Q.END + [11, 11]
    return {**fe.box([lo[0], 0, lo[1]], [hi[0], 40, hi[1]], centroid=True), "normal": v3(BN), "body": 0}


def end_load(f):
    return [fe.force(toe(), v3(f))]


F.bone_part, F.step, F.end_load = bone_part, step, end_load
YI, YO, YM = F.YI, F.YB, F.YM


def side_bodies(folded):
    """option6's, with all three spacers"""
    def make():
        sp = lambda c: S.cut(S.cyl(c, D["spacer_d"], 0, YI + 0.5), S.cyl(c, D["screw_d"], -1, YI + 2))
        q = F.alone("side", bone=lambda: S.fuse(bone_part(), *[sp(c) for c in L.screw_at()]), link=lambda: S.long_link(True), short=lambda: S.both(S.short_link(True), F.half_space(0, 60)))
        pins = [S.cyl(c, F.P8, 0, h) for c, h in ((F.A, 9.0), (F.A0, 9.0), (F.B, F.YO), (F.B0, F.YO))]
        if folded:
            S.occ.rotate(q[1] + pins[3], F.B[0], 0, F.B[1], 0, 1, 0, -math.radians(L.REL))
            S.occ.rotate(q[2] + pins[1], F.A[0], 0, F.A[1], 0, 1, 0, -F.REL_A)
        return sum(q, []) + sum(pins, [])
    return make


F.side_bodies = side_bodies


def tidy(c, h):
    """the grip's own places: neck step, hollow corners, screw 2, the lever pocket; and the mesher's settings for the new solid"""
    uvs = [(32, 12), (38, 12), (38, 27), (56, 12), (56, 25), (70, 12), (70, 23)]
    c["refine"] = c.get("refine", []) + [{"at": v3(A.I.g(*q), 7.0), "r": 6.0, "h": h} for q in uvs]
    c.update(high_order_optimize=0, straighten_bad=True)
    return c


def grip_case(n, z=1.0):
    ax = L.unit(Q.END - np.array(L.screw_at()[0]))
    sq = 200.0 * np.array([-ax[1], ax[0]])
    top = [fe.fix({**fe.box([-326, YI - 0.1, L.TOP_Z - 0.05], [-291, YO + 0.1, L.TOP_Z + 0.05])}, "z")]
    c = dict(name=f"gripa_{n}", geometry=step(n, bone_part, 1), material="7075-T6", fix=[fe.fix(F.hole(q, F.P8, 0, YM), "xyz") for q in (F.A, F.B)] + top, loads=end_load(sq), h=2.4 * z, curvature=8, converge=False)
    return tidy(c, 1.0 * z)


def today_case(z=1.0):
    """option 6's own left bone, held and loaded the same way at the end of its grip: only to compare how far the end moves"""
    c = grip_case("left", z)
    g = np.array([A.I.g(121.0, v) for v in (4.0, 36.0)])
    lo, hi = g.min(0) - 5, g.max(0) + 5
    c.update(name="gripa_today", geometry={"brep": A.OLD + "bone left.brep"}, loads=[fe.force({**fe.box([lo[0], 0, lo[1]], [hi[0], 40, hi[1]], centroid=True), "normal": v3(A.I.AX), "body": 0}, c["loads"][0]["F"] if "F" in c["loads"][0] else c["loads"][0]["force"])])
    return c


M4 = ((-279.29, 12.95), (-272.63, 4.45), (-304.94, -0.15), (-290.31, -13.25))


def half_case(n, z=1.0):
    """The outer M6 of the bow piece pulls in its thread, the bow piece's plate presses the rear face's top; held at the four M4 cross bolts. Forces: option6's
    bow_folded_turn (its worst), times the new knock's foot moment over the old one."""
    old = json.loads((HERE.parent / "option6" / "fe.json").read_text(encoding="utf-8"))["bow_folded_turn"]["reactions_N"]
    k = FOOT / 45.0
    s = 1 if n == "left" else -1
    pull, press = np.array(old["FIX2"]) * [-k, 0, -k], np.array(old["FIX3"]) * [-k, 0, -k] * 13 / 23.5      # the half's share of the pressed width
    fn = np.array(A.I.FACE_N)
    c0 = np.array([-299.85, 11.7])
    lo, hi = sorted((s * 10.4, s * 23.6))
    rear = {**fe.box([-330, lo, 17.5], [-280, hi, 23.1], centroid=True), "normal": v3(fn)}
    f = SOL / f"fe_body_{n}.brep"
    return dict(name=f"gripa_half_{n}", geometry={"brep": str(f)}, material="7075-T6", fix=[fe.fix(fe.cyl(v3(q), [0, 1, 0], 1.65 if n == "left" else 3.75, tol=0.08), "xyz") for q in M4],      # left the threads, right the heads' seats
                loads=[fe.force(fe.cyl(v3(c0, s * 15.0), v3(fn), 2.6, tol=0.08), pull.tolist()), fe.force(rear, press.tolist())], h=2.4 * z, curvature=10, high_order_optimize=0, straighten_bad=True, converge=False,
                refine=[{"at": [-291.0, s * 15.0, 8.0], "r": 5.0, "h": 0.9 * z}, {"at": [-279.3, s * 13.0, 13.0], "r": 4.0, "h": 0.9 * z}, {"at": [-304.9, s * 13.0, 0.0], "r": 4.0, "h": 0.9 * z}])


def worst(group, f):
    T = Q.table()
    k = max((q for q in T if q.startswith(group)), key=lambda q: f(T[q]))
    return k, float(f(T[k]))


FOOT = worst("knock folded", lambda r: abs(Q.foot(r)))[1]
DEG = {n: int(worst(g, f)[0].split()[-1]) for n, (g, f) in dict(tongue=("knock down", lambda r: r["tongue"]), lock=("knock folded", lambda r: abs(r["key"])), arm=("knock folded", lambda r: np.linalg.norm(r["A"]))).items()}


def scaled(case, z):
    return tidy(case, 1.1 * z)


def arm_case(z):
    c = F.grip_case("gripa_arm_folded", DEG["arm"], 0.6 * z)
    c["fix"] = [q for q in c["fix"] if "-104" not in json.dumps(q)]      # that flat is gone with the whole bone; the free turn is stopped at one node of the butt
    return c | {"fix": c["fix"] + [fe.stabilize(v3(Q.END, 7.0), "x", body=0)]}


CASES = {"grip_today": lambda z: today_case(z), "grip_left": lambda z: on("left", grip_case, "left", z), "grip_right": lambda z: on("right", grip_case, "right", z),
         "half_left": lambda z: half_case("left", z), "half_right": lambda z: half_case("right", z),
         "side_down": lambda z: scaled(on("left", F.side_case, "gripa_side_down", False, z), z), "side_folded": lambda z: scaled(on("left", F.side_case, "gripa_side_folded", True, z), z),
         "side_down_right": lambda z: scaled(on("right", F.side_case, "gripa_side_down_right", False, z), z),
         "tongue_down": lambda z: scaled(F.down_case("gripa_tongue_down", DEG["tongue"], 0.6 * z), z), "lock_folded": lambda z: scaled(F.grip_case("gripa_lock_folded", DEG["lock"], 0.55 * z), z), "arm_folded": lambda z: scaled(arm_case(z), z),
         "body_down": lambda z: body_down(z),
         "bow_folded_turn": lambda z: bow(z)}
PART = {"grip": ("bone",), "half": ("body half",), "tongue": F.PART["tongue"], "lock": F.PART["lock"], "arm": F.PART["arm"], "side": F.PART["side"], "body": F.PART["body"], "bow": F.PART["bow"]}


def on(side, f, *a):
    SIDE["left"] = side
    try:
        return f(*a)
    finally:
        SIDE["left"] = "left"


def body_down(z):
    k = worst("knock down", lambda r: r["tongue"])[0]
    keep, F.Q.cases = F.Q.cases, lambda: {"knock down 195": all_cases[k]}
    all_cases = keep()
    try:
        c = F.body_case("gripa_body_down", 0.6 * z)
    finally:
        F.Q.cases = keep
    return c


def bow(z):
    return F.bow_case("gripa_bow_folded_turn", worst("knock folded", lambda r: -Q.foot(r))[0], 0.8 * z, True)


def main():
    f, fine = HERE / "fe.json", "--fine" in sys.argv
    print("toe", Q.END.round(1), "foot moment", round(FOOT, 1), "worst directions", DEG, flush=True)
    for n in sorted([a for a in sys.argv[1:] if not a.startswith("--")] or CASES, key=lambda k: k.startswith(("lock", "arm", "tongue"))):
        heavy = n.startswith(("lock", "arm", "tongue"))
        if heavy:                                                  # the linear ones: the queue's own guess from the size of the job is good
            F.declare(3300.0 if fine else 1500.0, 9.0 if fine else 6.5)
        try:
            c = CASES[n](FINE if fine else 1.0) | {"high_order_optimize": 0, "straighten_bad": True}      # gmsh's own optimiser ends the process on some of these solids
            if "--mesh" in sys.argv:
                from tools.fe import mesh
                from tools.fe.case import normalise
                q = normalise(c)
                m, _ = mesh.build_mesh(q, q["h"], q["refine"])
                i = mesh.faces_or_fail(m, toe(), "toe") if not n.startswith(("half", "body", "bow")) else []
                print(n, "nodes", len(m.nodes), "toe load at", np.average(m.bf_centroid[i], axis=0, weights=m.bf_area[i]).round(1) if len(i) else "-", flush=True)
                continue
            r = fe.solve(c, timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + ("_fine" if fine else "")
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()},
                  "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": F.peaks(r, PART[n.split("_")[0]])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
