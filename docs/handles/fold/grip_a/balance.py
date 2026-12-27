"""HANDLE-GRIP: does a finished contact solve carry the load it should? The nodal forces are rebuilt from the solved displacements (K u, body by body),
so a support that holds too much shows as a force or a turning moment where the statics (loads.py) have none -> balance.json.
Also lists, for every deck behind fe.json, nodes held by two supports with different axes (a hold in y then acts along the other set's second axis).
Run after fe.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/balance.py"""
import json
import re
from pathlib import Path

import numpy as np

import fe as G
import loads as Q

HERE, CACHE = Path(__file__).resolve().parent, Path("C:/PX2work/fe_cache")
E, NU = 71700.0, 0.33
BODY = ("bone", "long link", "short link", "key", "tongue")


def nodal(X, T, U):
    """K u of straight or curved ten-node tets, N"""
    a, b = 0.5854101966249685, 0.1381966011250105
    C = np.zeros((6, 6))
    C[:3, :3] = NU
    C[np.arange(3), np.arange(3)] = 1 - NU
    C[np.arange(3, 6), np.arange(3, 6)] = (1 - 2 * NU) / 2
    C *= E / (1 + NU) / (1 - 2 * NU)
    F, dL = np.zeros_like(X), np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1.0]])
    for q in range(4):
        L = np.full(4, b)
        L[q] = a
        dN = np.vstack([(4 * L[i] - 1) * dL[i] for i in range(4)] + [4 * (L[i] * dL[j] + L[j] * dL[i]) for i, j in ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))])
        J = np.einsum("ni,enj->eij", dN, X[T])
        g = np.einsum("ni,eji->enj", dN, np.linalg.inv(J))          # dN/dx
        H = np.einsum("eni,enj->eij", U[T], g)
        e = np.stack([H[:, 0, 0], H[:, 1, 1], H[:, 2, 2], H[:, 0, 1] + H[:, 1, 0], H[:, 1, 2] + H[:, 2, 1], H[:, 0, 2] + H[:, 2, 0]], 1) @ C
        S = np.stack([e[:, [0, 3, 5]], e[:, [3, 1, 4]], e[:, [5, 4, 2]]], 1)
        np.add.at(F, T, np.einsum("eij,enj->eni", S, g) * (np.linalg.det(J) / 24)[:, None, None])
    return F


def tongue(key):
    d = np.load(CACHE / key / "fields.npz")
    X, T, U, body = (np.asarray(d[k]) for k in ("nodes", "tets", "disp", "body"))
    F = nodal(X.astype(float), T, U.astype(float))
    on = lambda i: np.isin(np.arange(len(X)), np.unique(T[body == i]))
    bore = lambda i, c: on(i) & (abs(np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) - G.F.P8 / 2) < 0.06)

    def at(m, c):
        f = F[m][:, [0, 2]].sum(0)
        return {"N_x_z": f.round(1).tolist(), "moment_about_it_Nmm": round(float(np.sum((X[m, 0] - c[0]) * F[m, 2] - (X[m, 2] - c[1]) * F[m, 0])), 1)}
    hook = on(4) & (np.hypot(X[:, 0] - Q.HOOK[0], X[:, 2] - Q.HOOK[1]) < 4.0) & (X[:, 2] < -24.0)
    held = deck_sets(key)[0]
    front = np.zeros(len(X), bool)
    front[np.array(sorted(held["FIX7"])) - 1] = True               # the key's front end, where its springs push
    k = max((q for q in Q.table() if q.startswith("knock down")), key=lambda q: Q.table()[q]["tongue"])
    s = Q.table()[k]
    h = F[hook][:, [0, 2]]
    n = G.L.unit(h.sum(0))
    p = X[hook][:, [0, 2]]
    w = h @ n                                                       # where the bar presses, seen from the side
    away = (Q.HOOK - (p * w[:, None]).sum(0) / w.sum())
    return {"statics": {"case": k, "hook_N_per_half": round(s["tongue"] / 2, 1), "A0_N_x_z": (s["A0"] / 2).round(1).tolist(), "B0_N_x_z": (s["B0"] / 2).round(1).tolist()},
            "hook_N_per_half": round(float(np.linalg.norm(h.sum(0))), 1), "press_middle_x_z": (Q.HOOK - away).round(2).tolist(), "statics_put_it_at_x_z": Q.HOOK.round(2).tolist(),
            "short_link_at_A0": at(bore(2, Q.A0), Q.A0), "short_link_at_A": at(bore(2, Q.A), Q.A), "long_link_at_B0": at(bore(1, Q.B0), Q.B0), "springs_on_the_key": at(front, X[front][:, [0, 2]].mean(0)),
            "largest_leftover_on_free_nodes_N": round(float(np.sort(np.linalg.norm(F, axis=1))[len(F) // 2]), 4)}


def deck_sets(key):
    """supports of a deck: nodes, axes, held directions"""
    f = next((CACHE / key).glob("*.inp"))
    sets, axes, dofs, on = {}, {}, {}, None
    for ln in f.read_text().split("\n"):
        if ln.startswith("*"):
            m, on = re.match(r"\*(NSET, NSET|TRANSFORM, NSET)=(FIX\d+)(.*)", ln), None
            if m:
                on = (m[1][0], m[2], m[3])
            elif ln.startswith("*BOUNDARY"):
                on = ("B", "", "")
        elif on and on[0] == "N":
            sets.setdefault(on[1], set()).update(int(q) for q in ln.split(",") if q.strip())
        elif on and on[0] == "T":
            v = [float(q) for q in ln.split(",")]
            axes[on[1]] = "TYPE=C " + ln if "TYPE=C" in on[2] or [abs(q) for q in v[3:]] != [0, 1, 0] else "global"      # turned about y: its second axis is still y, no clash with the mirror plane
        elif on and on[0] == "B" and ln.startswith("FIX"):
            n, a, _ = ln.split(",")[:3]
            dofs.setdefault(n, set()).add(int(a))
    return sets, axes, dofs


def clashes(key):
    """nodes in a support with its own axes and in another support with other axes"""
    sets, axes, dofs = deck_sets(key)
    out, names = {}, list(sets)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if axes.get(a, "global") != axes.get(b, "global") and (c := len(sets[a] & sets[b])):
                out[f"{a} / {b}"] = {"nodes": c, "axes": [axes.get(q, "global") for q in (a, b)], "dofs": [sorted(dofs.get(q, [])) for q in (a, b)]}
    return out


def main():
    r = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    o = {n: tongue(q["key"]) for n, q in r.items() if n.startswith("tongue_down")}
    o["supports_that_share_nodes_with_other_axes"] = {n: clashes(q["key"]) for n, q in r.items()}
    (HERE / "balance.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
