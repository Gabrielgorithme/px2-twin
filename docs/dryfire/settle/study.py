"""DRYFIRE-SETTLE: runs of model.py. Records in runs.json (one per name; a record there is not run again).

    python -m docs.dryfire.settle.study <group> ...      groups: see GROUPS

Needs numba (pip install --target scratch/settle/nb --no-deps numba llvmlite) and the bow case written by
docs.dryfire.sign.sign_study cases, copied to scratch/settle/case_E37.pkl (and _d13, _t5 for the two newer cams).
Loads per side, N. Simulated on assumed inputs."""

from __future__ import annotations

import json
import pickle
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCR = REPO / "scratch" / "settle"
OUT = HERE / "runs.json"
sys.path.insert(0, str(SCR / "nb"))
GRAIN = 0.06479891e-3
EA_SHOT = 222.5e3

import numpy as np  # noqa: E402

TP, TX, TT = 2e4, 1e8, 2e5  # tie stiffnesses, N m/rad, N/m, N m/rad
R2 = 2.694  # string arm / cable arm of the cam at brace
# the older model: cam angle, axle x and tip angle are functions of the axle's height (its slow path), the cable's stretch is
# lent to the string (series stiffness), the cable's pull is worked out from the cam's moment balance (`cable_from_cam`)
OLD = dict(tie_phi=TP, tie_x=TX, tie_th=TT, split=(230.07 / (230.07 + R2**2 * 166.85), 238.3 / 222.5))
LIMB = dict(n_limb=6, limb_rho=0.1, tip_add_kg=0.0248, dt=0.02e-6)  # the limb bends without its own mass: 33/140 of it on the tip
CAM = dict(cam=(0.017535, 3e-7, 0.0, 0.0), tip_add_kg=0.013, dt=0.02e-6)  # the cam turns with next to no inertia of its own (so
# string moment = cable moment at every instant); its inertia rides on the tip at the slow path's turn, 43 rad per m of axle

# what holds the cords, not rigid: the knob on the Tensioner moves 0.0548 / 0.1595 mm along the cable at 1349 / 3245 N
# (docs/tens_resolve/slot_contact/results.json, tight_shot and tight_3245): 2.0e7 N/m. Axle, needles, bores: 5e7 N/m, assumed.
REAL = dict(k_post=2.0e7, k_pin=5e7)
FL = dict(damping="prony", tau_w=1e-7)
BEST = REAL | FL | dict(eta=0.05)
HI = dict(eta=0.1, prony_lo_s=1e-5, prony_hi_s=3e-3)  # rubbing strands: more loss near the stop's speed only
S, C = 170.2 / 222.5, 238.3 / 222.5
OPTIONS = {"as is": {}, "cable 12 strands": dict(split=(S, C * 12 / 14)), "cable 10 strands": dict(split=(S, C * 10 / 14)),
           "cable 18 strands": dict(split=(S, C * 18 / 14)), "cable of a stretchy fibre (a quarter as stiff)": dict(split=(S, C / 4)),
           "knob on a 3e6 N/m seat": dict(k_post=3e6), "2 g on the string's middle": dict(nock_add_kg=0.002), "4 g on the string's middle": dict(nock_add_kg=0.004),
           "string 2 mm shorter per half": dict(dl_string=-0.002), "string 2 mm longer per half": dict(dl_string=0.002),
           "cam inertia x 1.5": dict(cam=(0.02145, 1.09e-5, -0.0054, 0.0014))}
REAL_CORDS = (170.2 / 222.5, 238.3 / 222.5)  # string, cable: share of EA


def moved(f: float) -> tuple[float, float]:
    """A share f of the cable's stretch lent to the string, the total stiffness seen by the limb (cam in balance) kept."""
    a, b = 230.07 / REAL_CORDS[0], R2**2 * 166.85 / REAL_CORDS[1]
    return 230.07 / (a + f * b), REAL_CORDS[1] / (1 - f)


# the older model's two changes, one at a time and together: the cam tied, and the cable's stretch lent to the string
SEPARATE = {"soft string, cam free": dict(split=OLD["split"]),
            "cam tied, real cords": dict(tie_phi=TP), "cam tied 10x softer, real cords": dict(tie_phi=TP / 10),
            "older model's ties, real cords": {k: v for k, v in OLD.items() if k != "split"},
            "cam tied, soft string": dict(tie_phi=TP, split=OLD["split"]),
            **{f"cam free, {f:.0%} of the cable's stretch in the string": dict(split=moved(f), dt=0.02e-6 * (1 - f) ** 0.5) for f in (0.5, 0.8, 0.95)}}
