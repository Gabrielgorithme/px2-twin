"""STRING-FRONT: what the string's touches in a shot do to the bolt guide. -> strength.json

    python -m docs.string_front.strength [workers]

Every run of study.py's `shots` and `draws` is replayed on GUIDE-HOLD's two beams as PLATE-CAD and GUIDE-LUG do it (lugs with play, both spring fits), and the bar's
bending and the front lug's push are put on GUIDE-LUG's FE fields of today's guide (foot20, mesh 1), node by node. The guide rings after a touch, so the
stress goes both ways: cycles are counted (rainflow) on every spot's own history, signed by its stress along the bow.
Fatigue, 6061-T6: MIL-HDBK-5's smooth-bar curve, log10 N = 20.68 - 9.84 log10(Smax (1 - R)^0.63), ksi, x 0.85 for a machined face (quoted from memory, assumed): 264 MPa from 0 to
max at 25 000 cycles, the project's value (docs/dryfire/holder/shot.py). u_fatigue: the factor on stress that 5000 shots x 5 may have, turned over: 1 = just spent. No endurance limit taken.
Needs scratch/gh_branch and scratch/settle/guide_glue as GUIDE-LUG's strength.py says. Simulated on assumed inputs, elastic."""
from __future__ import annotations

import importlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
G = importlib.import_module("docs.cad.GUIDE-LUG.strength")
P, L, S = G.P, G.L, G.S
from docs.string_front.study import SCR, W as SW  # noqa: E402

FOOT, SHOTS, KSI = "foot20", 25_000, 6.894757
PLAYS, FITS = (0.05, 0.15), ("cad", "mw")
SMALL = 5.0  # MPa: smaller swings are not counted


def life(top: np.ndarray, low: np.ndarray) -> np.ndarray:
    """Damage of cycles between low and top, MPa. Below R -1 the curve is held at its R -1 value on the larger side."""
    a = np.maximum(top, 1e-9)
    R = np.clip(low / a, -1.0, 0.99)
    a = np.where(-low > top, (top - low) / 2, a)  # more push than pull: taken as fully reversed
    R = np.where(-low > top, -1.0, R)
    s = a * (1 - R)**0.63 / 0.85 / KSI
    return 10.0**(9.84 * np.log10(np.maximum(s, 1e-3)) - 20.68)


def rainflow(y: np.ndarray) -> np.ndarray:
    """Cycles (top, low, count) of a history, ASTM E1049's three points; the rest as halves."""
    d = np.diff(y)
    y = np.r_[y[0], y[1:-1][d[:-1] * d[1:] < 0], y[-1]]
    out, st = [], []
    for v in y:
        st.append(float(v))
        while len(st) >= 3:
            x, w = abs(st[-1] - st[-2]), abs(st[-2] - st[-3])
            if x < w:
                break
            if w > SMALL:
                out.append((max(st[-2], st[-3]), min(st[-2], st[-3]), 0.5 if len(st) == 3 else 1.0))
            st = [st[-2], st[-1]] if len(st) == 3 else [*st[:-3], st[-1]]
    out += [(max(a, b), min(a, b), 0.5) for a, b in zip(st, st[1:]) if abs(a - b) > SMALL]
    return np.array(out).reshape(-1, 3)


def damage(y: np.ndarray) -> tuple[float, float, int]:
    """Damage per shot, highest stress, cycles over half of it."""
    c, top = rainflow(y), float(np.abs(y).max())
    return (float((life(c[:, 0], c[:, 1]) * c[:, 2]).sum()), top, int((c[:, 0] - c[:, 1] > top).sum())) if len(c) else (0.0, top, 0)


class Tap:
    """Stands where replay() multiplies the movement by the web's matrix (GUIDE-LUG's Tap, the whole bar)."""
    __array_ufunc__ = None

    def __init__(self, h, gap):
        from docs.dryfire.guide_hold import hold

        self.x, self.B, self.S, self.gap, self.tie, self.o = (h.x[1:] + h.x[:-1]) / 2 * 1e3, h.Bg, h.S, gap, hold.K_TIE, []
        self.n, self.T = getattr(h.W, "n", None) or len(h.W), self

    def __rmatmul__(self, Q):
        u = Q @ self.S[1]
        f = -self.tie * (np.maximum(u - self.gap, 0) - np.maximum(-u - self.gap, 0))
        self.o.append(np.c_[f, Q @ self.B.T * 1e-6])
        return np.zeros((len(Q), max(self.n, 1)))


