"""HOLDER-CAD step 3: room between the limb and the rear holder's new front round (4 x 16 mm, was 4 x 15) over the whole draw, in the shot and in the ringing.

The limb's root segment is the two-support model of draw_force (root.py, simulated). Gap = holder surface - limb face, ahead of the contact line.
Draw: every point of the draw plus the rear stop. Shot and ringing: the full-draw root load times 1.5 and 1.8 (assumed, bounds the ringing); the limb swinging back moves away from the round.
    python docs/cad/HOLDER-CAD/limb_room.py [out.json]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import px2_twin.sims.draw_force.root as R  # noqa: E402
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.draw_force.sim import SIM  # noqa: E402

old = R.RootGeometry.rear_n


def surface(L):
    def f(self, s):
        n, dn = old(self, s)
        s = np.asarray(s, float)
        k = (s > -43) & (s <= -43 + 0.93 * L)
        u = s[k] + 43
        q = np.sqrt(1 - (u / L) ** 2)
        n[k], dn[k] = 2.5 + 4 * (1 - q), 4 * u / L**2 / q
        return n, dn
    return f


def main():
    cad, d, out, loads = load_snapshot(), load_preset("frozen_2026_11_29"), {}, []
    solve = R.RootModel.solve

    def spy(self, m, v, p):
        r = solve(self, m, v, p)
        loads.append((float(m), float(v), float(p), self))
        return r
    for name, L in (("4 x 15 (was)", 15.0), ("4 x 16 (new)", 16.0)):
        R.RootGeometry.rear_n = surface(L)
        loads.clear()
        R.RootModel.solve = spy
        o, _, _, ex = SIM.run_with(d, cad, root=R.RootOption(), tip=R.TipGrip())
        R.RootModel.solve = solve
        pts = ex["points"] + ex["overtravel"]
        m, v, p, rm = max(loads, key=lambda q: abs(q[0]))
        s = np.linspace(-43, -43 + L - 1e-6, 400)
        n = 2.5 + 4 * (1 - np.sqrt(np.maximum(0, 1 - ((s + 43) / L) ** 2)))
        rows = {}
        for tag, k in (("full load", 1.0), ("x 1.5", 1.5), ("x 1.8", 1.8)):
            for f in np.linspace(1, k, 9):                                                 # in steps: the contact walks along the round
                r = rm.solve(m * f, v * f, p * f)
            w, th = np.interp(s, rm.s, r["w"]), np.interp(s, rm.s, r["th"])
            g = n - (w + rm.t / 2 * np.sqrt(1 + th**2))
            rows[tag] = dict(contact_s=round(float(r["rear"]["s"]), 2) if r["rear"] else None, smallest_gap=round(float(g.min()), 3), gap_at_front_end=round(float(g[-1]), 2), root_moment_Nmm=round(m * k))
        out[name] = dict(peak_N=round(o.peak_hook_N, 1), strain_pct=round(o.peak_strain_pct, 4), energy_J=round(o.stored_energy_J, 3),
                         contact_s=[round(min(q["rear_s"] for q in pts), 2), round(max(q["rear_s"] for q in pts), 2)], cases=rows)
        print(name, json.dumps(out[name], indent=1), flush=True)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
