"""DECK-HITS: what the string's taps in ordinary shots do to OutPlateV2's top strip, both ends of its slot, and the front lock. -> strength.json

    python -m docs.deck_hits.strength [workers]

Hits: STRING-FRONT's 53 runs (docs/string_front/study.py, npz in scratch/settle/string_front), every push at |y| 11.5, one plate takes half.
Strip: DRYFIRE-HITS' beam (docs/dryfire/hits/parts.py), 1 % damping, exact step by step per mode, 40 ms of ringing added after the run; its still give is checked against plate_fe.py.
Slot's ends: plate_fe's stress tensors node by node, as moment and shear force of the strip just beside the spot (least squares over its still loads).
Top strip: the beam's bending all along (bottom edge), and on the top edge the string's own press added at the moment of the hit, from the FE under the load.
Cocking (cocking.json) goes once per shot in front of the taps. leans(): lean.py's five repeats with the string leaning, on the plate's edge, and other damping.
Fatigue: STRING-FRONT's counting (rainflow on the spot's own signed history, life_7075: 338 MPa from 0 to max at 25 000 cycles, rule 24). u_fatigue: factor on stress that
5000 shots x 5 may have, turned over; 1 = just spent. Simulated on assumed inputs, elastic; the string was pushed off a plate that does not give: on the high side."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache, partial
from pathlib import Path

import numpy as np

from docs.string_front.strength import damage, life_7075, SCR, SHOTS, SW

HERE = Path(__file__).resolve().parent
ST, HALF, TAIL, DT = 2, 0.5, 40_000, 1e-6
SLOPE = 1 / 0.143
LOW = 0.003  # damping of a strip that is one piece with its plate, if the joints and the liner on its inner face damp nothing (assumed)
CUT = {"slot's rear end": -162.0, "slot's front end": -19.0}  # x of the strip's section whose moment and shear carry the spot


@lru_cache(1)
def beam():
    from docs.dryfire.hits import behind, parts

    return parts.Beam(behind.part(behind.scene(), "SliderBody_OutPlateV2#1"), -182, 2, parts.AL7, hold=(-182, 2))


@lru_cache(1)
def side_beam():
    """The same strip bending outward (y): 2 mm wide all along, so I = A w2 / 12."""
    from docs.dryfire.hits import behind, parts

    up, w = parts.section, 2e-3
    try:
        parts.section = lambda m, x: (lambda A: (A, A * w * w / 12, A * w / 6))(up(m, x)[0])
        return parts.Beam(behind.part(behind.scene(), "SliderBody_OutPlateV2#1"), -182, 2, parts.AL7, hold=(-182, 2))
    finally:
        parts.section = up


def moments(b) -> tuple[np.ndarray, np.ndarray]:
    """Per mode: bending moment at each piece's middle, N m (rows), and the pieces' middles, mm."""
    return b.B * b.sec[:, 2][:, None], (b.x[1:] + b.x[:-1]) / 2 * 1e3


def cut(b, x: float) -> np.ndarray:
    """Moment and shear (its slope over 4 pieces) at x per mode, 2 x modes."""
    M, xm = moments(b)
    k = np.argsort(np.abs(xm - x))[:5]
    p = np.polyfit((xm[k] - x) * 1e-3, M[k], 1)
    return np.stack([p[1], p[0]])


def ring(b, at: np.ndarray, f: np.ndarray, damp: float = 0.01) -> np.ndarray:
    """Modes' size at every step under the pushes f (up +) at x = at (m); each mode exact for a push constant over a step."""
    from scipy.signal import lfilter

    i = np.clip(np.round((at - b.x[0]) / (b.x[1] - b.x[0])).astype(int), 0, len(b.x) - 1)
    Q = np.empty((len(f), len(b.w2)))
    for m, w2 in enumerate(b.w2):
        w, z = np.sqrt(w2), damp
        wd, e = w * np.sqrt(1 - z * z), np.exp(-z * w * DT)
        c, s = np.cos(wd * DT), np.sin(wd * DT)
        r = z * w / wd
        b1, b2 = (1 - e * (c + r * s)) / w2, (e * e + e * (r * s - c)) / w2
        Q[:, m] = lfilter([0, b1, b2], [1, -2 * e * c, e * e], b.V[2 * i, m] * f)
    return Q


def still(b, x: float, f: float) -> np.ndarray:
    return b.V[2 * int(np.abs(b.x * 1e3 - x).argmin())] * f / b.w2


