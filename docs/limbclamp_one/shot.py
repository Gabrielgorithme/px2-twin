"""LIMBCLAMP-ONE: the shot and the dry fire with the limb tips as they are and with the clamp in one piece.

DRYFIRE-SETTLE's bow model and inputs (docs/dryfire/settle: cam t5, limb E 37 GPa, real supports); only the tip's weight, balance point and
own turning radius change. Beside the peaks it reads the load where the limb enters its root, and from that the push on the limb's post for
no / medium / hard front cushion (draw_force's two-support root on the crown of his CAD).
Needs what docs/dryfire/settle/study.py says (numba in scratch/settle/nb, scratch/settle/case_t5.pkl).

    python -m docs.limbclamp_one.shot [part of a case name ...]      -> shot.json      (3 processes)
    python -m docs.limbclamp_one.shot near                       the 190 gr shot with the bolt 2 and 4 grains lighter and heavier, 1 process
    python -m docs.limbclamp_one.shot post                           -> post_push.json (from the histories in scratch/lc1)
Per side, N, mm, ms. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from docs.dryfire.settle import study as S  # puts numba on the path
from docs.dryfire.settle.model import NBR, Bow, Opt, _branches, forces
from numba import njit

HERE = Path(__file__).resolve().parent
SCR = HERE.parents[1] / "scratch" / "lc1"
CLAMP_NEW_G = 12.13       # clamp.py, 7075 at 2.81
G = S.GRAIN
CASES = {f"shot {g} gr": (dict(ea=S.EA_SHOT, bolt_kg=g * G), 20.0) for g in (154, 190, 250, 400)}
CASES |= {"dry 313": ({}, 16.0), "dry 272, loss 0.1": (S.HI | dict(ea=272e3), 16.0), "dry 340, loss 0.02": (dict(eta=0.02, ea=340e3), 16.0)}
NEAR = {f"near: shot {g} gr": (dict(ea=S.EA_SHOT, bolt_kg=g * G), 25.0) for g in (186, 188, 190, 192, 194)}      # how far a peak scatters by itself
NAMES = ("cable_knob", "cable_cam", "string_nock", "string_cam", "axle", "limb_end")


def tip(new: bool) -> dict:
    """Weights of one side's tip without the cam (CAD reference, data/cad_sync/reference.json, instances of A. Cam-1), about the axle.
    Axes: along the limb, and from the limb to the axle."""
    P = json.loads((S.REPO / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
    rows = []
    for v in P.values():
        for i in v.get("instances", []):
            n = i["name"]
            if n.startswith("A. Cam-1/") and "LeftCam" not in n:
                T = np.array(i["transform"], float)
                t = T[9:12] * (1000 if abs(T[9:12]).max() < 1 else 1)
                rows.append((n, v["mass_g"], (np.array(v["com_mm"]) @ T[:9].reshape(3, 3) + t)[:2]))
    axle = next(r[2] for r in rows if "6X25" in r[0])
    pin = next(r[2] for r in rows if "Dowel" in r[0])
    en = (axle - pin) / np.linalg.norm(axle - pin)
    R = np.array([[en[1], -en[0]], en])
    if new:
        rows = [(n, CLAMP_NEW_G if "/LimbClamp-" in n else m, c) for n, m, c in rows if not any(s in n for s in ("Spacer", "/M4 ", "/M4x14"))]
    M = sum(r[1] for r in rows)
    c = sum(m * x for _, m, x in rows) / M
    k = math.sqrt(sum(m * ((x - c) ** 2).sum() for _, m, x in rows) / M)
    return dict(g=M, com=R @ (c - axle), k=k, n=len(rows))


@njit(cache=False)
def go(q, v, minv, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, ty, tf, dt, n, every, rec, i0, pk, pkt):
    """model.march, one side, keeping the first beam piece's end (for the root's load) and the peaks of every step."""
    nq = len(q)
    F, T, out, val = np.zeros(nq), np.zeros((2, 2, pr_q.shape[2])), np.zeros(12), np.zeros(6)
    ns, nc = int(p[0]), int(p[1])
    _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, dt)
    pr_q[:, :, :, :NBR] = 0.0
    vh, r, loss, dl = v.copy(), 0, 0.0, 0.0
    for it in range(n + 1):
        forces(q, vh, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, ty, tf, F, T, out)
        a, ke = (dt if it else 0.5 * dt), 0.0
        for i in range(nq):
            vn = vh[i] + a * F[i] * minv[i]
            if minv[i] > 0:
                vm = 0.5 * (vh[i] + vn) if it else v[i]
                ke += vm * vm / minv[i]
            vh[i] = vn
        if it:
            loss += 0.5 * dt * (out[1] + dl)
        dl = out[1]
        val[0], val[1], val[2], val[3], val[4], val[5] = T[0, 1, 0], T[0, 1, nc - 1], T[0, 0, 0], T[0, 0, ns - 1], out[2], out[4]
        w = 0 if it * dt < 11e-3 else 1
        for m in range(6):
            if val[m] > pk[w, m]:
                pk[w, m], pkt[w, m] = val[m], it * dt
        if it % every == 0 and r < len(rec):
            rec[r, 0] = it * dt
            rec[r, 1:5], rec[r, 5:9], rec[r, 9:15] = q[i0:i0 + 4], vh[i0:i0 + 4], val
            rec[r, 15], rec[r, 16], rec[r, 17], rec[r, 18] = q[0], vh[2], out[0] + ke + loss, q[nq - 1]
            r += 1
        for i in range(nq):
            q[i] += dt * vh[i]
        _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, dt)
    return r


def root_loads(b, rec):
    """Moment, force across and along the limb at its root's junction, both limbs of a side (N mm, N), from the first beam piece."""
    p = b.p
    ei, ea, hl, tau, jx, jy, th0 = p[4:11]
    t1, x2, y2, t2, w1, u2, z2, w2 = rec[:, 1:9].T
    dx, dy = x2 - jx, y2 - jy
    L = np.hypot(dx, dy)
    cb, sb, be = dx / L, dy / L, np.arctan2(dy, dx)
    bd = (cb * z2 - sb * u2) / L
    a1, a2, r1, r2, kb = t1 - be, t2 - be, w1 - bd, w2 - bd, ei / hl
    M1 = kb * (4 * a1 + 2 * a2) + kb * tau * (4 * r1 + 2 * r2)
    M2 = kb * (2 * a1 + 4 * a2) + kb * tau * (2 * r1 + 4 * r2)
    N, sh = ea * (L - hl) / hl + ea * 2e-7 * (cb * u2 + sb * z2) / hl, (M1 + M2) / L
    gx, gy, c, s = N * cb + sh * sb, N * sb - sh * cb, math.cos(th0), math.sin(th0)
    return -M1 * 1e3, -s * gx + c * gy, -(c * gx + s * gy)