GROUPS: dict[str, dict[str, dict]] = {
    "separate": SEPARATE,
    "mesh": {"base": {}, "pieces 5 mm": dict(h_cord=5e-3), "pieces 1.7 mm": dict(h_cord=1.7e-3, dt=0.035e-6),
             "limb 12": dict(n_limb=12), "limb 36": dict(n_limb=36, dt=0.02e-6), "half step": dict(dt=0.025e-6),
             "groove x 0.3": dict(hc=1.5e10), "groove x 2": dict(hc=1e11)},
    "sides": {"two sides, equal": dict(nside=2), "two sides, one limb 5 % softer": dict(nside=2, ei2=0.95)},
    "damping": {"kv 0.025": dict(zeta=0.025), "kv 0.10": dict(zeta=0.10), "kv 0.20": dict(zeta=0.20), "kv 0": dict(zeta=0.0),
                **{f"flat loss {e:g}": dict(damping="prony", eta=e, tau_w=1e-7) for e in (0.02, 0.05, 0.1)}},
    "stiff": {f"EA {e:g}": dict(ea=e * 1e3) for e in (222.5, 272.0, 340.0)},
    "inputs": {"axle spring 3e7": dict(k_pin=3e7), "axle spring 3e8": dict(k_pin=3e8), "wave damping x 3": dict(tau_w=1e-6, dt=0.02e-6),
               "limb loss 0.05": dict(eta_limb=0.05, dt=0.02e-6), "bearing friction 0.15": dict(mu_bearing=0.15),
               "uniform string mass": dict(string_uniform=True), "same EA": dict(split=(1.0, 1.0)),
               "cable end on 1e7": dict(k_post=1e7), "cable end on 3e6": dict(k_post=3e6), "tip mass +5 g": dict(tip_add_kg=0.005)},
    "cams": {"cam d13": dict(case="d13"), "cam t5": dict(case="t5")},
    "ties": {"older model's ties": OLD, "older model's ties, limb mass on the tip": OLD | LIMB,
             "older model's ties, tip free": OLD | dict(tie_x=0.0, tie_th=0.0), "tip path held": dict(tie_x=TX, tie_th=TT),
             "limb mass on the tip": LIMB, "cam follows": CAM, "cam follows, limb mass on the tip": LIMB | CAM | dict(tip_add_kg=0.0248 + 0.013),
             "cam follows, limb mass on the tip, tip path held": LIMB | CAM | dict(tip_add_kg=0.0248 + 0.013, tie_x=TX, tie_th=TT),
             "cam CoM on axle, inertia x 0.5": dict(cam=(0.017535, 3.28e-6, 0.0, 0.0)), "cam CoM on axle, inertia x 2": dict(cam=(0.017535, 1.31e-5, 0.0, 0.0))},
    "real": {"real supports": REAL, "real, kv 0.025": REAL | dict(zeta=0.025), "real, kv 0.10": REAL | dict(zeta=0.10),
             **{f"real, flat loss {e:g}": REAL | FL | dict(eta=e) for e in (0.02, 0.05)}, "real, loss 0.1": REAL | FL | HI,
             **{f"real, cam {c}, flat loss 0.05": BEST | dict(case=c) for c in ("t5", "d13")},
             **{f"real, flat loss {e:g}, EA {a:g}": BEST | dict(eta=e, ea=a * 1e3) for e, a in ((0.05, 222.5), (0.05, 272.0), (0.05, 340.0), (0.02, 340.0))},
             "real, loss 0.1, EA 272": REAL | FL | HI | dict(ea=272e3),
             "real, flat loss 0.05, knob 1.4e7": BEST | dict(k_post=1.4e7), "real, flat loss 0.05, knob 3e7": BEST | dict(k_post=3e7),
             "real, flat loss 0.05, pieces 1.7 mm": BEST | dict(h_cord=1.7e-3, dt=0.035e-6), "real, flat loss 0.05, half step": BEST | dict(dt=0.025e-6),
             "real, flat loss 0.05, limb 36": BEST | dict(n_limb=36, dt=0.02e-6),
             "real, flat loss 0.05, two sides, one limb 5 % softer": BEST | dict(nside=2, ei2=0.95)},
    "options": {f"{tag} | {n}": BEST | dict(case="t5") | k | (dict(ea=EA_SHOT, bolt_kg=190 * GRAIN) if tag == "shot" else {})
                for tag in ("dry", "shot") for n, k in OPTIONS.items()},
    "shot": {"shot 190 gr": dict(ea=EA_SHOT, bolt_kg=190 * GRAIN), "shot 190 gr EA 312.8": dict(bolt_kg=190 * GRAIN),
             "real, shot 190 gr": BEST | dict(ea=EA_SHOT, bolt_kg=190 * GRAIN), "shot 400 gr": dict(ea=EA_SHOT, bolt_kg=400 * GRAIN)},
}


def case(name: str = "E37") -> dict:
    return pickle.loads((SCR / f"case_{name}.pkl").read_bytes())


