"""FE-1212 session 13: read pass-0 screens side by side from the cache (fields.npz), no solve.

Usage: python docs/fe/fe1212/p0_probe.py <key> [<key> ...]
Prints, per key: the 12 highest separated peaks (part coordinates, r, polar), the hub-blend zone max by polar band
(r 10.9-13.1, z -0.65..0), and the max near the floor end (plan distance to P1 / P0 <= 0.6 mm, z -0.1..1.2).
Simulated (154 gr shot E35, 1404 N), coarse mesh: a screen, not a verdict.
"""
import sys
import numpy as np

sys.path.insert(0, ".")
from docs.fe.fe1212.run_cam1212 import B_to_part  # noqa: E402

P1 = np.array([-1.521, 16.275])
P0 = np.array([-0.964, 17.667])
BANDS = [(82, 86), (88, 96), (96, 100), (95, 118), (118, 126), (126, 130), (130, 133), (133, 136), (136, 140)]


def probe(key):
    z = np.load(f"C:/PX2work/fe_cache/{key}/fields.npz")
    pp = B_to_part(z["nodes"])
    vm = z["vm"]
    r = np.hypot(pp[:, 0], pp[:, 1])
    pol = np.degrees(np.arctan2(pp[:, 1], pp[:, 0]))
    out = {"key": key, "n_nodes": int(len(vm)), "top": [], "blend_bands": {}, "floor_end": {}}
    seen = []
    for i in np.argsort(-vm):
        if len(seen) >= 12:
            break
        if any(np.linalg.norm(pp[i] - pp[j]) < 0.4 for j in seen):
            continue
        seen.append(i)
        out["top"].append([round(float(vm[i]), 1), [round(float(v), 3) for v in pp[i]], round(float(r[i]), 2),
                           round(float(pol[i]), 1)])
    zone = (r > 10.9) & (r < 13.1) & (pp[:, 2] > -0.65) & (pp[:, 2] < 0.0)
    for a, b in BANDS:
        m = zone & (pol >= a) & (pol < b)
        if m.any():
            j = np.flatnonzero(m)[np.argmax(vm[m])]
            out["blend_bands"][f"{a}-{b}"] = [round(float(vm[j]), 1), [round(float(v), 3) for v in pp[j]]]
    for nm, P in (("P1", P1), ("P0", P0)):
        m = (np.hypot(pp[:, 0] - P[0], pp[:, 1] - P[1]) <= 0.6) & (pp[:, 2] > -0.1) & (pp[:, 2] < 1.2)
        if m.any():
            j = np.flatnonzero(m)[np.argmax(vm[m])]
            out["floor_end"][nm] = [round(float(vm[j]), 1), [round(float(v), 3) for v in pp[j]]]
    return out


if __name__ == "__main__":
    for k in sys.argv[1:]:
        o = probe(k)
        print("==", o["key"], o["n_nodes"], "nodes")
        for t in o["top"]:
            print("  top", t)
        print("  blend bands", o["blend_bands"])
        print("  floor end", o["floor_end"])