@lru_cache(4)
def spots(mesh: str, kind: str = "down") -> dict:
    """Per slot end: nodes' tensors per N m and per N of the strip's moment and shear, how well they repeat the FE, and the FE's own numbers."""
    from docs.deck_hits.plate_fe import NOSE, REAR
    from tools import fe

    b, F0 = (beam(), -100.0) if kind == "down" else (side_beam(), 100.0)
    db = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"][mesh]
    out = {}
    for name, c, r, use in (("slot's rear end", REAR, 2.5, lambda x: x > -145), ("slot's front end", NOSE, 5.0, lambda x: x < -30)):
        ns = [n for n in db if n.startswith(kind) and use(-float(n.split("_")[1]))]
        A, T, ref = [], [], None if kind == "down" else spots(mesh)[name]["X"]
        for n in ns:
            f = fe.load(db[n]["fe_key"]).fields()
            X, s = np.asarray(f["nodes"], float), np.asarray(f["stress"], float)
            k = np.hypot(X[:, 0] - c[0], X[:, 2] - c[2]) < r
            if ref is None:
                ref = X[k]
            from scipy.spatial import cKDTree
            d, i = cKDTree(X[k]).query(ref)
            T.append(s[k][i])
            A.append(cut(b, CUT[name]) @ still(b, -float(n.split("_")[1]), F0))
        A, T = np.array(A), np.array(T)
        F, *_ = np.linalg.lstsq(A, T.reshape(len(A), -1), rcond=None)
        F = F.reshape(2, -1, 6)
        fit = np.einsum("nk,kpc->npc", A, F)
        top = [(float(vm(t).max()), float(vm(q).max())) for t, q in zip(T, fit)]
        lead = sorted({int(i) for t in T for i in np.argsort(vm(t))[-15:]}) if kind == "down" else list(range(len(ref)))
        if kind == "down" and mesh == "mesh 1":  # both edges of the plate's thickness too: where a side push adds most
            for y in (10.5, 12.5):
                e = np.flatnonzero(np.abs(ref[:, 1] - y) < 0.05)
                lead = sorted({*lead, *(int(i) for t in T[:, e] for i in e[np.argsort(vm(t))[-10:]])})
        out[name] = dict(F=F[:, lead], X=ref[lead], check={n: [round(v, 1) for v in t] for n, t in zip(ns, top)})
    return out


def vm(s: np.ndarray) -> np.ndarray:
    a, b, c, d, e, f = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((a - b)**2 + (b - c)**2 + (c - a)**2) + 3 * (d * d + e * e + f * f))


def press() -> float:
    """MPa per N: what the string's press adds on the top edge right under it, over the beam's bending there (FE, highest of the places)."""
    b = beam()
    db = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]["mesh 1"]
    M, xm = moments(b)
    o = []
    for n, r in db.items():
        x = -float(n.split("_")[1])
        if n.startswith("down") and -145 < x < -30:
            o.append((r["under_load_MPa"] - abs(np.interp(x, xm, b.B @ still(b, x, -100.0))) * 1e-6) / 100)
    return max(max(o), 0.0)


def history(name: str, again: bool = False, tail: int = TAIL) -> tuple:
    """again: lean.py's repeat of the run."""
    z = np.load(SCR / (("lean_" if again else "") + SW.slug(name) + ".npz"))
    r, h = z["rows"], z["hits"][:, ST]
    n = int(z["n"] if again else len(z["h"])) + tail
    at, f = np.full(n, -0.1), np.zeros(n)
    k = h[:, 2] > 0
    at[r[k]], f[r[k]] = h[k, 3], -h[k, 1] * HALF
    return at, f


def side_give() -> dict:
    b = side_beam()
    c = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]["mesh 1"]
    at = lambda x: 2 * int(np.abs(b.x * 1e3 - x).argmin())  # noqa: E731
    return {n: [r["moves_um"], round(float(abs(b.V[at(-float(n.split("_")[1]))] @ still(b, -float(n.split("_")[1]), 100.0)) * 1e6), 1)] for n, r in c.items() if n.startswith("side")}


def leaning(name: str, n: int) -> np.ndarray:
    """Side push on one plate, N outward per step, from the string's slopes at |y| 11.5 (lean.py)."""
    z = s = np.load(SCR / f"lean_{SW.slug(name)}.npz")
    r, h = z["rows"], z["hits"][:, ST]
    k = h[:, 2] > 0
    q = s["slope"][np.minimum(np.round(r[k] / int(s["every"])).astype(int), len(s["slope"]) - 1)]
    f = np.zeros(n)
    f[r[k]] = (h[k, 1] * q[:, 0] + h[k, 0] * q[:, 1]) * HALF
    return f


