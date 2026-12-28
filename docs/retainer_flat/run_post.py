"""Solve named cases of post.py on Winder and write what the handoff quotes to post_results.json (--local: on this PC, behind the memory gate, small cases only).
python -m docs.retainer_flat.run_post kind:F:s:clamp[:root][:key=value,...] ..."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.retainer_flat import post
from tools import fe
from tools.fe import ccx
from tools.fe.memgate import wait_for_memory

OUT = Path(__file__).with_name("post_results.json")
_run = ccx.run_ccx


SWAP = False                                                            # pins loose in the riser: quicker, 186 s at 40 570 nodes, 356 s at 54 856


def run_ccx(inp, where="winder", timeout_s=3600.0, hint=None):      # measured 12-28: 826 s at 50 000 nodes, 1820 s at 68 000
    n = (hint or {}).get("n_nodes") or 1e5
    return _run(inp, where, timeout_s, {**(hint or {}), "expect_s": (285.0 if SWAP else 1000.0) * (n / 5e4) ** 2, "peak_gb": 3.5 * n / 1e5})


ccx.run_ccx = run_ccx


def read(r, kind, pins, pr):
    """Peak von Mises per place (MPa) and where, plus the force each pin takes and the web's peak."""
    f = r.fields()
    X, T, B, S = f["nodes"], f["tets"], f["body"], f["stress"]
    vm = ccx.von_mises(S)
    ids = [np.unique(T[B == b]) for b in range(int(B.max()) + 1)]
    p, w = ids[0], ids[1]
    rad = np.hypot(X[:, 0], X[:, 1])
    zone = {"root back": p[(X[p, 2] > 6.55) & (X[p, 2] < 12) & (X[p, 1] < 0)], "root front": p[(X[p, 2] > 6.55) & (X[p, 2] < 12) & (X[p, 1] >= 0) & (X[p, 1] < 9)],
            "post above": p[(X[p, 2] > 12) & (X[p, 2] < 30.5)], "seat": p[X[p, 2] >= 30.5], "flange below": p[(X[p, 2] <= 6.55) & (rad[p] > 2.6)], "web": w[rad[w] < 14]}
    if kind != "today":
        for i, (x, y) in enumerate(pins):
            zone[f"flange pin hole {i}"] = p[(np.hypot(X[p, 0] - x, X[p, 1] - y) < pr + 0.4) & (X[p, 2] < 6.45)]
            zone[f"web pin hole {i}"] = w[np.hypot(X[w, 0] - x, X[w, 1] - y) < pr + 0.1]
            zone[f"pin {i}"] = ids[2 + i]
    if "peeq" in f:
        pe = np.nan_to_num(f["peeq"])
        print("plastic strain, largest", pe[p].max(), X[p[pe[p].argmax()]].round(2), "nodes over 0.1 %", int((pe[p] > 1e-3).sum()), flush=True)
    return {k: [round(float(vm[i].max()), 1), X[i[vm[i].argmax()]].round(1).tolist(), round(float(S[i[vm[i].argmax()], 2]), 0)] for k, i in zone.items() if len(i)}


def pin_loads(f, kind, pr):
    """Force on each pin in s and n, N, from the shear stress on its cut at the web's face (coarse: a few percent)."""
    if kind == "today":
        return None
    X, T, B, S = f["nodes"], f["tets"], f["body"], f["stress"]
    out = []
    for i in range(2):
        el = T[B == 2 + i][:, :4]
        z = X[el][:, :, 2]
        vol = np.abs(np.linalg.det(X[el][:, 1:] - X[el][:, :1])) / 6
        slab = (z.mean(1) > 2.2) & (z.mean(1) < 2.7)                      # at the web face
        tau = S[el[slab]].mean(1)
        w = vol[slab] / vol[slab].sum()
        out.append([round(float(np.pi * pr**2 * (w * tau[:, k]).sum())) for k in (5, 4)])
    return out


def hole(f, pin, pr, cham, pe, swap, dep=0.0, fr=0.0):
    """The loaded pin hole in the flange (swap: in the web): peak at each contact edge and away from them, the mean element edge measured at that node, and the largest tension."""
    X, T, B, S = f["nodes"], f["tets"], f["body"], f["stress"]
    P = T[B == (1 if swap else 0)]
    p = np.unique(P)
    vm = ccx.von_mises(S)
    r = np.hypot(X[p, 0] - pin[0], X[p, 1] - pin[1])
    q = p[(r < pr + 0.6) & (X[p, 2] < (pe + 0.6 if swap else max(pe + 0.6, post.WEB + dep + 0.3)))]      # up to the closed end, tapered pin or not
    M = S[q][:, [[0, 3, 5], [3, 1, 4], [5, 4, 2]]]
    s1 = np.linalg.eigvalsh(M)[:, 2]
    rq = np.hypot(X[q, 0] - pin[0], X[q, 1] - pin[1]) - pr
    d1, d2 = np.hypot(rq, X[q, 2] - post.WEB + (cham if swap else -cham)), np.hypot(rq, X[q, 2] - (99 if swap else pe))

    def edge(n):
        c = X[P[(P == n).any(1)][:, :4]]
        return round(float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)])), 3)

    def top(v, k):
        i = np.nonzero(k)[0][v[k].argmax()]
        return dict(MPa=round(float(v[i]), 1), at=X[q[i]].round(2).tolist(), deg=round(float(np.degrees(np.arctan2(X[q[i], 1] - pin[1], X[q[i], 0] - pin[0])))),
                    edge_mm=edge(q[i]), to_edges_mm=[round(float(d1[i]), 2), round(float(d2[i]), 2)])
    v, out = vm[q], {}
    out["mouth edge"] = top(v, d1 < 0.15)
    if not swap:
        out["pin end"] = top(v, d2 < 0.15)
        end = post.WEB + dep                                              # the hole's flat bottom, past the pin's end
        out["wall round the pin's end"] = top(v, (np.abs(X[q, 2] - pe) < 0.6) & (X[q, 2] < end - fr) & (rq < 0.5))      # just under the surface too
        floor = X[q, 2] > end - max(fr, 0.35)                             # the whole floor corner, all the way round
        out["floor corner"], out["floor corner, largest tension"] = top(v, floor), top(s1, floor)
    for d in (0.15, 0.3, 0.5):
        out[f"over {d} mm from both edges"] = top(v, (d1 > d) & (d2 > d))
    if not swap:
        out["mouth edge, largest tension"] = top(s1, d1 < 0.15)
    out["largest tension"] = top(s1, s1 > -1e9)
    return out


