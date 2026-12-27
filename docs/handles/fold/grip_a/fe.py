"""HANDLE-GRIP: option6's CalculiX solves again on the picked grip with the handle 21 mm higher (Winder) -> fe.json. All of them WITHOUT the wood: glue and wood carry nothing.
Coordinates: the handle's own frame; the real place on the bow is 21 mm higher.

The cases, contacts and supports are option6/fe.py's own; only these change:
  bones   the real new ones, whole (solid.py, then up.py): option6 cut them off below the second screw
  knock   400 N on the toe's face of the butt, the farthest place from the hinge (assumed, once); half per bone; the pins' forces from loads.py with that lever
  bow     the new bow piece; its pressed edges are the new plate's; body: the shorter HandleMiddle, held at the M4 it still has
New cases:
  grip_left, grip_right   one bone held at its two pins and its top, 200 N square to the grip at the toe: the bending of the grip at its worst angle
  side_*_right            150 N sideways on the right bone
  half_left, half_right, middle_m6   the bow body's three parts under the bow piece's M6 pull and its push on the rear face (after the bow cases: takes their reactions)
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
LIFT = A.I.LIFT
Q.ROOT = L.M.face_pt(-LIFT / 2 + 0.5, 9.0)                        # middle of the ears' foot on the shorter plate
Q.END = np.array([-284.2, -162.7])                                # where the toe load lands (middle of the loaded faces, read from the mesh): u 125, v 45
SIDE = {"left": "left"}


def bone_file():
    return SOL / f"up_bone_{SIDE['left']}.brep"


def bone_part():
    b = [e for e in S.occ.importShapes(str(bone_file())) if e[0] == 3]
    assert len(b) == 1
    return b


def step(name, make, n):
    """written once per bone and hinge: the bytes are part of the solve's cache key"""
    src = hashlib.sha256(((SOL / "up_middle.brep").read_bytes() if name == "body" else b"" if name.startswith("bow") else bone_file().read_bytes()) + json.dumps(D, sort_keys=True).encode()).hexdigest()[:12]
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
    c["refine"] = c.get("refine", []) + [{"at": v3(A.I.g(*q), 7.0), "r": 6.0, "h": h} for q in uvs] + [{"at": [-291.3, 7.4, -28.1], "r": 2.0, "h": 0.35 * h}]      # last: where the plates' pocket meets the end of the second bar's slot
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


M4 = ((-279.29, 12.95 - LIFT), (-272.63, 4.45 - LIFT))              # the two cross screws that stay
UPRIGHT = {"left": [(x, 13.5) for x in (-262.68, -292.68)], "right": [(x, -13.6) for x in (-262.68, -292.68)], "middle": [(x, y) for x in (-269.44, -284.44) for y in (-4.55, 4.45)]}      # M4 up into the riser


def held(n):
    """by the screws only: the threads of the upright M4 and the cross M4 (the push of the riser and the side plates left out, careful side)"""
    r = {"left": 1.65, "right": 3.75, "middle": 2.05}[n]             # left the threads, right the heads' seats, middle the clear holes
    return [fe.fix(fe.cyl([x, y, 0], [0, 0, 1], 1.65, tol=0.08), "xyz") for x, y in UPRIGHT[n]] + [fe.fix(fe.cyl(v3(q), [0, 1, 0], r, tol=0.08), "xyz") for q in M4]


C0 = np.array(L.M.face_pt(A.I.M6_Z))                               # M6 axis on the bow's rear face
FN = np.array(A.I.FACE_N)
BOWS = ("bow_folded_turn", "bow_folded_back", "bow_down", "bow_down_back")


