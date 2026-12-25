"""STRING-SWING: runs of model.py, 60 ms each. One record per case in runs.json (a record there is not run again).

    python -m docs.dryfire.swing.study check | one | draws | cords | nearby      groups; no argument: all

Needs numba in scratch/settle/nb and scratch/settle/case_t5.pkl, as docs/dryfire/settle/study.py says.
`check`  settle's own model against this one with every addition off.
`one`    the likely case (EA 313 kN, loss 0.05) with one input changed at a time, contact on; three runs with it off.
`draws`  30 sets of inputs drawn at random over their ranges (SPAN), cord at rule 28's EA 313 kN; each run with and without contact.
`cords`  the softer and stiffer cord.
`nearby` the likely case with the string 0.01 mm higher or lower at the nut, a change nobody could measure: how far the second swing scatters by itself.
Per side, N, ms, mm. Simulated on assumed inputs."""
from __future__ import annotations

import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.settle import study as S  # puts numba on the path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "runs.json"
SCR = S.SCR / "swing"
OFF = dict(guide=False, deck=False)
FIRST = 12.0  # ms: the end of the first swing
COL = dict(cable=8, string_nock=9, string_cam=10, axle=11, limb_end=12)
# what each input may be. Loss: fibre 0.02 to a generous 0.1 (settle README 4), flat from 50 to 500 000 rad/s here (settle's wider range allows 0.055 at most). Bearing friction, knob, axle spring: settle's own bounds.
# String height: drawn 24.985, CAD sketch 25.389, 24.93 at the latch. Wall: see model.Swing. Air: cylinder 0.9 to 1.3.
SPAN = dict(eta=(0.02, 0.08), mu_bearing=(0.0025, 0.15), k_post=(1.4e7, 3e7), k_pin=(3e7, 1e8), k_wall=(1e5, 1e7),
            zeta_wall=(0.05, 0.5), mu_wall=(0.05, 0.3), r_str=(0.9475e-3, 1.4225e-3), z_nut=(24.93e-3, 25.39e-3), z_cam=(25.39e-3, 25.51e-3), cd=(0.9, 1.3))
LOG = ("eta", "k_post", "k_pin", "k_wall", "mu_bearing")
BASE = S.BEST | dict(case="t5")
WIDE = dict(prony_lo_s=2e-6, prony_hi_s=2e-2)


def draws(n: int = 30) -> dict[str, dict]:
    """Latin hypercube, fixed seed."""
    rng = np.random.default_rng(1225)
    u = {k: (rng.permutation(n) + rng.random(n)) / n for k in SPAN}
    out = {}
    for i in range(n):
        kw = {k: float(a * (b / a) ** u[k][i] if k in LOG else a + (b - a) * u[k][i]) for k, (a, b) in SPAN.items()}
        out[f"draw {i:02d}"] = BASE | WIDE | kw
        out[f"draw {i:02d}, no contact"] = BASE | WIDE | kw | OFF
    return out


