"""SHOT-CORD: the same shots with the twin's own (tied) shot model, and whether each peak lies inside its stretch table.

    python -m docs.ballistics.cord.tied        writes tied.json

Needs scratch/settle/case_E37.pkl (docs.dryfire.sign.sign_study cases). The table covers bow states from beta -6 mm on; a peak
beyond it would be extrapolated geometry and is not a load. Loads per side, N; limb E 37 GPa. Simulated on assumed inputs."""

from __future__ import annotations

import json
import pickle
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAIN_G = 0.06479891
KEYS = ("Tp", "Ts", "pin", "clamp")


def main() -> None:
    from px2_twin.sims.shot_dynamics import model as M

    c = pickle.loads((HERE.parents[2] / "scratch/settle/case_E37.pkl").read_bytes())
    s = c["setup"]
    w = M.build_wrap_table(s.family, M.family_beta(s.family), s.cam_polyline)
    out: dict = {"note": __doc__, "table_beta_min_mm": float(w["beta"][0]), "table_s_min_mm": float(w["s"][0]), "rows": []}
    for ea in (146.0, 170.0, 200.0, 222.5, 256.0, 272.0, 313.0, 340.0):
        f = M.Fields(s.family, ea * 1e3, s.cam_polyline, wrap_table=w)
        for gr in (190.0, 250.0, 400.0):
            r = M.simulate(f, gr * GRAIN_G, c["e_shot"], c["x_l"])
            pk = {k: max(r.stop_peaks[k], r.stroke_peaks[k]) for k in KEYS}
            b = {k: r.stop_peaks_beta_mm[k] for k in KEYS}
            n = {k: r.stop_peaks_s_mm[k] for k in KEYS}
            ok = min(b.values()) > out["table_beta_min_mm"] and min(n.values()) > out["table_s_min_mm"]
            out["rows"].append(dict(EA_kN=ea, gr=gr, peak=pk, beta_at_peak_mm=b, s_at_peak_mm=n, inside_table=ok, v_mps=r.v_bolt_mps,
                                    KE_J=r.KE_bolt_J, err_mJ=1e3 * r.energy_residual_max_J))
            print(ea, gr, {k: round(v) for k, v in pk.items()}, "beta min", round(min(b.values()), 2), "inside", ok, round(r.v_bolt_mps, 2), flush=True)
    (HERE / "tied.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
