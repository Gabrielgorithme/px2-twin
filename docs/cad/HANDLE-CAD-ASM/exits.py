"""Can the key and the springs come out once the middle walnut is glued? Straight pulls in the side view, everything else off (levers, pins, links), between both glued bones. Runs outside SolidWorks."""
import json
import numpy as np
from clear import M, mesh, poses, solid, NEW
P = poses[0]["places"]
s = {k: solid(mesh[NEW[k]]).transform(M(P[NEW[k]])[:3]) for k in ("boneL", "boneR", "woodM", "key", "spF", "spR", "sp0", "sp1", "sp2")}
walls = {"both bones and the wood": ("boneL", "boneR", "woodM", "sp0", "sp1", "sp2"), "left bone off, wood glued to the right one": ("boneR", "woodM")}
for w, names in walls.items():
    for k in ("key", "spF", "spR"):
        best = []
        dirs = [(np.cos(a), 0, np.sin(a), f"{np.degrees(a):.0f} deg in the side view") for a in np.radians(range(0, 360, 10))] + ([(0, 1, 0, "sideways +"), (0, -1, 0, "sideways -")] if "off" in w else [])
        for x, y, z, n in dirs:
            worst = max(sum((s[k].translate((x * t, y * t, z * t)) ^ s[q]).volume() for q in names) for t in (.5, 1, 2, 4, 8, 14, 22, 32, 45))
            best.append((round(worst, 2), n))
        print(w, "|", k, sorted(best)[:3], flush=True)
