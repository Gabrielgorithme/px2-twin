"""BAL-08 rework 3 (audit BAL-08.3 F6): force on the bolt, Ø5/6/7 pitching moments, hold-downs, tang stress and Euler
margins across the assumed string stiffness band (EA 150 / 300 / 600 kN, BAL-02 shot_energy.md §1 item 4) and the
assumed damping band (zeta 0.02 / 0.05 / 0.2, same item), per bolt mass. EA and zeta are printed on every row.

Same method as bolt_bal03_moment.py (audit BAL-08.2 F5, reproduced by audit BAL-08.3):
- force on the bolt = m_bolt x dv_bolt/dt while the string is on the nock, BAL-03's time-domain model
  (px2_twin.sims.shot_dynamics, merged on main 63c71c9, audit BAL-03.3 pass), BAL-08 nock (equivalent kink 0.585),
  build string (length kink 3.5236, STR-11), E 19.567 J, frozen preset, latched x -183.135;
- snap phase (travel < 0.99 mm, before the guide walls lift the string): peak force x the latch offset envelope,
  0.11 to 0.57 mm under the Ø5 axis (nose-up); Ø6 / Ø7 add 0.5 / 1.0;
- guide phase (0.99 mm to brace): force history x the plugin's offset at each station, guide as drawn
  (bolt_string_offset_frozen_2026_11_29.csv); Ø6 / Ø7 subtract 0.5 / 1.0;
- hold-down = largest |M| / (L/2) at mid-length, |M| / L at the far end (doc §3 convention);
- tang (2.5 x 4.0 section, A 10 mm², Z 6.667 mm³): F/A + F e / Z, e = 0.57 at the snap, offset at the station over
  the guide; nominal, Kt not applied;
- Euler, pinned, constant load over the free shaft: 681 / 1019 / 2258 N (doc §5).
Everything simulated on assumed inputs. Convergence: the stiff end (EA 600 kN) at dt 0.5 / 0.25 / 0.125 us.

Run from the repository root (about 3 min on Winder, one process):
    python docs/ballistics/bolt_bal03_ea_sweep.py docs/ballistics/bolt_string_offset_frozen_2026_11_29.csv
"""
import sys
import time

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import simulate

X, E, KINK, LEN_KINK = -183.135, 19.567, 0.585, 3.5236
BOLTS = {154: (9.981, 196.5, 681.0), 250: (16.197, 201.9, 1019.0), 400: (25.927, 183.8, 2258.0)}  # g, mm, Euler N
LIFT_OFF = 0.99
SNAP_OFF = (0.11, 0.57)
A_TANG, Z_TANG = 2.5 * 4.0, 2.5 * 4.0 ** 2 / 6.0
DESIGN_N = 600.0

o = np.genfromtxt(sys.argv[1], delimiter=",", names=True, skip_header=1)
trav, off5 = o["travel_mm"], o["z_lo_drawn"] - o["axis_z_B"]
off5_hi = o["z_hi_drawn"] - o["axis_z_B"]
t0 = time.time()
fam = solve_family(load_preset("frozen_2026_11_29"), load_snapshot(), KINK, LEN_KINK)


def run(f, m, zeta, dt):
    r = simulate(f, m, E, X, zeta=zeta, dt_us=dt, record_every_us=dt)
    h = r.history
    t = np.array(h["t_s"]); v = np.array(h["v_bolt_mps"]); c = np.array(h["contact"], bool)
    sb = np.array(h["bolt_s_mm"]); tr = sb[0] - sb
    F = m * 1e-3 * np.gradient(v, t)
    k = c & (tr <= trav[-1] + 1e-6)
    return r, F[k], tr[k]


print("BAL-08 force on the bolt across string EA and zeta (BAL-03 model, merged). N, mm, N mm, MPa. "
      "+ nose-down, - nose-up. Guide as drawn. simulated on assumed inputs (EA, zeta, masses, E 35 GPa).")
print("\n## Sweep, dt 0.5 us")
hdr = ("EA kN | zeta | bolt | v m/s | F snap N @mm | F guide N @mm | Ø5 snap (env) | Ø5 guide +/- | Ø5 largest | "
       "hold mid / far N | Ø6 largest | Ø7 largest | tang snap / guide MPa | F max / 600 | Euler / F max")
print(hdr)
fields = {}
for ea in (150e3, 300e3, 600e3):
    fields[ea] = fam.fields(ea)
    for zeta in (0.02, 0.05, 0.2):
        for gr, (m, L, eul) in BOLTS.items():
            r, F, tr = run(fields[ea], m, zeta, 0.5)
            g = tr >= LIFT_OFF
            i_s = int(np.argmax(np.where(~g, F, -np.inf)))
            i_g = int(np.argmax(np.where(g, F, -np.inf)))
            Fs, Fg = F[i_s], F[i_g]
            lo = np.interp(tr, trav, off5); hi = np.interp(tr, trav, off5_hi)
            big = {}
            for od in (5, 6, 7):
                d = 0.5 * (od - 5)
                snap = Fs * (SNAP_OFF[1] + d)
                mg = np.concatenate([F[g] * (lo[g] - d), F[g] * (hi[g] - d)])
                big[od] = (snap, max(mg.max(), 0.0), max(-mg.min(), 0.0))
            s5, gp5, gm5 = big[5]
            L5 = max(big[5])
            sig_s = Fs / A_TANG + Fs * SNAP_OFF[1] / Z_TANG
            sig_g = np.max(F[g] / A_TANG + F[g] * np.abs(np.maximum(lo[g], hi[g])) / Z_TANG)
            Fmax = max(Fs, Fg)
            print(f"{ea / 1e3:4.0f} | {zeta:4.2f} | B{gr} | {r.v_bolt_mps:6.2f} | {Fs:4.0f} @{tr[i_s]:5.2f} | "
                  f"{Fg:4.0f} @{tr[i_g]:6.1f} | {Fs * SNAP_OFF[0]:3.0f}-{s5:3.0f} | +{gp5:3.0f} / -{gm5:3.0f} | {L5:4.0f} | "
                  f"{L5 / (0.5 * L):4.1f} / {L5 / L:4.1f} | {max(big[6]):4.0f} | {max(big[7]):4.0f} | "
                  f"{sig_s:4.0f} / {sig_g:4.0f} | {Fmax / DESIGN_N:4.2f} | {eul / Fmax:4.2f}", flush=True)

print("\n## Convergence at the stiff end, EA 600 kN: peak snap force and largest Ø5 moment at dt 0.5 / 0.25 / 0.125 us")
for zeta in (0.02, 0.05):
    for gr, (m, L, eul) in BOLTS.items():
        cells = []
        for dt in (0.5, 0.25, 0.125):
            r, F, tr = run(fields[600e3], m, zeta, dt)
            g = tr >= LIFT_OFF
            Fs = F[~g].max()
            lo = np.interp(tr, trav, off5); hi = np.interp(tr, trav, off5_hi)
            mg = np.concatenate([F[g] * lo[g], F[g] * hi[g]])
            M = max(Fs * SNAP_OFF[1], mg.max(), -mg.min())
            cells.append(f"F {Fs:6.1f} N, M {M:5.1f}, v {r.v_bolt_mps:.3f}")
        print(f"EA 600 kN zeta {zeta:4.2f} B{gr}: " + " | ".join(cells), flush=True)
print(f"\n{time.time() - t0:.0f} s")
