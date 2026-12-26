"""HANDLE-DESIGN-6: overlaps of the finished 3D bodies over the whole motion, inside corners against the cutter, hand and pinch room, what holds the pins in -> numbers.json, "checks".

Motion: 0 down .. 1 folded in 41 poses, the key held out as far as the cam pushes it (plus the thumb pulling it right out, both ends).
Run after bodies.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/check.py
"""
import json
import math

import numpy as np
import trimesh
from shapely.geometry import box
from shapely.ops import unary_union

import bodies as S
import links as L
import loads as Q
from links import D, HERE, I, O2

TOL = 0.5
B = {}
for _n in S.PARTS:
    m = trimesh.load(S.W / f"{_n}.stl")
    m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces())
    assert m.is_volume, _n
    B[_n] = m
KIND = {n: k for n, (_, k) in S.PARTS.items()}


def clashes(s, pull, same=False):
    pos = {n: m.copy().apply_transform(S.where(KIND[n], s, pull)) for n, m in B.items()}
    bad, names = {}, list(pos)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (KIND[a] == KIND[b]) != same or {a, b} == {"crank pin", "key"}:
                continue
            p, q = pos[a], pos[b]
            if (p.bounds[0] > q.bounds[1] - 0.01).any() or (q.bounds[0] > p.bounds[1] - 0.01).any():
                continue
            x = trimesh.boolean.intersection([p, q])
            v = abs(float(x.volume)) if len(x.faces) else 0.0
            if v > TOL:
                bad[f"{a} / {b}"] = round(v, 2)
    return bad


def motion():
    out = {}
    T = D["travel"]
    poses = [(0, 0), (1, 0), (0, 0.6), (1, T / 2), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), D["travel"] if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]
    for s, d in poses:
        for k, v in clashes(s, d).items():
            if v > out.get(k, [0])[0]:
                out[k] = [v, round(s, 3), round(d, 2)]
    return out


def corners(r=1.1):
    """mm2 of every outline a cutter of radius r cannot reach (0: every hollow corner is r or larger)."""
    miss = lambda g: round(g.buffer(r, 64).buffer(-r, 64).difference(g.buffer(0.01)).area, 2)                    # outside walls
    hole = lambda g: round(g.difference(g.buffer(-r, 64).buffer(r, 64).buffer(0.01)).area, 2)                     # openings
    pc = L.pocket().intersection(box(-366, -30, -300, 0))
    return {"outlines": {k: miss(g) for k, g in dict(bone=L.bone(), ear=L.ear_full(), long_link=L.long_link(), short_link=L.short_link(), tongue=L.unary_union([L.tongue(), L.bow_mid()]).intersection(box(-330, -60, -285, -5)), bar=L.bar_mid(), key_end=L.key_end(), key_mid=L.key_mid(), rod=L.rod(), lever=L.lever(), core=L.core()).items()},
            "openings": {**{k: hole(g) for k, g in dict(key_slot=L.key_slot(), crank_window=L.crank_window(), crank_slot=L.crank_slot(), bar_slot=L.bar_slot(), short_link_room=pc).items()}, "bone_windows": sum(hole(w) for w in L.bone_windows())}}


def hand():
    """A 25 mm finger and the hand's room near what moves."""
    o = {}
    moving = lambda s: unary_union([L.on_bow(L.bone(), s)])
    still = unary_union([L.bow_mid(), L.base(), L.ear_full()])
    # where can skin be caught: gap between the handle's top edge / links and bow parts, by turn
    rows = []
    for s in np.linspace(0, 1, 9):
        g = moving(s)
        rows.append([round(float(s), 3), round(float(-np.degrees(L.pose(s)[1])), 0), round(g.distance(unary_union([L.bow_mid(), L.base()])), 1), round(L.long_at(L.long_link(), s).distance(unary_union([I.body(24), L.base()])), 1)])
    o["way_turn_deg_bone_to_bow_long_link_to_bow_mm"] = rows
    grip = O2.grip_side(0).intersection(O2.below(-45))
    o["grip_middle_to_links_folded_mm"] = round(L.on_bow(grip, 1).distance(unary_union([L.long_at(L.long_link(), 1), still])), 1)
    sw = I.sweep()
    all_folded = unary_union([L.on_bow(L.bone(), 1), L.on_bow(O2.grip_side(0), 1), L.on_bow(L.lever_way(0.0), 1), L.long_at(L.long_link(), 1), L.short_at(L.short_link(), 1), L.seat_block(), L.base(), L.tongue()])
    o["everything_folded_to_arm_sweep_mm"] = round(all_folded.distance(sw), 1)
    return o


