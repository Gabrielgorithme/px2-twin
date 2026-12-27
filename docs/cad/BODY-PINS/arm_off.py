"""Can one cocking arm be pulled off sideways, with the hinge and crank holes closed on the outside (BODY-PINS, LEVER-RING)? The crank pin's end stands at |y| 12.0,
the arm's ring at 6.55 and the hinge pin's end at 15.7, the hub's face at 12.6: 5.45 mm outward frees both; with the crank pin tapped into it the left arm needs about 18.5. The whole arm against every other part (body plates, handle,
mid arm, carriage), hand bar and its screws out, the two pins left aside. Handle folded or down.
    python docs/cad/BODY-PINS/arm_off.py -> arm_off.json"""
import numpy as np
from geo import dump, lever_group, parts, pr, sample
from scipy.spatial import cKDTree

T = parts()
F0 = pr.frames(*pr._PATH[-1])
ALL = [(p, pr.frames(*p)) for p in pr.poses(1.0)]
rows = []
for name, s in (("PlateArm#1", 1), ("PlateArm_ M#1", -1)):
    q = sample(T[name], .5)
    clouds = {}
    for n, t in T.items():
        y = s * t[..., 1]
        if n in ("PlateArm#1", "PlateArm_ M#1") or n.startswith(("3x33 Dowel#2", "3x27", "ArmSpacer", "M3x25#3", "M3x25#4")) or lever_group(n) == "pad" or y.max() < 4.4:
            continue
        p = sample(t[(y.max(1) > 4.4) & (y.min(1) < 40)], .5)
        p = p[(s * p[:, 1] > 4.4) & (s * p[:, 1] < 40)]
        if len(p):
            clouds.setdefault(lever_group(n), []).append((n, p))
    tree = {g: (cKDTree(np.concatenate([p for _, p in v])), np.concatenate([[n] * len(p) for n, p in v])) for g, v in clouds.items()}
    for want in (0, 20, 30, 45, 90):
        p, F = min(ALL, key=lambda a: abs((a[1]["lever"][2] - F0["lever"][2] + 180) % 360 - 180 + want))
        best = {}
        for g, (tr, lab) in tree.items():
            w = q.copy()
            w[:, [0, 2]] = pr.xf(pr.xf(q[:, [0, 2]], F0["lever"], F["lever"]), F[g], F0[g])
            for out in np.arange(.5, 19.1, .75):                       # at 0 the hub runs 0.1 from the plate by design
                d, i = tr.query(w + [0, s * out, 0], distance_upper_bound=3.0)
                j = int(d.argmin())
                if d[j] < best.get("d", 3.0):
                    best = dict(d=float(d[j]), by=str(lab[i[j]]), out=float(out), at=(w[j] + [0, s * out, 0]).round(1).tolist())
        rows.append(dict(arm=name, lever_open_deg=want, least_room_mm=round(best.get("d", 3.0), 2), nearest=best.get("by", "nothing within 3"), at_mm_out=best.get("out"), at=best.get("at")))
        print(rows[-1], flush=True)
dump("arm_off.json", dict(label="simulated on CAD geometry of 27 December, rigid, 0.5 mm points; under 0.4 means touching", rows=rows))
