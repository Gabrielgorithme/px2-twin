"""EAR-AND-NECK: room round the lever's middle arm with 0.5 mm more on the neck's back (R25 -> 25.5, R40 -> 60).
    python docs/cad/EAR-AND-NECK/neck_room.py      -> neck_room.json
swing: least gap from the arm's back edge, eye to elbow, to every part of the 27 December mesh set over the lever's whole path (tools/pad_room.py), today and new;
trigger: tools/trigger_room.py on TRIGGER-TOUCH's trigger and its arm (new_parts.npz), and on that arm with the thicker neck. Simulated, rigid, as drawn, mm."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from docs.fe.fewer_screws import midarm as M  # noqa: E402
from tools import fe, pad_room as R, trigger_room  # noqa: E402

NEW = (0.5, 60.0)
_T = np.array(json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["PlateMidarmV2"]["instances"][0]["transform"])


def to_b(p):
    return np.asarray(p, float) @ _T[:9].reshape(3, 3) + _T[9:12]


def arc(c, p, q, n):
    c = np.array(c)
    a, b = (np.arctan2(*(np.array(v) - c)[::-1]) for v in (p, q))
    b += 2 * np.pi * round((a - b) / (2 * np.pi))
    t = np.linspace(a, b, n)
    return c + np.hypot(*(np.array(p) - c)) * np.c_[np.cos(t), np.sin(t)]


def edge(w, r40):
    s, j, k, c = M.back(w, r40)
    return np.vstack([arc(M.C25, s, j, 40), arc(c, j, k, 70)])


def swing():
    F0, E = R.frames(*R._PATH[-1]), {"today": edge(0.0, M.R40), "new": edge(*NEW)}
    flat = lambda p: to_b(np.c_[p, np.zeros(len(p))])[:, [0, 2]]  # noqa: E731
    W, best = flat(E["new"]), {}
    for n, t in R.mesh_parts("px2_2026-12-27").items():
        if any(k in n for k in ("Midarm", "M3x8", "3x27")):             # itself, its own screws and pin
            continue
        k = R.group(n)
        k = k if k in F0 else "static"
        way = np.vstack([R.xf(R.xf(W, F0["midarm"], F["midarm"]), F[k], F0[k]) for F in (R.frames(*q) for q in R.poses(4.0))])[::3]
        # the eye is 2.5 thick per half; the full plate reaches 5.95 at its full outline and 6.45 set back 0.5 by its outer round (the full outline is used there too)
        for y0, y1 in ((0, 2.55), (2.55, 5.95), (5.95, 6.5)):
            q = R.sample(t, y0, y1, way, 5.0)
            if not len(q):
                continue
            for rx, tl in R.poses(1.0):
                F = R.frames(rx, tl)
                tree = cKDTree(R.xf(R.xf(q[:, [0, 2]], F0[k], F[k]), F["midarm"], F0["midarm"]))
                for w, e in E.items():
                    e = e if y0 == 0 else e[e[:, 0] > -47.7]
                    d, _ = tree.query(flat(e))
                    i = int(d.argmin())
                    row = best.setdefault(n, {}).get(w)
                    if row is None or d[i] < row["mm"]:
                        best[n][w] = {"mm": round(float(d[i]), 2), "arm_x_y": e[i].round(1).tolist(), "rear_pin_x": round(float(rx), 1), "tilt_deg": round(float(tl), 1)}
    return dict(sorted(((n, v) for n, v in best.items() if v["new"]["mm"] < 4), key=lambda q: q[1]["new"]["mm"]))


def skin(row):
    """Triangles of a solved half in frame B; each face with its mid-side nodes, so the arcs are followed. Coarser than his CAD: reads the toe 0.07 low, today and new alike."""
    f = fe.load(json.loads(M.NECK.read_text(encoding="utf-8"))[row]["key"]).fields()
    X, T = f["nodes"], f["tets"]
    a = np.sort(T[:, [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]].reshape(-1, 3), axis=1)
    a, n = np.unique(a, axis=0, return_counts=True)
    a = a[n == 1]
    e = {}
    for i, j, m in ((0, 1, 4), (1, 2, 5), (0, 2, 6), (0, 3, 7), (1, 3, 8), (2, 3, 9)):          # CalculiX's order of the mid-side nodes
        e.update(zip(map(tuple, np.sort(T[:, [i, j]], axis=1).tolist()), T[:, m].tolist()))
    m = np.array([[e[p, q], e[q, r], e[p, r]] for p, q, r in a.tolist()])
    assert np.linalg.norm(X[m[:, 0]] - (X[a[:, 0]] + X[a[:, 1]]) / 2, axis=1).max() < 0.35, "mid-side nodes in another order"
    q = np.vstack([np.c_[a[:, 0], m[:, 0], m[:, 2]], np.c_[m[:, 0], a[:, 1], m[:, 1]], np.c_[m[:, 2], m[:, 1], a[:, 2]], m])
    return to_b(X)[q]


def trigger():
    new = {k: v for k, v in np.load(ROOT / "docs/cad/TRIGGER-TOUCH/new_parts.npz").items()}
    full = {k: v for k, v in R.mesh_parts("px2_2026-12-27").items() if "TriggerReleaseBlock" in k}
    trig = full | {k: v for k, v in new.items() if "Trigger" in k}
    arms = {k: v for k, v in new.items() if "Midarm" in k}
    both = lambda t: {k: t * ([1, 1, 1] if "_M" not in k else [1, -1, 1]) for k in arms}  # noqa: E731
    out = {}
    for w, a in (("thin neck, TRIGGER-TOUCH's triangles", arms), ("thin neck, solved shape", both(skin("half:snap:2.6:0.2"))), ("new neck, solved shape", both(skin("half+0.5+60:snap:2.6:0.2")))):
        r = trigger_room.room(trig | a)
        out[w] = {"at the rear stop": {z: round(v[0.0], 2) for z, v in r.items()}, "needed": trigger_room.NEED, "faults": trigger_room.faults(r)}
    return out


if __name__ == "__main__":
    out = {"label": "simulated, rigid, as drawn, mm", "trigger": trigger(), "swing": swing()}
    (HERE / "neck_room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["trigger"]), *(f"{k} {v['today']['mm']} -> {v['new']['mm']}" for k, v in out["swing"].items()), sep="\n")