GLUE = {"repeated": 2.4, "once": 3.25}                              # MPa, assumed: Loctite 641, 6.5 on steel (data sheet, at least); as derated for the trigger pins; half, for 7075
MU = {"greased": 0.12, "dry": 0.2}                                 # assumed


def pins():
    """What keeps the four dowels in. A0 and A: how much of each end the long links cover on the way (4 mm radius, 50.3 mm2 is all of it), so whether they can
    be the stop. Then the glue: under a load F the ears or bones can push or turn a pin with MU x F at most, whichever the direction; the glue alone takes it.
    The same F presses the pin in its link, whose own grip is not counted."""
    o, rows, end = {}, [], D["pin_short_len"] / 2
    for s in np.linspace(0, 1, 21):
        ll = L.long_at(L.long_link(), s)
        rows.append([round(float(s), 2)] + [v for p in (L.A0, L.pt_on_bow(L.A, s)) for v in (round(L.circ(p, 4).intersection(ll).area, 1), round(L.circ(p, 4).distance(ll), 1))])
    o["way_A0_covered_mm2_gap_mm_A_covered_gap"] = rows
    o["covered_least_mm2"] = {"A0": min(r[1] for r in rows), "A": min(r[3] for r in rows)}
    side = D["plate_in"] - D["short_half"]                         # a pin glued in the short link moves sideways with it, no further
    o["glued_pin_end_at_most_mm"] = round(end + side, 2)
    o["long_link_inner_face_at_least_mm"] = round(D["long_in"] - (D["long_in"] - D["plate_out"]), 2)
    T, nn = Q.table(), lambda v: float(np.linalg.norm(v))
    # B: the key's force and the one from B0, added as if in line (upper bound)
    F = {"A0": lambda r: nn(r["A0"]), "A": lambda r: nn(r["A"]), "B0": lambda r: nn(r["FB0"]), "B": lambda r: nn(r["FB0"]) + abs(r["key"])}
    wide = {"A0": 2 * D["short_half"], "A": 2 * D["short_half"], "B0": 2 * (D["long_out"] - D["long_in"]), "B": 2 * (D["long_out"] - D["long_in"])}
    o["glue_MPa"], o["friction"], o["glue_u"] = GLUE, MU, {}
    for g, k in (("cocking", "repeated"), ("jammed", "once"), ("knock down", "once"), ("knock folded", "once")):
        for n, f in F.items():
            N = max(f(r) for c, r in T.items() if c.startswith(g))
            o["glue_u"][f"{g}, {n}"] = {"pin_N": round(N), **{m: round(mu * N / (math.pi * D["pin_d"] * wide[n] * GLUE[k]), 2) for m, mu in MU.items()}}
    return o


if __name__ == "__main__":
    f = HERE / "numbers.json"
    c = {"overlaps_over_mm3": TOL, "parts_that_stay_together_down": clashes(0, 0, True), "overlaps_worst_mm3_at_way_at_pull": motion(), "cutter_r1_1_misses_mm2": corners(), "hand": hand(), "pins_held_in": pins(),
         "width_mm": {n: round(float(np.ptp(m.bounds[:, 1])), 2) for n, m in B.items()}}
    d = json.loads(f.read_text(encoding="utf-8"))
    d["checks"] = c
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(c, indent=1))