def m6_case(n, z=1.0):
    """A part of the bow body: the bow piece's M6 pulls in its thread, the bow piece's plate presses the rear face at one edge. Forces: the hardest of the bow cases."""
    o = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    k, half = ("FIX1", "FIX2")[n != "middle"], n != "middle"
    pull = {b: -np.array(o[b]["reactions_N"][k]) * [1, 0, 1] * (1 if half else 2) for b in BOWS if b in o}      # the bow model is half: half the middle screw
    b = max(pull, key=lambda q: np.linalg.norm(pull[q]))
    press = -np.array(o[b]["reactions_N"]["FIX3"]) * [1, 0, 1] * (13 / 23.5 if half else 15 / 23.5)      # its share of the pressed width
    y, w = {"left": (15.0, (10.4, 23.6)), "right": (-15.1, (-23.6, -10.4)), "middle": (-0.05, (-7.6, 7.6))}[n]
    lo, hi = edge(b)
    rear = {**fe.box([L.M.face_pt(lo - 1.5)[0] - 0.8, w[0], lo - 1.5], [L.M.face_pt(hi + 1.5)[0] + 0.8, w[1], hi + 1.5], centroid=True), "normal": v3(FN)}
    into = C0 - FN * 4
    return dict(name=f"gripa_m6_{n}", geometry={"brep": str(SOL / ("up_middle.brep" if n == "middle" else f"up_half_{n}.brep"))}, material="7075-T6", fix=held(n),
                loads=[fe.force(fe.cyl(v3(C0, y), v3(FN), 2.6, tol=0.08), pull[b].tolist()), fe.force(rear, press.tolist())], h=2.4 * z, curvature=10, high_order_optimize=0, straighten_bad=True, converge=False,
                refine=[{"at": v3(into, y), "r": 5.0, "h": 0.9 * z}] + [{"at": [x, yy, 1.0], "r": 3.5, "h": 0.8 * z} for x, yy in UPRIGHT[n]] + [{"at": v3(q, y), "r": 4.0, "h": 0.9 * z} for q in M4])


def worst(group, f):
    T = Q.table()
    k = max((q for q in T if q.startswith(group)), key=lambda q: f(T[q]))
    return k, float(f(T[k]))


FOOT = worst("knock folded", lambda r: abs(Q.foot(r)))[1]
DEG = {n: int(worst(g, f)[0].split()[-1]) for n, (g, f) in dict(tongue=("knock down", lambda r: r["tongue"]), lock=("knock folded", lambda r: abs(r["key"])), arm=("knock folded", lambda r: np.linalg.norm(r["A"]))).items()}


def scaled(case, z):
    return tidy(case, 1.1 * z)


def side(case, z):
    """the raised bones have more small faces: coarser away from the refined places, to stay under Winder's 250 000 nodes"""
    return scaled(case, z) | {"h": 3.2 * z, "curvature": 6}


def light(case, z):
    """contact cases of the folded handle: the grip below the joint coarser (its bending is grip_left/right's), the pins, lock and pocket as fine as before"""
    c = scaled(case, z)
    own = len(case.get("refine", []))
    c["refine"] = c["refine"][:own] + [r | {"h": 2.2 * r["h"]} if r["at"][2] < -60 else r for r in c["refine"][own:]]
    return c | {"h": 3.6 * z, "curvature": 5}


LOCK_SPOTS = ((12.8, -3.5, 4.9, 1.4), (12.8, -3.5, 8.3, 1.0), (9.7, 3.1, 10.3, 1.0))      # u, t from pin B, y, radius: where key and slot, key and long link press on each other (contact pressure of 1b279bf5484e9d66)


def lock_case(z):
    """the grip coarse, the touching places fine: 0.25 mm there (0.18 with --fine), or the key's round corner is a polygon that touches at one node"""
    c = light(F.grip_case("gripa_lock_folded", DEG["lock"], 0.6 * z ** 0.5), 1.5)
    c["refine"] += [{"at": v3(L.loc(u, t), y), "r": r, "h": 0.25 * z} for u, t, y, r in LOCK_SPOTS] + [{"at": v3(L.loc(15.5, t), 4.3), "r": 0.9, "h": 0.18 * z} for t in (1.5, 0.3)]      # last: the R0.75 at the foot of the key's first bar
    c["fix"][-1] = fe.fix(fe.point(v3(L.loc(L.UP - D["travel"] / 2, 0.0), 2.0), body=2), "x")      # the springs: one node. option 6 held the key's whole front face, and that face alone stopped the handle from turning about B0
    c["fix"].append(fe.stabilize(v3(Q.END, 7.0), "x", body=0))     # in balance to a few N, but free to turn: 2 to 3 degrees, which bent the key's rod and moved every peak with the mesh. Stopped at one node of the butt, as in arm_case
    pads = [np.mean(q["box"], 0).tolist() for q in c["fix"][1]["on"]]      # the link's three small flats held sideways: the coarse mesh left no whole face on one
    c["refine"] += [{"at": q, "r": 2.5, "h": 1.5} for q in pads]
    return c