GROUPS: dict[str, dict[str, dict]] = {
    "one": {"likely": BASE, "likely, no contact": BASE | OFF, "likely, no guide, deck only": BASE | dict(guide=False), "likely, no contact, air or height": BASE | OFF | dict(cd=0.0, g=0.0, z_nut=25.51e-3),
            "half step": BASE | dict(dt=0.025e-6), "string pieces 1.7 mm": BASE | dict(h_cord=1.7e-3, dt=0.035e-6), "string pieces 1.25 mm": BASE | dict(h_cord=1.25e-3, dt=0.025e-6),
            "half step, no contact": BASE | OFF | dict(dt=0.025e-6), "string pieces 1.25 mm, no contact": BASE | OFF | dict(h_cord=1.25e-3, dt=0.025e-6),
            "wall 1e5": BASE | dict(k_wall=1e5), "wall 1e7": BASE | dict(k_wall=1e7), "wall friction 0.05": BASE | dict(mu_wall=0.05), "wall friction 0.3": BASE | dict(mu_wall=0.3),
            "wall without loss": BASE | dict(zeta_wall=0.0), "bare string": BASE | dict(r_str=0.9475e-3), "string at the CAD sketch's height": BASE | dict(z_nut=25.389e-3, z_cam=25.389e-3),
            "no air": BASE | dict(cd=0.0), "loss 0.02": BASE | dict(eta=0.02), "loss 0.08": BASE | WIDE | dict(eta=0.08), "limb loss 0.05": BASE | dict(eta_limb=0.05, dt=0.02e-6),
            "bearing friction 0.15": BASE | dict(mu_bearing=0.15), "two sides, one limb 5 % softer": BASE | dict(nside=2, ei2=0.95)},
    "draws": draws(),
    "cords": {f"EA {e}, loss {q}{t}": BASE | WIDE | dict(ea=e * 1e3, eta=q) | o for e, q in ((272, 0.05), (272, 0.08), (340, 0.02), (340, 0.05)) for t, o in (("", {}), (", no contact", OFF))},
    "nearby": {f"nut {1e3 * d:+.0f} um{t}": BASE | dict(z_nut=24.985e-3 + d * 1e-3) | o for d in (-0.02, -0.01, 0.01, 0.02) for t, o in (("", {}), (", no contact", OFF))},
}


def slug(n: str) -> str:
    return re.sub(r"[^A-Za-z0-9.+-]+", "_", n)


def smooth(x: np.ndarray, n: int) -> np.ndarray:
    return np.convolve(x, np.ones(n) / n, "same")


def touches(t: np.ndarray, g: np.ndarray) -> list[dict]:
    """Every separate contact of the string with the guide's wall (pushes more than 0.1 ms apart), strongest 6. Forces on the guide, both walls."""
    on = np.flatnonzero(g[:, 2] > 1.0)
    out = []
    for w in np.split(on, np.flatnonzero(np.diff(on) > 100) + 1) if len(on) else []:
        a, b = w[0], w[-1] + 1
        dt = np.diff(t[a:b + 1]).mean() * 1e-3 if b - a > 1 else 1e-6
        i = a + int(g[a:b, 2].argmax())
        i0 = max(a - 10, 0)
        out.append(dict(t_ms=t[a], lasts_ms=t[b - 1] - t[a], x_mm=g[a, 9] * 1e3, z_mm=g[a, 10] * 1e3, speed_mps=(g[a, 9] - g[i0, 9]) / max((t[a] - t[i0]) * 1e-3, 1e-9),
                        push_N=g[i, 2], push_20us_N=smooth(g[max(a - 40, 0):b + 40, 2], 20).max(), at_push_x_mm=g[i, 9] * 1e3, forward_on_guide_N=float(np.max(np.abs(g[a:b, 0]))) * float(-np.sign(g[a:b, 0][np.abs(g[a:b, 0]).argmax()])),
                        down_on_guide_N=float(g[a:b, 1].max()), kick_mNs=float(np.hypot(g[a:b, 0].sum(), g[a:b, 1].sum()) * dt * 1e3)))
    return sorted(out, key=lambda q: -q["push_N"])[:6]


