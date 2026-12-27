"""HANDLE-MILL-PLAN: how far the key can still go in when it locks (wear, dirt, a fit that is a little off) -> reserve.json, and the sizes that give it 1 mm.
As planned until now the first bar's front corner (R1.5) met the key slot's corner (R2.0) after 0.12 mm in both locks; the drawing's 0.5 counted the flat walls only.
Final: both slots in the halves longer towards pin B, the tongue's neck 0.5 farther forward (8.0 thick; its back still flush with the bow's back face, so 7.5 to 8 in its top 4 mm). Also the crank pin's slot in the key 0.4 longer and its window in the left half (found by the Fable review: the pin hit after 0.4). The rest of the key and the long links unchanged.
`apply()` puts the final sizes into the outlines (links.py) that every other script here uses. Run: python reserve.py"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "easy_mill")]
import easy as E  # noqa: E402

L, D = E.L, E.D
OLD = (L.key_slot, L.bar_slot)
KEY_FRONT, BAR_FRONT, NECK = 7.8, 19.0, (11.0, 19.0)                # u from pin B: front walls of the two slots (8.7, 19.5), the tongue's neck (11.5 to 19.5)


def longer(f, front, was):
    def slot(gap=0.01):
        keep = D["slot_gap_tip"]
        D["slot_gap_tip"] = keep + was - front
        try:
            return f(gap)
        finally:
            D["slot_gap_tip"] = keep
    return slot


def trimmed():
    """the neck's back cut flush with the bow's sloping back face, as the drawn part is (option6/bodies.body_middle): the piece behind the bow lies there down to z -24.5. Moved 0.5 forward without this it stood 8.7 mm3 inside it"""
    f = L.O2.M.face_pt
    front = L.Polygon([f(-60, -0.02), f(40, -0.02), f(40, -90), f(-60, -90)])
    return tuple(L.big(q.intersection(front)) for q in RAW())


RAW = L._tongue


def apply():
    D["lip_root_r"], D["tongue_u"] = 2.1, NECK
    L._tongue, L.lever_turn = lru_cache(1)(trimmed), turn
    L.key_slot, L.bar_slot = longer(OLD[0], KEY_FRONT, 8.7), longer(OLD[1], BAR_FRONT, 19.5)
    fresh()


TURN = L.lever_turn


def turn(d):
    """links.py's formula is exact between its two ends only; past home (d < 0) the lever turns farther: the pin stays in the key's upright slot"""
    if d >= 0:
        return TURN(d)
    r, h = np.hypot(D["crank"], D["travel"] / 2), D["travel"] / 2
    return -L.SG * float(np.degrees(np.arcsin((h - d) / r) - np.arcsin(h / r)))


def eye():
    """the crank pin's slot in the key's eye, 0.4 longer upwards: the lever carries the pin round its own axle, so it rises 0.41 when the key goes 1 mm farther in. Drawn it hit the slot's end after 0.4"""
    c = np.asarray(L.PC)
    r = D["crank_pin_d"] / 2 + 0.05
    top = np.hypot(D["crank"], D["travel"] / 2) - D["crank"]
    return L.LineString([tuple(c + L.V * L.SG * 0.5), tuple(c - L.V * L.SG * (top + 0.1))]).buffer(r, 32)


def window(gap=0.4):
    """the same pin's window in the left half: its way from 1.5 past home, not 0.6"""
    from shapely import affinity
    from shapely.ops import unary_union
    return unary_union([affinity.rotate(L.circ(L.PC, D["crank_pin_d"] / 2 + gap), L.lever_turn(d), origin=tuple(L.PV)) for d in np.linspace(-1.5, D["travel"] + 0.3, 28)]).buffer(1).buffer(-1)


def crank(slot, win):
    """how far the key can go in before the crank pin meets its slot in the key, or its window in the left half"""
    from shapely import affinity
    o = [0.0, 0.0]
    for d in np.arange(0, 1.6, 0.02):
        pin = affinity.rotate(L.circ(L.PC, D["crank_pin_d"] / 2), turn(-d), origin=tuple(L.PV))
        for i, room in enumerate((affinity.translate(slot, *(-L.U * d)), win)):
            if o[i] >= d - 0.021 and pin.difference(room).area < 1e-3:
                o[i] = round(float(d), 2)
    return {"crank pin in the key's eye": o[0], "crank pin in the left half's window": o[1]}


def fresh():
    for f in (RAW, L._tongue, L.bow_mid):
        f.cache_clear()


def reserve():
    import shapely
    from shapely import affinity
    loc = lambda g: shapely.transform(g, lambda p: np.c_[(p - L.B) @ L.U, (p - L.B) @ L.V])
    T, S1, S2 = loc(L.tongue()), loc(L.key_slot()).buffer(0.005), loc(L.bar_slot()).buffer(0.005)
    b1, b2, wd, mid = E.bar1(), E.bar2(), E.wedge(), E.middle()
    mv = lambda g, d, v=0.0: affinity.translate(g, -d, v)
    far = lambda ok: round(float(max([d for d in np.arange(0, 1.6, 0.02) if ok(d)] or [-1])), 2)
    o = {"first bar in its slot": far(lambda d: mv(b1, d).difference(S1).area < 1e-3), "its wedge ends in the slot": far(lambda d: mv(wd, d).difference(S1).area < 1e-3), "second bar in its slot": far(lambda d: mv(b2, d).difference(S2).area < 1e-3),
         "second bar to the tongue's neck": far(lambda d: min(mv(mid, d, v).intersection(T).area for v in np.arange(0, .15, .005)) < 1e-3)}
    g = loc(L.on_handle(L.long_at(L.long_link().buffer(2.2, 64).buffer(-2.2, 64), 1), 1))
    o["wedge in the long links' notch, folded (R2.2)"] = far(lambda d: min(affinity.rotate(g, a, origin=(0, 0)).intersection(mv(wd, d)).area for a in np.arange(-1.2, 1.21, .05)) < 2e-3)
    from shapely.geometry import Point
    o["metal from the first slot to pin B's bore"] = round(S1.distance(Point(0, 0).buffer(4.0)), 2)
    o["metal between the two slots"] = round(S1.distance(S2), 2)
    o["overlap of hook and lip along the key"] = round(D["lip_to_u"] - E.KEY["bar2"][0], 2)
    return o


if __name__ == "__main__":
    D["lip_root_r"] = 2.1
    fresh()
    o = {"label": "computed from the outlines, mm the key can still go in from its drawn locked place", "before": reserve() | crank(L.crank_slot(), L.crank_window())}
    apply()
    o["final"] = reserve() | crank(eye(), window())
    (HERE / "reserve.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))
