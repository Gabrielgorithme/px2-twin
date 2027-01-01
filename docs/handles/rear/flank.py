"""the handle side's outline at x -290 (today's cheek, read from the twin's mesh): height over its lowest line, half-width -> flank.json"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
from view import *  # noqa: F403
m = load()["HandleCheekLeft#1"].slice(normal=(1, 0, 0), origin=(-290.0, 0, 0))
L = m.lines.reshape(-1, 3)[:, 1:]; a, b = m.points[L[:, 0]], m.points[L[:, 1]]
r = []
for z in (-2.98, -2, -1, 0, 1, 2, 3, 3.6, 4.1, 4.4, 4.7, 5.0, 5.5):
    k = (a[:, 2] - z) * (b[:, 2] - z) < 0
    y = a[k, 1] + (z - a[k, 2]) / (b[k, 2] - a[k, 2]) * (b[k, 1] - a[k, 1])
    r.append([round(z + 3, 2) if z > -2.9 else 0, round(float(y.max()) + .05, 3)])
print(r)
json.dump({"label": "simulated, geometry: cheek of mesh set px2_2027-01-01", "rows": r}, open("docs/handles/rear/flank.json", "w", newline="\n"))
# five points of it, within 0.1 mm, so the new skin has no small waves
keep = [[0, 19.63], [1.5, 20.95], [3, 22.0], [5, 22.82], [7.1, 23.5]]
json.dump({"label": "simulated, geometry: cheek of mesh set px2_2027-01-01, x -290; rows smoothed within 0.15 mm", "read": r, "rows": keep}, open("docs/handles/rear/flank.json", "w", newline="\n"))