def one(name: str, lean: bool = False, edge: float = 1.0, turn: float = 1.0, damp: float = 0.01, again: bool = False) -> tuple[str, dict]:
    """lean: with the side push of a leaning string. edge: factor on the slot ends' stress for a string on the plate's outer edge. turn: factor on the side push."""
    b = beam()
    at, f = history(name, again, int(TAIL * max(1.0, 0.01 / damp)))
    Q = ring(b, at, f, damp)
    cock = json.loads((HERE / "cocking.json").read_text(encoding="utf-8"))["places"]
    before = lambda k: np.array([0.0, cock[k]["pull"], cock[k]["push"], 0.0])  # noqa: E731  cocking, once per shot
    if lean:
        g = leaning(name, len(f)) * turn
        bs = side_beam()
        Qs = ring(bs, at, g, damp)
    rec = dict(hardest_push_one_plate_N=round(float(-f.min()), 1), at_x_mm=round(float(at[f.argmin()] * 1e3), 1), impulse_mNs=round(float(-f.sum() * 1e-3), 2))
    for n, s in spots("mesh 1").items():
        w = Q @ cut(b, CUT[n]).T
        ws = Qs @ cut(bs, CUT[n]).T if lean else None
        best = (0.0, 0.0, 0)
        # a node's stress is linear in (moment, shear): signed by its largest principal direction along the strip
        for j in range(s["F"].shape[1]):
            t = w @ s["F"][:, j] * edge
            if lean:
                t = t + ws @ spots("mesh 1", "side")[n]["F"][:, j]
            v = vm(t) * np.sign(t[:, 0] + t[:, 1] + t[:, 2])
            if np.abs(v).max() > 0.9 * best[1]:
                d = damage(np.r_[before(n), v], life_7075)
                best = (max(best[0], d[0]), max(best[1], d[1]), max(best[2], d[2]))
        rec[n] = best
    M, xm = moments(b)
    k = np.flatnonzero((xm > -160) & (xm < -14))
    S = (Q[::2] @ b.B[k].T) * 1e-6
    if lean:  # the corner where both bendings pull together
        rec["hardest_side_push_N"] = round(float(np.abs(g).max()), 1)
        side = (Qs[::2] @ bs.B[k].T) * 1e-6
        S = np.where(np.abs(S + side).max(0) > np.abs(S - side).max(0), S + side, S - side)
    p = press()
    lead = np.argsort(np.abs(S).max(0))[-6:]
    d = [damage(np.r_[before("top strip"), S[:, i]], life_7075) for i in lead]
    rec["top strip, lower edge"] = tuple(max(q[i] for q in d) for i in range(3))
    rec["strip_worst_x_mm"] = round(float(xm[k[lead[-1]]]), 1)
    # the top edge is squeezed when the strip bends down, and by the string; every push is given to every piece within 3 mm of it
    d = []
    for i in range(len(k)):
        on = np.abs(at[::2] * 1e3 - xm[k[i]]) < 3
        if on.any() and (f[::2][on] < -1).any() or i in lead:
            d.append(damage(np.r_[before("top strip"), -S[:, i] + np.where(on, f[::2] * p, 0.0)], life_7075))
    rec["top strip, under the string"] = tuple(max(q[i] for q in d) for i in range(3))
    rec["strip_moves_mm"] = round(float(np.abs(Q[::4] @ b.V[::2].T).max() * 1e3), 3)
    return name, json.loads(json.dumps(rec, default=float))


SPOTS = ("top strip, lower edge", "top strip, under the string", "slot's rear end", "slot's front end")
NEAR = ("186", "188", "190", "192", "194")
GROUPS = {"190 gr and 186 to 194": lambda n: n[:3] in NEAR and "E35" not in n and "," not in n, "all bolts 154 to 400 gr, E 37 and 35": lambda n: not n.startswith("draw") and "," not in n,
          "18 input sets, 190 gr": lambda n: n.startswith("draw"), "190 gr, wall 1e5": lambda n: "1e5" in n, "190 gr, wall 1e7": lambda n: "1e7" in n}


def u(D: float) -> float:
    return float((D * SHOTS)**(1 / SLOPE))


