"""CAD-RESYNC-LAST: the cam groups' screws, dowels and axle moved 0.1 to 0.2 mm in the CAD since the accepted read (12-22). Did they move
against the limb clamp and cap they sit in, or with them? Places from the two cad_sync reads, in the frame of the clamp that holds them.

    python docs/cad/CAD-RESYNC-LAST/hardware_moves.py   -> hardware_moves.json   (measured, CAD)
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A, B = (json.loads((ROOT / f"data/cad_sync/pending/{n}.json").read_text(encoding="utf-8"))["parts"] for n in ("2026-12-22_resyncnext", "2026-12-25_resynclast"))


def places(P):
    return {i["name"]: (k.split("@")[0], np.array(i["transform"][:9]).reshape(3, 3), np.array(i["transform"][9:12]))
            for k, p in P.items() for i in p["instances"] if i["name"].startswith(("A. Cam-1/", "MirrorA. Cam-3/"))}


a, b = places(A), places(B)
clamps = [n for n in b if b[n][0] in ("LimbClamp", "MirrorLimbClamp", "MirrorLimbClamp1")]
out = []
for n in sorted(b):
    if n not in a or n in clamps:
        continue
    c = min((c for c in clamps if c.split("/")[0] == n.split("/")[0]), key=lambda q: np.linalg.norm((b[n][2] - b[q][2]) * [0.1, 0.1, 1.0]))
    rel = [(p[n][2] - p[c][2]) @ p[c][1].T for p in (a, b)]
    turn = [p[n][1] @ p[c][1].T for p in (a, b)]
    out.append(dict(part=n, clamp=c, moved_in_twin_mm=round(float(np.linalg.norm(b[n][2] - a[n][2])), 4), moved_against_clamp_mm=round(float(np.linalg.norm(rel[1] - rel[0])), 4),
                    turned_against_clamp=round(float(np.abs(turn[1] - turn[0]).max()), 7), against=[round(float(v), 4) for v in rel[1] - rel[0]]))
(HERE / "hardware_moves.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for r in out:
    print(r)
for c in clamps:
    print(c, np.round(b[c][2] - a[c][2], 4))

# today, along the clamp screws (part y): the same places on the four clamps?
print("\nplace along the screws (part y, mm), 12-22 -> 12-25")
KIND = ("Dowel", "M4x14", "M4 Nut", "M4 Washer", "ExtLimbClamp", "6X25", "M3x8", "LeftCam")
tab = {}
for r in out:
    k = next((q for q in KIND if q in r["part"]), None)
    if k:
        tab.setdefault(k, {}).setdefault(r["clamp"], []).append([round(float(((p[r["part"]][2] - p[r["clamp"]][2]) @ p[r["clamp"]][1].T)[1]), 3) for p in (a, b)])
for k, v in tab.items():
    print(k, v)
