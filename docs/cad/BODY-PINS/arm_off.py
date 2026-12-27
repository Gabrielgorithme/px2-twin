"""Can one cocking arm be pulled off sideways, with the hinge and crank holes closed on the outside (BODY-PINS, LEVER-RING)? The crank pin's end stands at |y| 12.0,
the arm's ring at 6.55 and the hinge pin's end at 15.7, the hub's face at 12.6: 5.45 mm outward frees both. Arm as today's triangles, handle folded, all else as it stands.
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
    q = q[s * q[:, 1] > 12.0]                                # what can meet something outside the body
    lab, st = [], []
    for n, t in T.items():                                   # what stands outside the body plates on this side
        y = s * t[..., 1]
        if lever_group(n) != "static" or y.max() < 12.6 or n.startswith("3x33"):
            continue
        p = sample(t[(y.max(1) > 12.55) & (y.min(1) < 24)], .5)
        p = p[(s * p[:, 1] > 12.55) & (s * p[:, 1] < 24)]
        st.append(p)
        lab += [n] * len(p)
    st = np.concatenate(st)
    tree = cKDTree(st)
    for want in (0, 45, 90, 130):
        p, F = min(ALL, key=lambda a: abs((a[1]["lever"][2] - F0["lever"][2] + 180) % 360 - 180 + want))
        w = q.copy()
        w[:, [0, 2]] = pr.xf(q[:, [0, 2]], F0["lever"], F["lever"])
        best = (3.0, "")
        for out in np.arange(0, 5.6, .25):
            d, i = tree.query(w + [0, s * out, 0], distance_upper_bound=3.0)
            j = int(d.argmin())
            if d[j] < best[0]:
                best = (float(d[j]), f"{lab[i[j]]} at {out:g} mm out")
        rows.append(dict(arm=name, lever_open_deg=want, least_room_mm=round(best[0], 2), nearest=best[1] or "nothing within 3"))
        print(rows[-1], flush=True)
dump("arm_off.json", dict(label="simulated on CAD geometry of 27 December, rigid, 0.5 mm points; under 0.4 means touching", rows=rows))