def worst(c: dict, b: np.ndarray, f: np.ndarray) -> tuple[float, float, int]:
    """Largest damage over the nodes that lead in bending, push up or push down."""
    lead = {int(i) for n in ("m", "up", "down") for i in np.argsort(L.vm(c[n]))[-4:]}
    best = (0.0, 0.0, 0)
    for i in lead:
        s = (b / c["sm"])[:, None] * c["m"][i] + np.abs(f)[:, None] / 100 * np.where(f[:, None] >= 0, c["down"][i], c["up"][i])
        d = damage(L.vm(s) * np.sign(s[:, 0]))
        best = (max(best[0], d[0]), max(best[1], d[1]), max(best[2], d[2]))
    return best


def one(name: str) -> tuple[str, dict]:
    from docs.dryfire.guide_hold import hold

    f = np.load(SCR / (SW.slug(name) + ".npz"))
    z = {k: f[k] for k in ("rows", "hits")}
    fe_, step = G.shape_fields(FOOT, 1.0), G.step_fields(FOOT, 1.0)
    out = {}
    for fit in FITS:
        q = json.loads((P.OUT / f"fit_{fit}.json").read_text(encoding="utf-8"))
        L.HERE = P.OUT
        h = hold.Held(hold.Shape(screws=L.LUG_X, lugs=(), deeper=S.DEEPER, front=(2e8, 2 * q["turning_spring_Nm_per_rad"], q["web_over_strip_stiffness"])), screws_play=True)
        K = L.fields(h)
        g = hold.pushes(z, h)
        own = hold.guide_section(S.DEEPER)[:, 2] * 1e9
        for play in PLAYS:
            h.W = Tap(h, play * 1e-3)
            r = L.replay(h, g, play, K)
            d = np.concatenate(h.W.o)
            push, b = d[:, 0], d[:, 1:]
            w = b * (own / G.W_BAR)
            rec = dict(step=max(worst(c, G.bending(h.W.x, w, [x])[:, 0], push) for x, c, _ in step))
            e = G.bending(h.W.x, w, (*fe_["ends"], G.MID))
            rec["front lug"] = max(worst(fe_[n], e[:, j], push) for j, n in enumerate(("nodes", "nodes", "lug")))
            j = np.argsort(np.abs(b).max(0))[-6:]
            rec["bar"] = max(damage(b[:, i]) for i in j) + (round(float(h.W.x[j[-1]]), 1),)
            out[f"{fit}, play {play}"] = dict(rec, rear_lug_MPa=r["lug rear, MPa"], rear_pocket_MPa=r["pocket rear, MPa"], front_pocket_MPa=r["pocket front, MPa"], web_MPa=r.get("strip bending, MPa"),
                                              front_lug_push_N=float(np.abs(push).max()), lift_mm=r["guide's front end lifts, mm"])
    return name, json.loads(json.dumps(out, default=float))


def main() -> None:
    db = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
    names = [n for n in db if isinstance(db[n], dict) and not n.startswith(("check", "190 gr,"))]
    out = json.loads((HERE / "strength.json").read_text(encoding="utf-8")) if (HERE / "strength.json").is_file() else {}
    runs = out.get("runs", {})
    with ProcessPoolExecutor(int(sys.argv[1]) if sys.argv[1:] else 2) as ex:
        for n, r in ex.map(one, [n for n in names if n not in runs]):
            runs[n] = r
            print(n, {k: [round(v, 3) for v in r["cad, play 0.05"][k][:2]] for k in ("step", "front lug", "bar")}, flush=True)
    s = {}
    for grp, pick in (("190 gr and 186 to 194", lambda n: n[:3] in ("190", "186", "188", "192", "194")), ("154 gr", lambda n: n.startswith("154")), ("250 gr", lambda n: n.startswith("250")),
                      ("400 gr", lambda n: n.startswith("400")), ("draws, 190 gr", lambda n: n.startswith("draw"))):
        for spot in ("step", "front lug", "bar"):
            v = [(max(r[k][spot][0] for k in r), max(r[k][spot][1] for k in r)) for n, r in runs.items() if pick(n)]
            if v:
                D, M = np.array(v).T
                s.setdefault(grp, {})[spot] = dict(runs=len(v), peak_MPa=[round(float(np.median(M)), 1), round(float(M.max()), 1)], u_fatigue_mean_shot=round(float((D.mean() * SHOTS)**(1 / 9.84)), 3),
                                                   u_fatigue_worst_run_every_shot=round(float((D.max() * SHOTS)**(1 / 9.84)), 3))
    out = dict(label="simulated on assumed inputs, elastic; per spot [damage per shot, highest MPa, swings larger than it]; peak_MPa: median and highest run; higher of the fits and plays", summary=s, runs=runs)
    (HERE / "strength.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