def fields(key):
    """A solve's fields; straight from its folder when the script that waited for it is gone (no result.json, the solve itself is complete)."""
    try:
        return fe.load(key).fields()
    except fe.FEError:
        from docs.retainer_flat.cycle import nodes_tets
        d = Path(ccx.settings()["cache"]) / key
        X, T, B = nodes_tets(d / "retflat_new.inp")
        return dict(nodes=X, tets=T, body=B, stress=np.nan_to_num(ccx.read_frd(d / "retflat_new.frd", len(X))["STRESS"]))


def raw(spec, key):
    """Record the hole's table of a finished solve whose waiting script was stopped."""
    f, v = fields(key), {k: float(x) for k, x in (kv.split("=") for kv in spec.split(":")[5].split(","))}
    D = json.loads(OUT.read_text(encoding="utf-8"))
    D[spec] = dict(key=key, nodes=len(f["nodes"]), hole=table(f, v))
    OUT.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(D[spec], indent=1))


def table(f, v):
    """hole() with the shape read from a spec's key=value part."""
    end = v.get("pe", post.PIN_END) - v.get("lead", 0.0) - v.get("brk", 0.0) - v.get("pround", 0.0)
    return hole(f, (v["px"], v["py"]), v["pr"], v["cham"], end, v.get("swap") == 1, v["dep"], v.get("fr", 0.0))


def one(spec, where="winder"):
    a = spec.split(":")
    kind, F, sc, clamp = a[0], float(a[1]), float(a[2]), float(a[3])
    root = float(a[4]) if len(a) > 4 and a[4] else 0.6
    geo, opt = {}, {}
    if len(a) > 5 and a[5]:
        for kv in a[5].split(","):
            k, v = kv.split("=")
            if k in ("mouth", "ring", "arc", "wide", "tip", "spots", "few", "floor", "span", "end", "plastic", "h"):
                opt[k] = v == "1" if k in ("wide", "few", "plastic") else float(v)
            else:
                geo[k] = v == "1" if k in ("flat", "swap") else float(v)
    pins = post.places(geo.get("px", 7.0), geo.get("py", -5.7), geo.get("px2"))
    c = post.case(kind, F, sc, clamp, root=root, **opt, **geo)
    if where == "local":
        wait_for_memory(2.6)                                              # 2.0 to 2.2 GB measured at 50 000 to 54 000 nodes
    global SWAP
    SWAP = bool(geo.get("swap"))
    r = fe.solve(c, where=where, quiet=True, timeout_s=3600)
    row = dict(key=r.key, pins=pin_loads(r.fields(), kind, geo.get("pr", 1.5)), zones=read(r, kind, pins, geo.get("pr", 1.5)), nodes=int(r.fields()["nodes"].shape[0]), equilibrium=r.reaction_audit.get("equilibrium_ok"), warnings=r.warnings[:3])
    if opt.get("ring"):
        row["hole"] = hole(r.fields(), pins[0], geo.get("pr", 1.5), geo.get("cham", 0.0), geo.get("pe", post.PIN_END) - geo.get("lead", 0.0) - geo.get("brk", 0.0) - geo.get("pround", 0.0), geo.get("swap", False), geo.get("dep", 0.0), geo.get("fr", 0.0))
    D = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    D[spec] = row
    OUT.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(spec, r.key, row["nodes"], json.dumps(row["zones"]), row["equilibrium"], row["warnings"], flush=True)


def reread():
    """The hole's table again from the finished solves (no new solve)."""
    D = json.loads(OUT.read_text(encoding="utf-8"))
    for spec, row in D.items():
        if "hole" in row:
            g = dict(kv.split("=") for kv in spec.split(":")[5].split(","))
            v = {k: float(x) for k, x in g.items()}
            row["hole"] = table(fields(row["key"]), v)
    OUT.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["reread"]:
        sys.exit(reread())
    if sys.argv[1:2] == ["raw"]:                                          # raw SPEC KEY
        sys.exit(raw(*sys.argv[2:4]))
    for s in [a for a in sys.argv[1:] if a != "--local"]:
        try:
            one(s, "local" if "--local" in sys.argv else "winder")
        except Exception as e:  # noqa: BLE001
            print(s, "FAILED", type(e).__name__, str(e)[:400], flush=True)
