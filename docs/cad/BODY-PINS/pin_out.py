"""Can the carriage pins come out in the bow: room beside the clip (right) to pull it off, and a free lane 34 mm long on the head's side (left)?
    python docs/cad/BODY-PINS/pin_out.py -> pin_out.json"""
import numpy as np
from cover import F0, FR, G, POSES, T, centre, near_points, pr, way
from geo import dump

rows = {}
for pin, frame, rh, own in (("3x33 Dowel#1", "carriage", 3.0, "front"), ("5x33 Dowel#1", "carriage", 5.0, "rear")):
    c0 = centre(pin)
    lane, side = np.full(len(FR), 30.0), np.full(len(FR), 30.0)
    for n in T:
        if G[n] == "pad" or n.startswith(("3x33 Dowel#1", "5x33", "M3 4mm", "M5 4mm")):
            continue
        w = way(c0, frame, G[n])
        for out, lim, r in ((lane, (14.6, 52.0), rh), (side, (-15.4, -14.6), 0.0)):
            q = near_points(n, w, r + 12, *lim)
            q = q[(q[:, 1] > lim[0]) & (q[:, 1] < lim[1])]
            if len(q):
                for i in range(len(FR)):
                    out[i] = min(out[i], float(np.hypot(q[:, 0] - w[i, 0], q[:, 2] - w[i, 1]).min()) - r)
    k = int(np.minimum(lane, side - rh - 5).argmax())
    rows[own] = dict(best_rear_pin_x=round(float(POSES[k][0]), 1), tilt=round(float(POSES[k][1]), 1), room_round_the_head_mm=round(float(lane[k]), 1),
                     room_from_the_axis_beside_the_clip_mm=round(float(side[k]), 1), folded=dict(lane=round(float(lane[-1]), 1), side=round(float(side[-1]), 1)))
    print(own, rows[own], flush=True)
dump("pin_out.json", dict(label="simulated on CAD geometry of 27 December, nominal; 30 = nothing nearer", rows=rows))
