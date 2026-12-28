"""HANDLE-EASY-MILL: what an error at the seat does to the folded lock, and what slides the bow piece on the bow -> seat.json. Hand calc.: plane statics of option6/loads.py, exact four-bar.
Three seats: today's (2.1 to 8.0 mm below pin A0), one inside the ears' outline without any block (2.1 to 5.7), the nose picked here.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/seat.py"""
import json
import math

import numpy as np

import easy as E                                                   # first: paths
import loads as Q
from grip_a import L

Q.END = np.array([-284.2, -162.7])                                # where the knock lands on the butt, as in grip_a/fe.py
n = np.linalg.norm
A0, B0, a, b = (np.array(p, float) for p in (Q.A0, Q.B0, Q.pt_on_bow(Q.A, 1), Q.pt_on_bow(Q.B, 1)))
ang = lambda v: math.atan2(v[1], v[0])


def closed(turn):
    """the short link turned by this angle about A0: where pin B goes, long link and handle keeping their lengths"""
    a2 = A0 + L.R(turn) @ (a - A0)
    r, q, d = n(b - B0), n(b - a), n(a2 - B0)
    x = (r * r - q * q + d * d) / (2 * d)
    e = (a2 - B0) / d
    h = math.sqrt(r * r - x * x)
    b2 = min((B0 + e * x + s * h * np.array([-e[1], e[0]]) for s in (1, -1)), key=lambda p: n(p - b))
    handle, link = ang(b2 - a2) - ang(b - a), ang(b2 - B0) - ang(b - B0)
    return handle, handle - link


out = {}
s0, s1 = E.BOW["seat_s"]
for name, (p, q) in {"today": (2.1, 8.0), "no block": (2.1, 5.7), "nose": (-s0, -s1 - 0.7)}.items():
    L.SEAT = Q.SEAT = [np.array(E.pB(*E.sl(-s, -E.BOW["seat"]))) for s in (p, q)]
    T = Q.table()
    top = lambda g: max(n(r["seat"]) for k, r in T.items() if k.startswith(g))
    arm, area = (p + q) / 2, (q - p) * 5.0                         # the short link's flat is 5.0 wide between its R1.5 edges
    handle, rel = closed(0.05 / arm)
    out[name] = {"arm_mm": round(arm, 2), "area_mm2": round(area, 1), "push_N": {g: round(top(g)) for g in ("cocking", "knock folded")}, "mean_MPa": {g: round(top(g) / area) for g in ("cocking", "knock folded")},
                 "for_0.05_mm_at_the_seat": {"handle_deg": round(abs(math.degrees(handle)), 2), "key_travel_mm": round(abs(rel) * Q.key_r() / L.TW, 2)}}
net = {g: [round(f([(r["A0"] + r["B0"] + r["seat"]) @ E.FS for k, r in T.items() if k.startswith(g)])) for f in (min, max)] for g in ("cocking", "jammed", "knock folded", "knock down")}
out["whole force along the bow's rear face on the bow piece, N, + up"] = net
out["pin A0 alone, N"] = {g: round(max(n(r["A0"]) for k, r in T.items() if k.startswith(g))) for g in ("cocking", "knock folded", "knock down")}
print(json.dumps(out, indent=1))
(E.HERE / "seat.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
