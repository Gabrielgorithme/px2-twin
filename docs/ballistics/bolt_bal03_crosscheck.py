"""BAL-08 cross-check against BAL-03's time-domain model (task/BAL-03, commit 63c71c9; merged on main
after audit BAL-03.3 passed; written before the merge). Evidence for docs/ballistics/bolt.md sections 2 and 5, not a result of the bolt plugin.

Written to run from a checkout of task/BAL-03; since the merge it also runs from main with PYTHONPATH=. :

    git worktree add --detach <dir> origin/task/BAL-03
    cd <dir>; PYTHONPATH=. python <this file>          (about 2 min on Winder)

Build string (length kink 3.5236, STR-11), E 19.567 J rigid, EA 300 kN, frozen preset, latched x -183.135;
bolt masses are BAL-08's designed ones. Everything simulated on assumed inputs.
1. Bolt speed and energy at four nock kinks: the sharp 2.5 tang (BAL-03's nominal), a 0.2 edge break, R 0.5 corners
   and the BAL-08 full round (equivalent kinks from px2_twin.sims.bolt.design.equivalent_kink_y).
2. Peak axial force on the bolt, m_bolt x dv_bolt/dt while in contact, on the BAL-08 nock (kink 0.585).
"""
import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import simulate

X = -183.135
E = 19.567
MASSES = {154: 9.981, 250: 16.197, 400: 25.927}
cad = load_snapshot()
d = load_preset("frozen_2026_11_29")
print("## 1. Nock end shape (kink y), BAL-03 model")
fam = {}
for ky, lab in ((1.25, "2.5 sharp (BAL-03 nominal)"), (1.144, "2.5, 0.2 edge break"), (0.985, "2.5, R0.5 corners"),
                (0.585, "2.5 full round (BAL-08)")):
    f = solve_family(d, cad, ky, 3.5236).fields(300e3)
    fam[ky] = f
    for gr, m in MASSES.items():
        r = simulate(f, m, E, X)
        print(f"kink {ky:5.3f} {lab:28s} {gr} gr: v {r.v_bolt_mps:7.3f} m/s  KE {r.KE_bolt_J:6.3f} J  eff {r.efficiency:.4f}  "
              f"string slack at release {-r.delta_release_mm:.3f} mm/half, first taut {r.t_first_taut_ms:.3f} ms", flush=True)
print("## 2. Peak force on the bolt, kink 0.585")
for gr, m in MASSES.items():
    for rec in (10.0, 2.0):
        r = simulate(fam[0.585], m, E, X, record_every_us=rec)
        h = r.history
        t = np.array(h["t_s"]); v = np.array(h["v_bolt_mps"]); c = np.array(h["contact"], bool); s = np.array(h["s_mm"])
        F = m * 1e-3 * np.gradient(v, t)
        F[~c] = np.nan
        i = int(np.nanargmax(F))
        print(f"{gr} gr ({m} g), history every {rec:4.1f} us: peak {F[i]:.0f} N at {t[i] * 1e3:.3f} ms, draw {s[i]:.2f} mm "
              f"(string first taut {r.t_first_taut_ms:.3f} ms); mean over the stroke {0.5 * m * 1e-3 * r.v_bolt_mps ** 2 / 0.1453:.0f} N",
              flush=True)