def arm_case(z):
    c = F.grip_case("gripa_arm_folded", DEG["arm"], 0.6 * z)
    c["fix"] = [q for q in c["fix"] if "-104" not in json.dumps(q)]      # that flat is gone with the whole bone; the free turn is stopped at one node of the butt
    return c | {"fix": c["fix"] + [fe.stabilize(v3(Q.END, 7.0), "x", body=0)]}


def tongue_case(z):
    """down, real contact. The short link turns free on pin A0: option 6 held its mirror plane in y up to the bore's edge, where y is the bore's tangent, and that
    clamped the link (5230 N mm, 754 N on the lip instead of 863). --fine: the lip, the bar's four corners and the pressed spot (0.25, 0.18 mm) finer, the rest as it was"""
    c = scaled(F.down_case("gripa_tongue_down", DEG["tongue"], 0.6), 1.0)
    pin, mid = c["fix"][1], c["fix"][3]
    assert pin["on"]["body"] == mid["on"]["body"] == 2 and "cyl" in pin and "plane" in mid["on"]
    bore, flat = pin["on"], mid["on"]
    mid["on"] = fe.nodes(flat, out=[bore])
    c["fix"].append(fe.fix(fe.nodes(flat, bore), "z", cyl=pin["cyl"]))
    if z < 1:
        c["refine"] = [r | {"h": z * r["h"]} if i < 6 else r | {"h": 1.6 * r["h"]} if r["at"][2] < -60 else r for i, r in enumerate(c["refine"])]
        c["h"] *= 1.15
    c["refine"] += [{"at": v3(L.loc(23.6, 13.2), y), "r": 1.2, "h": 0.25 * z} for y in (4.8, 5.8, 6.6)]      # where bar and slot press on each other: the peak lies 0.3 to 0.4 mm under the surface; 0.66 and 0.48 mm there gave 271 and 338 MPa
    c["refine"] += [{"at": [-305.26, 4.05, -26.29], "r": 1.0, "h": 0.3 * z}]      # the bar's R1.5 beside its nose's R1.3: a thin crescent the mesher needs small elements for
    return c


def tongue_spot(z):
    """third mesh of the pressed spot alone, 0.125 mm where the 0.18 mm mesh has its peaks (key and bones), the rest as the first mesh"""
    c = tongue_case(1.0)
    c["refine"].append({"at": v3(L.loc(23.6, 13.1), 5.8), "r": 0.8, "h": 0.125 * z})
    return c | {"name": "gripa_tongue_down_spot"}


def tongue_spot4(z):
    """fourth mesh of the same spot, 0.085 mm: on the third the key was 7 % and the bones 12 % above the second"""
    c = tongue_case(1.0)
    c["refine"].append({"at": v3(L.loc(23.5, 13.2), 5.2), "r": 0.8, "h": 0.085 * z})
    return c | {"name": "gripa_tongue_down_spot4"}


