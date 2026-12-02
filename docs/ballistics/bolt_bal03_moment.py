"""BAL-08 rework (audit BAL-08.2 F5): pitching moment on the bolt over the whole stroke, force x string offset.

Force: BAL-03's time-domain model (task/BAL-03, commit 63c71c9; merged on main after audit
BAL-03.3 passed; written before the merge), on the BAL-08
nock (equivalent kink 0.585), build string (length kink 3.5236, STR-11), E 19.567 J rigid, EA 300 kN only (the EA 150-600 kN and zeta band is in bolt_bal03_ea_sweep.py), frozen preset,
latched x -183.135, bolt masses as designed. Force on the bolt = m_bolt x dv_bolt/dt while the string is on the nock
(rail friction, 0.03 to 0.08 N, neglected).
Offset: the bolt plugin's string z at the nock minus the Ø5 axis z, latch to brace (bolt_string_offset_dump.py, CSV),
guide as drawn and walls cut; Ø6 / Ø7 = Ø5 offset - 0.5 / - 1.0 (the axis rises by half the OD, the string does not).
Positive moment: string above the axis, nose-down. Everything simulated on assumed inputs.

Written to run from a checkout of task/BAL-03; since the merge it also runs from main with PYTHONPATH=. :

    git worktree add --detach <dir> origin/task/BAL-03
    cd <dir>; PYTHONPATH=. python <this file> <bolt_string_offset_frozen_2026_11_29.csv>     (about 40 s on Winder)
"""
import sys

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import simulate

X, E, KINK, LEN_KINK, EA = -183.135, 19.567, 0.585, 3.5236, 300e3
BOLTS = {154: (9.981, 196.5), 250: (16.197, 201.9), 400: (25.927, 183.8)}  # g, length mm (bolts_v1.json, study §7)
LIFT_OFF = 0.99  # mm of travel where the guide walls first lift the string (plugin, guide as drawn)

o = np.genfromtxt(sys.argv[1], delimiter=",", names=True, skip_header=1)
trav = o["travel_mm"]
axis = o["axis_z_B"]
off = {"drawn": (o["z_lo_drawn"] - axis, o["z_hi_drawn"] - axis), "cut": (o["z_lo_cut"] - axis, o["z_hi_cut"] - axis)}

f = solve_family(load_preset("frozen_2026_11_29"), load_snapshot(), KINK, LEN_KINK).fields(EA)


def force_history(m, rec):
    r = simulate(f, m, E, X, record_every_us=rec)
    h = r.history
    t = np.array(h["t_s"]); v = np.array(h["v_bolt_mps"]); c = np.array(h["contact"], bool)
    s = np.array(h["bolt_s_mm"])
    F = m * 1e-3 * np.gradient(v, t)
    tr = s[0] - s  # travel of the nock from the latch
    keep = c & (tr <= trav[-1] + 1e-6)
    return r, t[keep], tr[keep], F[keep]


print("BAL-08 pitching moment on the bolt, force (BAL-03 63c71c9) x string offset (bolt plugin). N, mm, N mm. "
      "+ nose-down, - nose-up. simulated on assumed inputs.")
for rec in (1.0, 0.5):
    print(f"\n## history every {rec} us (dt 0.5 us)")
    for gr, (m, L) in BOLTS.items():
        r, t, tr, F = force_history(m, rec)
        snap = tr < LIFT_OFF
        guide = ~snap
        i_s = int(np.argmax(np.where(snap, F, -np.inf)))
        i_g = int(np.argmax(np.where(guide, F, -np.inf)))
        # mean force over the stroke (the figure the first rework used)
        mean = 0.5 * m * 1e-3 * r.v_bolt_mps ** 2 / ((trav[-1]) * 1e-3)
        print(f"{gr} gr ({m} g, {L} mm): v {r.v_bolt_mps:.3f} m/s; peak force before lift-off {F[i_s]:.0f} N at "
              f"{tr[i_s]:.2f} mm, {t[i_s] * 1e3:.3f} ms; peak after lift-off {F[i_g]:.0f} N at {tr[i_g]:.2f} mm, "
              f"{t[i_g] * 1e3:.3f} ms; KE / travel {mean:.0f} N")
        for case in ("drawn", "cut"):
            lo = np.interp(tr, trav, off[case][0])
            hi = np.interp(tr, trav, off[case][1])
            for od in (5, 6, 7):
                d = 0.5 * (od - 5)
                mlo, mhi = F * (lo - d), F * (hi - d)
                mx = np.maximum(mlo, mhi)  # most nose-down
                mn = np.minimum(mlo, mhi)  # most nose-up
                parts = []
                for name, sel in (("before lift-off", snap), ("after lift-off", guide)):
                    if not sel.any():
                        continue
                    a = np.where(sel, mx, -np.inf); b = np.where(sel, mn, np.inf)
                    ia, ib = int(np.argmax(a)), int(np.argmin(b))
                    parts.append(f"{name}: down {max(a[ia], 0):4.0f} (F {F[ia]:3.0f} N at {tr[ia]:6.2f} mm), "
                                 f"up {max(-b[ib], 0):4.0f} (F {F[ib]:3.0f} N at {tr[ib]:6.2f} mm)")
                big = max(np.max(np.abs(mx)), np.max(np.abs(mn)))
                print(f"   guide {case:5s} Ø{od}: " + "; ".join(parts) + f"; largest |M| {big:4.0f}"
                      + (f"; hold at mid-length {big / (0.5 * L):.1f} N, at the far end {big / L:.1f} N" if od == 5 else ""))
