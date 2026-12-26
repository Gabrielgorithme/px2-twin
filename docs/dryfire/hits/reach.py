"""DRYFIRE-HITS step 3: how far back the string gets, and how near it comes to a hand or a face. -> reach.json

    python -m docs.dryfire.hits.reach        reads study.py's runs in scratch/settle/hits

run      every string node, every 0.02 ms after 1 ms, both sets of runs (`draws`, `gives`).
bound    no run needed: the centre of an unbroken string is never further from a cam's string post than half the string's length, stretched 2 %,
         with the post at its furthest back and in. The limb end's and cam's places are the most extreme of all runs.
hands    boxes round today's parts (assumed sizes): on the pistol grip, on the rear loop (TopHandle), on the lever's end (45 mm round the hand's
         middle, docs/handles/fold/ergo/arms.py) at stow and at every angle to the rear stop.
face     nobody has fixed where the face is: distance to the plane of the bow's rear end, x -378.
Bow held whole, cords unbroken. A broken cord's ends are not in this model. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[2] / "scratch" / "settle" / "hits"
REAR = -378.2  # TopHandle's rear face, mesh px2_2026-12-25
BOX = {"hand on the pistol grip": ((-365, 0, -126), (-240, 45, -25)), "hand on the rear loop": ((-408, 0, -54), (-328, 48, 26))}
PIVOT, R_HAND = np.array([-229.89, 6.0]), 216.77


def to_box(p: np.ndarray, lo, hi) -> float:
    d = np.maximum(np.maximum(np.array(lo) - p, p - np.array(hi)), 0)
    return float(np.sqrt((d**2).sum(-1)).min())


def main() -> None:
    from docs.dryfire.swing import study as W
    from docs.dryfire.swing.model import Swing, SwingBow

    kw = dict(W.BASE)
    b = SwingBow(W.S.case(kw.pop("case"))["ft"], Swing(**kw))
    post = math.hypot(b.p[17] - b.p[15], b.p[18] - b.p[16]) * 1e3
    half = float(b.l0s.sum()) * 1e3
    runs = {}
    for f in sorted(RUNS.glob("*.npz")):
        z = np.load(f)
        ns = int(z["ns"])
        P = np.stack([z["snap"][50:, :ns], z["snap_y"][50:, :ns], z["snap_z"][50:, :ns]], -1).astype(float)  # own half; the other is its mirror
        late = P[350:]
        k = np.unravel_index(late[..., 0].argmin(), late.shape[:2])
        v = np.linalg.norm(np.diff(late, axis=0), axis=-1) / 0.02
        behind = late[1:, :, 0] < -200
        rec = dict(furthest_back=[round(float(q), 1) for q in late[k]], at_ms=round(float((k[0] + 400) * 0.02), 1), to_rear_end_mm=round(float(late[k][0] - REAR), 1),
                   speed_behind_x200_mps=round(float(v[behind].max()), 1) if behind.any() else None, highest_mm=round(float(late[..., 2].max()), 1), lowest_mm=round(float(late[..., 2].min()), 1), furthest_forward_mm=round(float(late[..., 0].max()), 1))
        Q = P[::2].reshape(-1, 3)
        for n, (lo, hi) in BOX.items():
            rec[n + ", mm"] = round(to_box(Q, lo, hi), 1)
        lev = {}
        for a in (3.3, 20, 45, 70, 95, 120, 139.7):
            h = PIVOT + R_HAND * np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))])
            r = np.hypot(Q[:, 0] - h[0], Q[:, 2] - h[1]) - 45
            r = np.where(np.abs(Q[:, 1]) < 48, r, 1e9)
            lev[str(a)] = round(float(r.min()), 1)
        rec["hand on the lever's end, by lever angle, mm"] = lev
        runs[f.stem.replace("_", " ")] = rec
    # cam axle's extremes over the swing runs' histories (same draws)
    A = [np.load(f)["h"][:, 13:15] * 1e3 for f in sorted((RUNS.parent / "swing").glob("draw_??.npz"))]
    xa, ya = min(float(a[:, 0].min()) for a in A), min(float(a[:, 1].min()) for a in A)
    reach = half * 1.02 + post
    far = xa - math.sqrt(reach**2 - ya**2)
    d = [r for n, r in runs.items() if n.startswith("draw")]
    out = dict(label="simulated on assumed inputs; boxes assumed; geometry of the bound exact for an unbroken string",
               bound=dict(half_string_mm=round(half, 1), post_from_axle_mm=round(post, 1), axle_furthest_back_mm=round(xa, 1), axle_furthest_in_mm=round(ya, 1), centre_never_behind_x=round(far, 1), short_of_rear_end_mm=round(far - REAR, 1)),
               summary=dict(runs=len(d), pass_the_arm_x_170=sum(r["furthest_back"][0] < -170 for r in d), behind_x_200=sum(r["furthest_back"][0] < -200 for r in d), furthest_back_mm=min(r["furthest_back"][0] for r in d), highest_mm=max(r["highest_mm"] for r in d),
                            lowest_mm=min(r["lowest_mm"] for r in d), furthest_forward_mm=max(r["furthest_forward_mm"] for r in d), fastest_behind_x200_mps=max(r["speed_behind_x200_mps"] or 0 for r in d),
                            closest={k: min(r[k] for r in d) for k in d[0] if k.endswith("grip, mm") or k.endswith("loop, mm")}, lever={a: min(r["hand on the lever's end, by lever angle, mm"][a] for r in d) for a in ("3.3", "20", "45", "70", "95", "120", "139.7")}), runs=runs)
    (HERE / "reach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("bound", "summary")}, indent=1))


if __name__ == "__main__":
    main()