CASES = {"grip_today": lambda z: today_case(z), "grip_left": lambda z: on("left", grip_case, "left", z), "grip_right": lambda z: on("right", grip_case, "right", z),
         **{b: lambda z, b=b: bow(b, z) for b in BOWS}, "half_left": lambda z: m6_case("left", z), "half_right": lambda z: m6_case("right", z), "middle_m6": lambda z: m6_case("middle", z),
         "side_down": lambda z: side(on("left", F.side_case, "gripa_side_down", False, z), z), "side_folded": lambda z: side(on("left", F.side_case, "gripa_side_folded", True, z), z),
         "side_down_right": lambda z: side(on("right", F.side_case, "gripa_side_down_right", False, z), z),
         "tongue_down": tongue_case, "tongue_down_spot": tongue_spot, "tongue_down_spot4": tongue_spot4, "lock_folded": lock_case, "arm_folded": lambda z: light(arm_case(z), z),
         "body_down": lambda z: body_down(z)}
PART = {"grip": ("bone",), "half": ("body half",), "middle": ("body middle",), "tongue": F.PART["tongue"], "lock": F.PART["lock"], "arm": F.PART["arm"], "side": F.PART["side"], "body": F.PART["body"], "bow": F.PART["bow"]}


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
    F.S.body_middle, old = (lambda: S.occ.importShapes(str(SOL / "up_middle.brep"))), F.S.body_middle
    try:
        c = F.body_case("gripa_body_down", 0.6 * z)
    finally:
        F.Q.cases, F.S.body_middle = keep, old
    return c | {"fix": held("middle")}


def turn(r):
    """moment of pins and seat on the bow piece about the M6 axis, N mm: its sign says which edge of the plate is pressed on the bow"""
    seat = (Q.SEAT[0] + Q.SEAT[1]) / 2
    return Q.cr(Q.A0 - C0, r["A0"]) + Q.cr(Q.B0 - C0, r["B0"]) + Q.cr(seat - C0, r["seat"])


def bow_key(b):
    g = "knock folded" if "folded" in b else "knock down"
    return worst(g, (lambda r: turn(r)) if b in ("bow_folded_turn", "bow_down") else (lambda r: -turn(r)))[0]


def edge(b):
    """heights of the pressed edge: a push of the bow (against FN... on the plate along +FN) at C0 + e must turn against the pins"""
    r = Q.table()[bow_key(b)]
    up = Q.cr(np.array([0.0, 1.0]), FN) * turn(r) < 0               # pressed above the screws
    return (-1.8, 2.0) if up else (-21.2, -16.0)


def bow(b, z):
    spot, z = z, max(z, 0.88)                                       # second mesh: 0.72 at the peak, 0.88 elsewhere, or it passes Winder's memory
    c = F.bow_case(f"gripa_{b}", bow_key(b), 0.8 * z, True)
    lo, hi = edge(b)
    n3 = v3(L.M.N)
    for t in c["ties"]:                                             # the heads press evenly on their seats: option 6's node mean piled the force up where the mesh is fine
        t["by_area"] = True
    c["fix"][-1] = fe.fix({**fe.box([L.M.face_pt(lo)[0] - 0.8, -0.1, lo], [L.M.face_pt(hi)[0] + 0.8, 24, hi], centroid=True), "normal": [-q for q in n3], "body": 0}, "x", rect=[n3, [0.0, 1.0, 0.0]])
    c["refine"] += [{"at": v3(L.M.face_pt(zz, 9.0), 9.5), "r": 4.5, "h": 0.8 * z} for zz in (-19.0, -12.0, -5.0)]
    floor = np.array(L.M.face_pt(A.I.M6_Z, A.O2.D_["base_t_screws"] - 4.0 + 0.2))      # the R0.5 at the floor of the outer M6 head's bore, and of the middle one's
    side = np.array([-FN[1], FN[0]]) * 5.35
    c["refine"] += [{"at": v3(floor + side * math.sin(q) * k, 15 - 5.35 * math.cos(q)), "r": 0.9, "h": 0.30 * spot} for q in (0.55, 0.95) for k in (1, -1)] + [{"at": v3(floor + side * k, 0.0), "r": 0.9, "h": 0.30 * spot} for k in (1, -1)]
    return c


def main():
    f, fine = HERE / "fe.json", "--fine" in sys.argv
    print("toe", Q.END.round(1), "foot moment", round(FOOT, 1), "worst directions", DEG, flush=True)
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or CASES:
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