def run(name: str, new: bool) -> tuple[str, dict]:
    t0 = time.time()
    kw, tms = (CASES | NEAR)[name]
    c = S.case("t5")
    su, a, z = c["ft"]["setup"], tip(new), tip(False)
    b = su.family.bodies
    b["tip_rest_com_m"] = np.array(b["tip_rest_com_m"]) + (a["com"] - z["com"]) * 1e-3
    b["tip_rest_kg"] = a["g"] * 1e-3
    kr = float(su.mass_model.v("tip_rest_radius_of_gyration"))
    w = Bow(c["ft"], Opt(**(S.BEST | kw)))
    if new:                                                    # the model's own radius, less what the small parts gave it
        vv = su.mass_model.v
        k2 = math.sqrt(kr**2 - z["k"] ** 2 + a["k"] ** 2)

        class MM:
            v = staticmethod(lambda n: k2 if n == "tip_rest_radius_of_gyration" else vv(n))
        object.__setattr__(su, "mass_model", MM)
        w = Bow(c["ft"], Opt(**(S.BEST | kw)))
    q = w.solve(w.guess(), w.held_nut())
    i0, o = 3 + 2 * (w.ns - 1) + 2 * (w.nc - 1), w.o
    n, ev = int(round(tms * 1e-3 / o.dt)), int(round(2e-6 / o.dt))
    rec, pk, pkt = np.zeros((n // ev + 1, 19)), np.zeros((2, 6)), np.zeros((2, 6))
    w.seat(q)
    st = np.zeros((1, 19))
    st[0, 1:5] = q[i0:i0 + 4]
    m = go(q.copy(), np.zeros(w.nq), w.minv, w.p, w.l0s, w.l0c, w.eas, w.eac, o.hc, w.kcs, w.kcc, w.icon, np.zeros((2, 2, max(w.ns, w.nc), NBR + 1)),
           w.branch, w.tie_y, w.tie_f, o.dt, n, ev, rec, i0, pk, pkt)
    rec = rec[:m]
    M, V, P = root_loads(w, rec)
    tag = f"{name} {'new' if new else 'old'}"
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SCR / f"{'n' if name in NEAR else 'h'}_{tag.replace(' ', '_').replace(',', '').replace(':', '')}.npz", rec=rec.astype(np.float32), M=M, V=V, P=P,
                        static=np.array([x[0] for x in root_loads(w, st)]), ei=c["ft"]["limb"]["ei"])
    v, e = float(rec[:, 16].max()), rec[:, 17]
    return tag, dict(tip_g=round(a["g"], 2), tip_com_from_axle_mm=a["com"].round(2).tolist(), static_residual_N=w.res, energy_drift_pct=float(100 * np.abs(e / e[0] - 1).max()),
                     bolt_mps=round(v, 2), bolt_J=round(0.5 * kw.get("bolt_kg", 0) * v * v, 2), cam_deg_max=round(float(np.degrees(rec[:, 18].max())), 2),
                     nock_furthest_x_mm=round(float(rec[:, 15].max() * 1e3), 2),
                     first_swing={k: [round(pk[0, i]), round(pkt[0, i] * 1e3, 2)] for i, k in enumerate(NAMES)},
                     later={k: [round(pk[1, i]), round(pkt[1, i] * 1e3, 2)] for i, k in enumerate(NAMES)}, seconds=round(time.time() - t0))


def post() -> None:
    """Push of ONE limb on its post, at its worst instants, per cushion modulus (None: no cushion; 100 MPa does not converge)."""
    from px2_twin.sims.draw_force.crown import CrownR300e
    from px2_twin.sims.draw_force.root import RootModel, RootOption

    out = {"label": "simulated on assumed inputs; N per limb; the root is solved statically at each instant", "rows": {}}
    for f in sorted(SCR.glob("h_*.npz")):
        z = np.load(f)
        t, M, V, P, st = z["rec"][:, 0] * 1e3, z["M"], z["V"], z["P"], z["static"]
        g = (-M - 64 * V) / 128                               # near enough the post's push: rear holder's centre 64 mm behind the post's
        w = {"full draw": tuple(st)}
        for n, a, b in (("release", 0, 3), ("stop", 3, 11), ("later", 11, 99)):
            k = np.flatnonzero((t >= a) & (t < b))
            i = k[g[k].argmax()]
            w[f"{n} {t[i]:.2f} ms"] = (M[i], V[i], P[i])
        for E in (None, 26.0, 50.0):
            for n, q in w.items():
                rm = RootModel(RootOption(geometry=CrownR300e(), tpu_E_MPa=E), float(z["ei"]), 5.0)
                try:
                    rm.solve(*st)
                    r = rm.solve(*q)
                except Exception as e:  # noqa: BLE001
                    out["rows"][f"{f.stem[2:]} | {E} | {n}"] = f"no solution: {str(e)[:80]}"
                    continue
                out["rows"][f"{f.stem[2:]} | {E} | {n}"] = dict(post=round(r["crown"]["R"] / 2), cushion=round(r["cushion"]["R"] / 2), rear_holder=round(r["rear"]["R"] / 2),
                                                                 slope_deg=round(math.degrees(abs(r["th"][-1])), 2), MVP=[round(float(x)) for x in q])
    (HERE / "post_push.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in out["rows"].items():
        print(k, v if isinstance(v, str) else v["post"])


def main(a: list[str]) -> None:
    if a == ["post"]:
        return post()
    f = HERE / "shot.json"
    db = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated on assumed inputs; per side; [N, ms]; first swing up to 11 ms"}
    near = a == ["near"]
    jobs = [(n, x) for n in (NEAR if near else CASES) for x in (False, True) if f"{n} {'new' if x else 'old'}" not in db and (not a or near or any(s in n for s in a))]
    with ProcessPoolExecutor(1 if near else 3) as ex:
        for r in as_completed([ex.submit(run, *j) for j in jobs]):
            k, v = r.result()
            db[k] = v
            f.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(k, json.dumps(v, default=float), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
