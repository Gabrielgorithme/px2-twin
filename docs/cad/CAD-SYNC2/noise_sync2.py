"""sync2 placement refusals (SearNeedle, M4x14) against the 12-12 sync record the reference now holds."""
import json, sys
import numpy as np
A = json.load(open("docs/cad/CAD-SYNC2/2026-12-12_sync.json"))["parts"]
B = json.load(open("data/cad_sync/records/2026-12-12_sync2.json"))["parts"]
def inst(rec, part):
    return {i["name"]: np.array(i["transform"]) for i in rec[part]["instances"]}
def ring(rec):
    P = np.array([[t[9], t[11]] for t in inst(rec, "SearNeedle").values()])
    M = np.c_[2 * P, np.ones(len(P))]; s = np.linalg.lstsq(M, (P ** 2).sum(1), rcond=None)[0]
    c = s[:2]; r = np.sqrt(s[2] + c @ c)
    return c, r, np.abs(np.linalg.norm(P - c, axis=1) - r).max(), P
out = {}
ca, ra, ea, Pa = ring(A); cb, rb, eb, Pb = ring(B)
ang = np.degrees(np.arctan2(*(Pb[0] - cb)[::-1]) - np.arctan2(*(Pa[0] - ca)[::-1]))
out["SearNeedle"] = dict(centre_sync=ca.round(4).tolist(), centre_sync2=cb.round(4).tolist(), r_sync=round(ra, 4),
                         r_sync2=round(rb, 4), fit_resid_mm=round(max(ea, eb), 5),
                         moved_mm=np.linalg.norm(Pb - Pa, axis=1).round(4).tolist(), ring_turn_deg=round(float(ang), 3))
m4 = []
ia, ib = inst(A, "M4x14"), inst(B, "M4x14")
for n in ib:
    Ra, Rb = ia[n][:9].reshape(3, 3), ib[n][:9].reshape(3, 3)
    m4.append(dict(name=n, moved_mm=round(float(np.linalg.norm(ib[n][9:] - ia[n][9:])), 5),
                   z_axis_dot=round(float(Ra[2] @ Rb[2]), 10), z_axis_dot_col=round(float(Ra[:, 2] @ Rb[:, 2]), 10)))
out["M4x14"] = m4
print(json.dumps(out, indent=1))
