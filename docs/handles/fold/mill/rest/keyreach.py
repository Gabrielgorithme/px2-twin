"""Does a bent 1.5 mm hex key (ISO 2936: arms 45 and 14) get at the links' set screws in their NEW holes, and how far does it swing? -> keyreach.json. simulated, geometry only.
Ray casts at 7 fold angles on the CAD's meshes (HANDLE-CAD-ASM's export, bow cocked), the bow piece replaced by HANDLE-EASY-MILL's new one. The coordinator's keys.py (ASSEMBLY-WALK) with the new directions.
The link's own old holes stay in its mesh, so on the screw's axis its own link is left out; for the swing it counts.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/keyreach.py"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import access as X  # noqa: E402
from links import A0, B0, A, B  # noqa: E402
from shapely.geometry import LineString  # noqa: E402

NEW_BOW = "C:/PX2work/wt2/w5/scratch/easy_mill/bow.stl"
RIG = "C:/PX2work/scratch/handle_review/asm"
sys.path.insert(0, RIG)
os.chdir(RIG)
exec(open("p8.py").read().split("# tool:")[0])  # noqa: S102  scene(i), frame_of(i, part), cast, NAMES, POSES

LONG, SHORT, SOCKET, RC = 45.0, 14.0, 1.2, 1.5 * 0.577
depth = lambda link, c, a: LineString([np.asarray(c) + X.d2(a) * 3.5, np.asarray(c) + X.d2(a) * 60]).intersection(link).length
# holes as solved in cross.py: long link side45, short link side135 (from the line handle pin to bow pin)
# name: (own link, pin's part, link's two pin parts (from, to), y, screw length, metal over the notch)
JOBS = {
    "short link, bow end": ("HandleLinkShort-1", "HandlePinShort-1", ("HandlePinShort-2", "HandlePinShort-1"), 0.0, 3.0, depth(X.short, A0, X.ts + 135)),
    "short link, handle end": ("HandleLinkShort-1", "HandlePinShort-2", ("HandlePinShort-2", "HandlePinShort-1"), 0.0, 3.0, depth(X.short, A, X.ts + 135)),
    "long link left, bow end": ("HandleLinkLong", "HandlePinLong-1", ("HandlePinLong-2", "HandlePinLong-1"), 11.9, 3.0, depth(X.long_, B0, X.tl + 45)),
    "long link right, bow end": ("HandleLinkLong", "HandlePinLong-1", ("HandlePinLong-2", "HandlePinLong-1"), -11.9, 3.0, depth(X.long_, B0, X.tl + 45)),
    "long link left, handle end": ("HandleLinkLong", "HandlePinLong-2", ("HandlePinLong-2", "HandlePinLong-1"), 11.9, 5.0, depth(X.long_, B, X.tl + 45)),
    "long link right, handle end": ("HandleLinkLong", "HandlePinLong-2", ("HandlePinLong-2", "HandlePinLong-1"), -11.9, 5.0, depth(X.long_, B, X.tl + 45)),
}
bow = trimesh.load(NEW_BOW)
bow = bow.triangles + (frame_of(0, "HandlePinShort-1")[1] - np.array([A0[0], 0.0, A0[1]]))      # from the solves' frame to the scene's, on pin A0


def arc(free):
    n, best, cur = len(free), 0, 0
    for k in range(2 * n):
        cur = cur + 1 if free[k % n] else 0
        best = max(best, cur)
    return min(best, n) * 360 // n


out = {}
for i in (0, 2, 4, 6, 8, 11, 13):
    names, tri = scene(i)
    nm = NAMES[names]
    keep = (nm != "HandleBowPiece-1") & (np.char.find(nm.astype(str), "SetScrew") < 0)
    tri, nm = np.concatenate([tri[keep], bow]), np.concatenate([nm[keep], np.full(len(bow), "new bow piece")])
    for job, (own, pin, (q, p), y, screw, metal) in JOBS.items():
        c, u = frame_of(i, pin)[1], frame_of(i, p)[1] - frame_of(i, q)[1]
        t = math.atan2(u[2], u[0]) + math.radians(135 if own == "HandleLinkShort-1" else 45)
        a, v, w = np.array([math.cos(t), 0, math.sin(t)]), np.array([0, 1.0, 0]), np.array([-math.sin(t), 0, math.cos(t)])
        c = c + v * (y - c[1] + frame_of(i, "HandlePinShort-1")[1][1])
        mouth = 3.5 + screw
        near = np.linalg.norm(tri.mean(1) - c, axis=1) < 95
        T_, N_ = tri[near], nm[near]
        mine = np.char.startswith(N_.astype(str), own) | (N_ == pin)
        o = np.array([c + a * mouth + v * x + w * z for x, z in ring(RC)])
        idx, best = cast(T_[~mine], o, np.tile(a, (len(o), 1)), 90.0)
        j = int(np.argmin(best))
        row = {"axis_free": None if not np.isfinite(best[j]) else round(float(best[j]), 1), "first_hit": str(N_[~mine][idx[j]]) if idx[j] >= 0 else "-"}
        for mode, stick, swing in (("short_arm_in", SHORT, LONG), ("long_arm_in", LONG, SHORT)):
            h = mouth + stick - SOCKET                              # where the other arm turns, from the pin
            if h - 0.75 < 3.5 + metal + 0.2:
                row[mode] = "too short: the bend would sit in the link"
                continue
            if np.isfinite(best[j]) and best[j] < stick - SOCKET + 1.05:
                row[mode] = 0
                continue
            free = [not np.isfinite(cast(T_, np.array([c + a * (h + e) for e in (-0.75, 0, 0.75)]), np.tile(v * math.cos(g) + w * math.sin(g), (3, 1)), swing + 1)[1]).any() for g in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
            row[mode] = arc(free)
        out.setdefault(job, {"metal_over_notch_mm": round(metal, 2), "screws": "two M3x3" if metal >= 6 and screw == 3 else "M3x5 and M3x3" if metal >= 8 else "one M3x3"})[f"{POSES[i]['angle']:.0f}"] = row
(HERE / "keyreach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for k, v in out.items():
    print(k, v["metal_over_notch_mm"], v["screws"])
    for g, r in list(v.items())[2:]:
        print("   ", g, r)
