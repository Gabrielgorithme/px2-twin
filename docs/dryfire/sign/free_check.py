"""DRYFIRE-SIGN: is the free-tip model's higher cable peak in a dry fire real, or something in that model? One-piece cords
(it is there already without any string waves), the design case, one thing changed at a time; and where the cam, the limb
tip and the cable's wrap are when the cable peaks. Writes free_check.json.

    python -m docs.dryfire.sign.free_check"""

from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from docs.dryfire.sign.sign_study import EA_DESIGN, KEYS, load

OUT = Path(__file__).with_name("free_check.json")
VARIANTS = {"base": {}, "half step": dict(dt_us=0.125), "24 limb pieces": dict(n_limb=24), "same EA string and cable": dict(split_ea=False),
            "bearing friction 0.15": dict(bearing_mu=0.15), "limb loss 0.05": dict(limb_eta=0.05), "cam inertia +20 %": dict(cam=1.2),
            "tip mass x 1.1": dict(tip=1.1), "no limb stretch along itself (EA x 20)": dict(eal=20.0),
            "slack release, 190 gr shot": dict(gr=190.0, ea=222.5)}


def one(name: str) -> dict:
    from px2_twin.sims.shot_dynamics import free_tip as ft

    v = dict(VARIANTS[name])
    gr, cam, tip, eal, ea = (v.pop(k, d) for k, d in (("gr", 0.0), ("cam", 1.0), ("tip", 1.0), ("eal", 1.0), ("ea", EA_DESIGN)))
    c = load(37.0)
    k = c["ft"]
    fam = k["setup"].family
    fam.bodies["cam_I_axle_kgm2"] *= cam
    fam.bodies["tip_rest_kg"] *= tip
    k["limb"]["ea"] *= eal
    o = ft.FreeTipOptions(**(dict(n_primary=1, n_cable=1, dt_us=0.25, t_max_ms=8.0) | v))
    if gr:
        o.t_max_ms = 9.0
    m = ft.FreeTip(k, ea * 1e3, o)
    q = m.static(fam.x_brace - k["x_l"], k["nut_kink"], k["probe"])
    r = ft.run(m, q, gr * 0.06479891)
    h = {a: np.asarray(b) for a, b in r.history.items()}
    i = int(np.argmax(h["Ts_knob"]))
    # static brace of the same bow, and the cable still on the cam at the peak
    br = fam.pts[0]
    th, ph = math.radians(h["th_e_deg"][i]), math.radians(h["phi_deg"][i])
    ax = (h["x_e"][i] * 1e-3 + math.cos(th) * m.aoff[0] - math.sin(th) * m.aoff[1],
          h["y_e"][i] * 1e-3 + math.sin(th) * m.aoff[0] + math.cos(th) * m.aoff[1])
    al = ft.first_alpha(k["polys"][1], m.trk_s, False, m.post, 0.0, ax, ph)
    wrap = m.trk_s.at(al)[0] * 1e3
    track = float(m.trk_s.s[0]) * 1e3, float(m.trk_s.s[-1]) * 1e3
    sel = range(max(0, i - 80), min(len(h["t_ms"]), i + 60), 10)
    return dict(name=name, peak={a: r.peaks[a] for a in KEYS}, t_peak={a: r.peaks_t_ms[a] for a in KEYS}, res_mJ=1e3 * r.residual_max_J,
                at_cable_peak=dict(t_ms=h["t_ms"][i], s_mm=h["s_mm"][i], Tp_N=h["Tp_cam"][i], Ts_N=h["Ts_knob"][i], pin_N=h["pin"][i],
                                   phi_deg=h["phi_deg"][i], phi_brace_deg=br["phi_deg"], axle_mm=[1e3 * a for a in ax],
                                   axle_brace_mm=br["axle_xy"], cable_on_cam_mm=wrap, track_mm=track),
                trace=[[round(float(h[a][j]), 3) for a in ("t_ms", "s_mm", "Tp_cam", "Ts_knob", "pin", "clamp", "phi_deg")] for j in sel])


if __name__ == "__main__":
    names = sys.argv[1:] or list(VARIANTS)
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, names):
            db[r["name"]] = r
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(r["name"], {a: round(b) for a, b in r["peak"].items()}, r["at_cable_peak"], flush=True)
            if r["name"] == "base":
                print(*r["trace"], sep="\n")