def edge_factor() -> float:
    """Slot ends' stress with the string on the outer 0.4 mm of the plate, over the whole width (FE); the higher of both places and both ends, at least 1.
    While those two solves are missing, by hand: 100 N at 0.8 mm off the middle is 80 N mm, shared by the two ends 40 / (0.25 x 3.9 x 2^2) = 10 MPa of shear in the strip, 17 as
    von Mises, against 110 to 567 of bending: 1.2 % on 110. 1.05 is used."""
    c = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]["mesh 1"]
    if not {"edge_100", "edge_43"} <= set(c):
        return 1.05
    return max(1.0, *(c[f"edge_{x}"][k] / c[f"down_{x}"][k] for x in (100, 43) for k in ("slot_end_MPa", "nose_MPa")))


def leans() -> dict:
    """lean.py's repeats of the hardest runs with the string leaning: as it leans, on the plate's edge as well, with twice the side push, and with less and more damping."""
    from docs.deck_hits.lean import RUNS

    e = edge_factor()
    out = dict(edge_factor=round(e, 3))
    for n in RUNS:
        for v, kw in {"straight": {}, "leaning": dict(lean=True), "leaning, on the edge": dict(lean=True, edge=e), "leaning, side push x 2": dict(lean=True, edge=e, turn=2.0),
                      "leaning, on the edge, damping 0.3 %": dict(lean=True, edge=e, damp=0.003), "leaning, on the edge, damping 3 %": dict(lean=True, edge=e, damp=0.03)}.items():
            r = one(n, again=True, **kw)[1]
            out.setdefault(n, {})[v] = {k: [round(r[k][1], 1), round(u(r[k][0]), 3)] for k in SPOTS} | ({"hardest_side_push_N": r["hardest_side_push_N"]} if "hardest_side_push_N" in r else {})
            print(n, "|", v, out[n][v], flush=True)
    return out


def groups(runs: dict) -> dict:
    s = {}
    for g, pick in GROUPS.items():
        rs = [r for n, r in runs.items() if pick(n)]
        for sp in SPOTS:
            D, top = np.array([r[sp][0] for r in rs]), np.array([r[sp][1] for r in rs])
            s.setdefault(g, {})[sp] = dict(runs=len(rs), peak_MPa=[round(float(np.median(top)), 1), round(float(top.max()), 1)], u_yield_worst=round(float(top.max()) / 460, 3), u_fatigue_mean_shot=round(u(D.mean()), 3), u_fatigue_worst_run_every_shot=round(u(D.max()), 3),
                                           worst_run=[n for n in runs if pick(n)][int(D.argmax())])
        s[g]["push on one plate, N"] = [round(float(q), 1) for q in (np.median([r["hardest_push_one_plate_N"] for r in rs]), max(r["hardest_push_one_plate_N"] for r in rs))]
    return s


def main() -> None:
    db = json.loads((HERE.parent / "string_front" / "runs.json").read_text(encoding="utf-8"))
    names = [n for n in db if isinstance(db[n], dict) and not n.startswith("check") and db[n]["guide"]]
    with ProcessPoolExecutor(int(sys.argv[1]) if sys.argv[1:] else 3) as ex:
        runs = dict(ex.map(one, names))
        rings = dict(ex.map(partial(one, damp=LOW), names))
    s, low = groups(runs), groups(rings)
    b = beam()
    chk = {n: dict(fe_um=r["moves_um"], beam_um=round(float(abs(b.V[2 * int(np.abs(b.x * 1e3 + float(n.split("_")[1])).argmin())] @ still(b, -float(n.split("_")[1]), -100.0)) * 1e6), 1))
           for n, r in json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]["mesh 1"].items() if n.startswith("down")}
    out = dict(label="simulated on assumed inputs, elastic; per spot [damage per shot, highest MPa, swings larger than it]; peak_MPa: median and highest run", first_mode_Hz=round(float(np.sqrt(b.w2[0]) / 2 / np.pi)), press_MPa_per_N=round(press(), 3),
               beam_against_fe=chk, slot_ends_fe_against_fit={n: v["check"] for n, v in spots("mesh 1").items()}, side_fe_against_fit={n: v["check"] for n, v in spots("mesh 1", "side").items()}, side_give_fe_against_beam_um=side_give(),
               leaning_MPa_and_u_fatigue=leans(), summary=s, **{f"summary, damping {LOW:.1%}": low}, runs=runs)
    (HERE / "strength.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in out if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
