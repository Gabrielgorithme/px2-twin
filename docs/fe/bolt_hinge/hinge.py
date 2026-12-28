"""BOLT-HINGE: load on the hinge and the stop in every dry fire run, today's M2 screw against an M3, and the hand checks of both. -> hinge.json

    python -m docs.fe.bolt_hinge.hinge          needs hits.json, give.json
Screw: bent where it leaves the ear, 5.0 mm from the arm's middle, on the thread's core. Load simulated on assumed inputs, strength by hand."""
import json
import math
from pathlib import Path

from docs.fe.bolt_hinge import replay as R

HERE = Path(__file__).resolve().parent
L, ES = R.OUT_ARM, 205e3
K_STOP = 1.2e7                                                          # N/m, tongue.json: 194 N push it down 16 um
YIELD = {"8.8": 640.0, "A2-70 stainless": 450.0, "12.9": 1100.0}
# core, stress diameter (used for the screw's bending), ear's give at the arm um per 100 N in x and z with a hole of about that size, mean thread diameter
KIND = {"M2 today": (1.509, 1.625, (74.8, 76.9), 1.74), "M3": (2.387, 2.529, (53.6, 55.3), 2.675), "pin 2": (2.0, 2.0, (74.8, 76.9), 2.0), "pin 3": (3.0, 3.0, (53.6, 55.3), 3.0)}


def stiff(ds, give, more=1.0):
    c = L ** 3 / (3 * ES * math.pi * ds ** 4 / 64)                       # mm/N
    return [1e3 / ((c + g * 1e-5) * more) for g in give]                  # N/m


def main():
    D, arm, out = R.load(), R.Arm(), {}
    for n, (core, ds, g, dm) in KIND.items():
        rows, spread = R.worst(arm, D["hits"], *stiff(ds, g), K_STOP), []
        for kw in (dict(more=1.3), dict(more=0.77), dict(ks=6e6), dict(ks=2.7e7), dict(zeta=0.01), dict(zeta=0.05), dict(push=1.25)):
            H = D["hits"]
            if "push" in kw:
                H = {k: h | {a: [kw["push"] * q for q in h[a]] for a in ("forward_N", "up_N")} for k, h in H.items()}
            q = R.worst(arm, H, *stiff(ds, g, kw.get("more", 1.0)), kw.get("ks", K_STOP), zeta=kw.get("zeta", 0.02))
            spread.append(dict(change=kw, hinge_N=q[0]["hinge_N"], stop_N=max(r["stop_N"] for r in q)))
        F, W = rows[0]["hinge_N"], math.pi * core ** 3 / 32
        per_run = {}
        for r in rows:
            per_run[r["run"]] = max(per_run.get(r["run"], 0), r["hinge_N"])
        smooth = F / (dm * 2.5) + 6 * F * (L + 1.25) / (dm * 2.5 ** 2)      # a smooth pin tilting in the 2.5 mm ear, straight-line pressure
        out[n] = dict(stiffness_N_per_m=stiff(ds, g), worst_hinge_N=F, worst_x_z_N=[rows[0]["x_N"], rows[0]["z_N"]], run=rows[0]["run"], at_ms=float(rows[0]["ms"]), push_in_that_run_N=rows[0]["push_N"],
                      next_runs_N=sorted(per_run.values(), reverse=True)[1:6], worst_stop_N=max(r["stop_N"] for r in rows), screw_MPa=F * L / W, limit_N_at_u1={k: v * W / L for k, v in YIELD.items()},
                      u={k: F * L / W / v for k, v in YIELD.items()}, ear_pressure_if_smooth_MPa=smooth, spread=spread)
    out["runs"] = dict(total=D["runs_total"], arm_hit=D["runs_that_hit"])
    out["model check: got, expected"] = R.check()
    c = 3.010 - 2.874
    t = c / 3.0
    shift = math.hypot(43.365, 4.791) * t
    out["M3 fit"] = dict(play_mm=[3.000 - 2.980, c], tilt_rad=t, foot_sideways_mm=shift, hold_down_left=math.cos(math.asin((shift + 0.25 - 1.25) / 2.7)), hold_down_left_today=0.955, tang_gap_mm=0.15 - 1.5 * t,
                         arm_wall_round_hole_mm=0.7, arm_wall_bending_MPa=50 * 3 / 8 / (3 * 0.7 ** 2 / 6), ear_wall_front_mm=18.15 - 15.147 - 1.5, spring_inside_radius_left_mm=1.75 - 1.49)

    def r3(o):
        return {k: r3(v) for k, v in o.items()} if isinstance(o, dict) else [r3(v) for v in o] if isinstance(o, list) else float(f"{o:.3g}") if isinstance(o, float) else o
    out = r3(dict(label="load simulated on assumed inputs; strength by hand", **out))
    (HERE / "hinge.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