def one(name: str, kw: dict, t_ms: float = 60.0) -> tuple[str, dict]:
    from docs.dryfire.swing.model import Swing, SwingBow

    t0 = time.time()
    kw = dict(kw)
    c = S.case(kw.pop("case"))
    b = SwingBow(c["ft"], Swing(**kw))
    q = b.solve(b.guess(), b.held_nut())
    r = b.run3(q, t_ms)
    bad = np.flatnonzero(~(r["err"] < 0.01 * r["E0"]))  # the balance breaks when a slack cam has turned past its cords' ends: nothing after it counts
    n = max(int(bad[0]) - 10, 0) if len(bad) else len(r["err"])
    h, g, err = r["h"][:n], r["g"][:n], float(r["err"][:n].max(initial=0.0))
    if n < 25_000 or b.res > 1.0:
        raise RuntimeError(f"{name}: rejected, energy balance lost at {n / 1000:.1f} ms, static residual {b.res:.3g} N")
    t = h[:, 0] * 1e3
    rec = dict(inputs={k: v for k, v in kw.items()}, E0_J=r["E0"], err_J=err, valid_to_ms=round(float(t[-1]), 1), contact_loss_J=float(g[-1, 8]))
    late = t >= FIRST
    for k, col in COL.items():
        v = h[:, [col + 12 * s for s in range(b.o.nside)]].max(axis=1)
        for tag, m in (("first", ~late), ("later", late)):
            i = np.flatnonzero(m)[v[m].argmax()]
            rec[f"{k}_{tag}"] = [round(float(v[i]), 1), round(float(t[i]), 3)]
        i = int(v.argmax()) if k == "string_cam" else None
        if i is not None:
            rec["at_string_peak"] = dict(cable=float(h[i, 8]), axle=float(h[i, 11]), x_nock=float(g[i, 9] * 1e3), z_nock=float(g[i, 10] * 1e3), width_over_80pct_us=int((v[max(i - 500, 0):i + 500] > 0.8 * v[i]).sum()))
    rec["nock_x_mm"] = [float(g[8000:, 9].min() * 1e3), float(g[:, 9].max() * 1e3)]
    rec["nock_z_mm"] = [float(g[:, 10].min() * 1e3), float(g[:, 10].max() * 1e3)]
    rec["guide"], rec["guide_push_N"], rec["deck_push_N"] = touches(t, g), float(g[:, 2].max()), float(g[:, 6].max())
    rec["seconds"] = time.time() - t0
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SCR / (slug(name) + ".npz"), h=h.astype(np.float32), g=g.astype(np.float32), snap=r["snap"][:n // 20, b.sidx].astype(np.float32),
                        snap_y=r["snap"][:n // 20, b.sidx + 1].astype(np.float32), snap_z=r["snap"][:n // 20, b.nq:].astype(np.float32), ns=b.ns)
    return name, json.loads(json.dumps(rec, default=float))


def check() -> dict:
    """settle's march and this one, all additions off, 15 ms: the largest difference in cable and string force."""
    from docs.dryfire.settle.model import Bow, Opt
    from docs.dryfire.swing.model import Swing, SwingBow

    c = S.case("t5")
    a, b = Bow(c["ft"], Opt(**S.BEST)), SwingBow(c["ft"], Swing(**S.BEST, **OFF, cd=0.0, g=0.0, z_nut=25.51e-3))
    q = a.solve(a.guess(), a.held_nut())
    x, y = a.run(q, 25.0)["h"], b.run3(q, 25.0)["h"]
    return dict(what="largest difference from docs/dryfire/settle/model.py over 25 ms, N", cable=float(np.abs(x[:, 8] - y[:, 8]).max()), string=float(np.abs(x[:, 10] - y[:, 10]).max()))


def main(groups: list[str]) -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; per side, N, ms, mm; [value, time]"}

    def save():
        OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    if "check" in groups and "check" not in db:
        db["check"] = check()
        save()
        print(db["check"], flush=True)
    todo = {n: k for g in groups if g != "check" for n, k in GROUPS[g].items() if n not in db}
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n, k) for n, k in todo.items()]):
            if f.exception():  # one refused run must not lose the others
                print("FAILED", f.exception(), flush=True)
                db.setdefault("refused", []).append(str(f.exception()))
                db["refused"] = sorted(set(db["refused"]))
                save()
                continue
            n, r = f.result()
            db[n] = r
            save()
            print(f"{n:42s} string {r['string_cam_first']} {r['string_cam_later']} cable {r['cable_first']} {r['cable_later']} guide {r['guide_push_N']:.0f} deck {r['deck_push_N']:.0f} err {r['err_J']:.3f} to {r['valid_to_ms']} ms {r['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["check", *GROUPS])
