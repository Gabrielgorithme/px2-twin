"""Can one cocking arm be pulled off sideways, with the hinge and crank holes closed on the outside (BODY-PINS, LEVER-RING)? It has to move 5.6 mm outward.
Arm as today's triangles, handle folded (the only way he cocks), all other parts as they stand, at several lever angles.
    python docs/cad/BODY-PINS/arm_off.py -> arm_off.json"""
import numpy as np
from geo import dump, lever_group, parts, pr, sample
from scipy.spatial import cKDTree

T = parts()
F0 = pr.frames(*pr._PATH[-1])
ALL = [(p, pr.frames(*p)) for p in pr.poses(1.0)]
st = np.concatenate([sample(t, .5) for n, t in T.items() if lever_group(n) == "static" and np.abs(t[..., 1]).max() > 12.6 and not n.startswith("3x33")])
names = [n for n, t in T.items() if lever_group(n) == "static" and np.abs(t[..., 1]).max() > 12.6 and not n.startswith("3x33")]
lab = np.concatenate([np.full(len(sample(T[n], .5)), i) for i, n in enumerate(names)])
rows = []
for name, s in (("PlateArm#1", 1), ("PlateArm_ M#1", -1)):
    q = sample(T[name], .5)
    q = q[s * q[:, 1] > 12.0]                                # what can meet something outside the body
    for want in (0, 30, 60, 90, 110, 130):
        p, F = min(ALL, key=lambda a: abs((a[1]["lever"][2] - F0["lever"][2] + 180) % 360 - 180 + want))
        w = q.copy()
        w[:, [0, 2]] = pr.xf(q[:, [0, 2]], F0["lever"], F["lever"])
        g = [(9, "")]
        k = (s * st[:, 1] > 12.55)
        tree = cKDTree(st[k])
        for out in np.arange(0, 6.1, .5):
            d, i = tree.query(w + [0, s * out, 0])
            j = int(d.argmin())
            g.append((round(float(d[j]), 2), names[lab[k][i[j]]]) if out else (9, ""))
        rows.append(dict(arm=name, lever_open_deg=want, least_room_while_sliding_out=min(g)[0], nearest=min(g)[1]))
        print(rows[-1], flush=True)
dump("arm_off.json", dict(label="simulated on CAD geometry of 27 December, rigid, 0.5 mm points; under 0.4 means touching", rows=rows))
