"""u of the riser from the unit solves: nine dry fires in ten, highest, with ringing; the window corner, the neighbour corner, the pin holes and the worst spot of the whole part. POST-SWING's own runs and rule.
Loads and solve keys from fe.json, result back into it. Needs docs/dryfire/swing/posts (POST-SWING)."""
import json, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; W = H.parents[2]; sys.path.insert(0, str(W))
from tools.fe.twin import interpolate
from tools.fe.case import settings
from docs.dryfire.swing.posts.load import mises
P = W / "docs/dryfire/swing/posts"; F = json.loads((H / "fe.json").read_text(encoding="utf-8")); C = settings()["cache"]
new = F["solves"]; old = json.loads((P / "riser.json").read_text())
pulls = list(F["loads"]["runs_N"].values())
gets = F["loads"]["rings_riser_gets_N"]
PUSH = ("along", "post", "rear", "cushion")
RUNS = np.array([[p[k] for k in PUSH] for p in pulls])
SP = {"window corner by the body": ((-287.0, 26.0), 5.5), "neighbour window's corner": ((-278.4, 23.6), 2.6), "10 mm pin's hole": ((-330.19, 65.05), 5.5), "front 5 mm pin's hole": ((-263.07, 73.82), 3.2)}
out = {}
for shape, db in (("R6", new), ("R3", old)):
    for m in "abcd":
        if f"cushion_{m}" not in db:
            continue
        S, X, far = [], None, 0.0
        for p in PUSH:
            z = np.load(C / db[f"{p}_{m}"]["key"] / "fields.npz")
            if X is None:
                X, T = z["nodes"], z["tets"]; S.append(z["stress"] / 1000)
            else:
                v, d = interpolate(z["nodes"], z["tets"], z["stress"], X); assert all(d[np.linalg.norm(X[:, :2] - np.array(q), axis=1) < rr].max() < 0.05 for q, rr in [(list(SP.values())[w][0], 1.8) for w in dict(a=(0, 1), b=(0, 1), c=(1,), d=(1,))[m]]), 'near a judged spot'; far = max(far, float(d.max())); S.append(v / 1000)
        S = np.array(S)
        med = np.median(RUNS, 0)
        comb = lambda F: mises(np.tensordot(np.asarray(F, float), S, 1))
        # held seats: their own edge is the support's number, not the metal's
        held = ((X[:, 1] < 19.6) & (np.abs(X[:, 2] - 23) < 0.6) & (X[:, 0] > -309)) | ((X[:, 1] < 20.5) & (np.abs(X[:, 2] - 27) < 0.6) & (X[:, 0] > -309))
        per = np.array([comb(f) for f in RUNS])                      # runs x nodes, at each pull's peak
        ring = {c: comb([gets[c]["p90"], med[1], med[2], med[3]]) for c in ("riser", "free", "damped", "soft")}
        rh = comb([gets["free"]["high"], med[1], med[2], med[3]])
        e = X[T[:, :4]]; hh = np.linalg.norm(e[:, 0] - e[:, 1], axis=1); hn = np.zeros(len(X)); np.maximum.at(hn, T.ravel(), np.repeat(hh, T.shape[1]))
        r = {}
        for n, (c, rad) in list(SP.items()) + [("whole part, held seats' edges left out", (None, None))]:
            i = np.flatnonzero(~held if c is None else (np.linalg.norm(X[:, :2] - np.array(c), axis=1) < rad) & ~held)
            top = per[:, i].max(1); p9 = float(np.percentile(top, 90)); k = i[ring["riser"][i].argmax()]
            r[n] = dict(nine_in_ten=[round(p9, 1), round(p9 / 460, 3)], highest=[round(float(top.max()), 1), round(float(top.max()) / 460, 3)],
                        ringing_nine_in_ten={q: [round(float(v[i].max()), 1), round(float(v[i].max()) / 460, 3)] for q, v in ring.items()}, ringing_highest_2pct=round(float(rh[i].max()) / 460, 3), at=X[k].round(2).tolist(), mesh_mm=round(float(hn[k]), 2))
        # the ten hottest separate places
        o, seen = np.argsort(-np.where(held, 0, ring["riser"])), []
        for j in o[:60000]:
            if all(np.linalg.norm(X[j] - X[q]) > 4 for q in seen):
                seen.append(j)
            if len(seen) == 9: break
        r["hottest places, ringing"] = [[X[j].round(1).tolist(), round(float(ring["riser"][j]) / 460, 3)] for j in seen]
        hh = np.where(held, ring["riser"], 0); j = int(hh.argmax()); r["held seat's edge, not read"] = [X[j].round(1).tolist(), round(float(hh[j]) / 460, 3)]
        r["interpolation, farthest node outside, mm"] = round(far, 3)
        out[f"{shape} {m}"] = r
        print(shape, m, json.dumps(r, indent=0).replace("\n", " "), flush=True)
F["u"] = out
(H / "fe.json").write_text(json.dumps(F, indent=1) + "\n", encoding="utf-8", newline="\n")