def path(c: dict, latched: dict) -> tuple[np.ndarray, np.ndarray]:
    """The older model's one-coordinate path: cam angle, axle x and tip angle against the axle's y, through this model's
    own latched pose (its small offset there fades out over 5 mm)."""
    a = [(p["axle_xy"][1], p["phi_deg"], p["axle_xy"][0], p["tip_deg"]) for p in c["ft"]["setup"].family.pts]
    a += [(p.axle_xy[1], p.phi_deg, p.axle_xy[0], p.tip_deg) for p in c["poses"][1:]]
    a = np.array(sorted(a))
    a = a[np.r_[True, np.diff(a[:, 0]) > 1e-6]]
    y0 = latched["axle_mm"][1]
    off = [v - np.interp(y0, a[:, 0], a[:, i]) for i, v in ((1, latched["phi_deg"]), (2, latched["axle_mm"][0]), (3, latched["tip_deg"]))]
    w = np.clip(1 - (a[:, 0] - y0) / 5.0, 0, 1)
    return a[:, 0] * 1e-3, np.vstack([np.radians(a[:, 1] + w * off[0]), (a[:, 2] + w * off[1]) * 1e-3, np.radians(a[:, 3] + w * off[2])])


def one(name: str, kw: dict) -> tuple[str, dict]:
    from docs.dryfire.settle.model import Bow, Opt

    t0 = time.time()
    kw = dict(kw)
    t_ms = kw.pop("t_ms", 9.0 if kw.get("bolt_kg") else 8.0)
    c = case(kw.pop("case", "E37"))
    b = Bow(c["ft"], Opt(**(kw | dict(tie_phi=0.0, tie_x=0.0, tie_th=0.0))))
    q = b.solve(b.guess(), b.held_nut())
    d = b.describe(q)
    if any(kw.get(k) for k in ("tie_phi", "tie_x", "tie_th")):
        b.p[29:32] = [kw.get(k, 0.0) for k in ("tie_phi", "tie_x", "tie_th")]
        b.tie_y, b.tie_f = path(c, d)
    r = b.run(q, t_ms)
    h = r["h"]
    if not r["done"] or r["err_J"] > 0.01 * r["E0"] or b.res > 1.0:
        raise RuntimeError(f"{name}: rejected, energy error {r['err_J']:.3g} J, static residual {b.res:.3g} N, finished {r['done']}")
    i = int(np.argmax(h[:, 7]))
    rec = dict(peak=r["peak"], t_ms=r["t_ms"], E0_J=r["E0"], err_J=r["err_J"], loss_J=float(h[-1, 3]), latched=d, finished=r["done"],
               bolt_mps=float(h[:, 6].max()), x_max_mm=float(h[:, 4].max() * 1e3), y_nock_mm=float(np.abs(h[:, 5]).max() * 1e3),
               at_cable_peak=dict(t_ms=h[i, 0] * 1e3, x_nock=h[i, 4] * 1e3, Ts=h[i, 7], Tp_nock=h[i, 9], Tp_cam=h[i, 10], axle=h[i, 11],
                                  limb_end=h[i, 12], axle_xy=(h[i, 13:15] * 1e3).tolist(), phi=float(np.degrees(h[i, 15]))),
               seconds=time.time() - t0)
    if kw.get("tie_phi"):  # the cable's own (small) pull plus the tie's moment over the cable's arm
        f = np.interp(h[:, 14], b.tie_y, b.tie_f[0])
        ts = np.convolve(h[:, 7] - kw["tie_phi"] * (h[:, 15] - f) / 0.010621, np.ones(120) / 120, "same")  # 0.12 ms mean: the stiff tie rings
        j = 4000 + int(ts[4000:-200].argmax())
        rec["cable_from_cam_N"], rec["cable_from_cam_ms"], rec["string_then_N"] = float(ts[j]), float(h[j, 0] * 1e3), float(h[j, 18])
        print(name, rec["cable_from_cam_N"], rec["cable_from_cam_ms"], rec["string_then_N"], flush=True)
    np.savez_compressed(SCR / ("h_" + re.sub(r"[^A-Za-z0-9.]+", "_", name) + ".npz"), h=h.astype(np.float32))
    return name, json.loads(json.dumps(rec, default=float))


def main(groups: list[str]) -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    todo = {n: k for g in groups for n, k in GROUPS[g].items() if n not in db}
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n, k) for n, k in todo.items()]):
            try:
                n, r = f.result()
            except Exception as e:  # one failed case must not lose the others
                print("FAILED", repr(e), flush=True)
                continue
            db[n] = r
            OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{n:32s}", {a: round(max(v)) for a, v in r["peak"].items()}, f"t {r['t_ms']['Ts_knob'][0]:.2f} err {r['err_J']:.4f} J",
                  f"res {r['latched']['res_N']:.1e} v {r['bolt_mps']:.1f} {r['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(GROUPS))
