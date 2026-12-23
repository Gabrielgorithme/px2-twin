"""DRAW-STRETCH: what stretching strings change in p2_sized's draw curve, its limits and the shot.

    python docs/strings/DRAW-STRETCH/study.py run <case> [<case> ...]   -> scratch/drawstretch/<case>.json
    python docs/strings/DRAW-STRETCH/study.py table                     -> results.json, and README.md's tables on screen

Build p2_sized as the twin builds it (the calls of px2_twin.twin.build), limb E 37 (design case) unless the case says 35.
Simulated on assumed inputs. Tensions per string (one primary half, one cable); energies whole bow; frame B.

The shot. Today's shot model hangs a spring on the fixed-length family: T = Tp(beta) + k delta, delta counted from the
fixed length, so its latched string holds its tension without being stretched. Here the same dynamics run with the
string's whole stretch counted from brace: T = t0(beta) + k delta, with t0 the part of the brace tension that is there
at delta 0, and a potential of limb energy + T^2 / k. The bow then starts at the limb energy of the stretched latched
state. ``static_check`` compares that model held still at the latch with draw_force's own stretched solve."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
RAW = REPO / "scratch" / "drawstretch"
GRAIN_G = 0.06479891

# name: (limb E GPa, (EA primary, EA cable) kN or None = today's fixed lengths, lengths_at, draw step mm, tuned)
CASES = {
    "rigid": (37.0, None, "brace", 0.5, False),
    "rigid_half": (37.0, None, "brace", 0.25, False),
    "ea145": (37.0, (145.0, 145.0), "brace", 0.5, False),
    "ea170": (37.0, (170.0, 170.0), "brace", 0.5, False),
    "ea170_half": (37.0, (170.0, 170.0), "brace", 0.25, False),
    "rigid_fine": (37.0, None, "brace", 0.5, False),  # _fine: twice the limb steps, half the cam outline step
    "ea170_fine": (37.0, (170.0, 170.0), "brace", 0.5, False),
    "ea195": (37.0, (195.0, 195.0), "brace", 0.5, False),
    "ea222": (37.0, (222.5, 222.5), "brace", 0.5, False),
    "ea_huge": (37.0, (1e9, 1e9), "brace", 0.5, False),
    "ea170_slack": (37.0, (170.0, 170.0), "slack", 0.5, False),
    "strands13": (37.0, (130.0, 182.0), "brace", 0.5, False),  # 13 kN x 10 strands, x 14 strands
    "ea170_tuned": (37.0, (170.0, 170.0), "brace", 0.5, True),  # cable shortened to today's full-draw limb strain
    "rigid_E35": (35.0, None, "brace", 0.5, False),
    "ea170_E35": (35.0, (170.0, 170.0), "brace", 0.5, False),
}
SHOT_EA = {"ea145": 145.0, "ea170": 170.0, "ea195": 195.0, "ea222": 222.5, "ea170_tuned": 170.0, "ea170_E35": 170.0}


def _state(p, brace_u: float, st) -> dict:
    d = dict(x=p.string_x_B, F=p.hook_N, Tp=p.Tp_N, Ts=p.Ts_N, dU_limb=p.U_J - brace_u, strain=p.strain_pct,
             strain_total=p.strain_total_pct, phi=p.phi_deg)
    if st is not None:
        d["stretch_primary_mm"], d["stretch_cable_mm"] = st["mm"](p.Tp_N, p.Ts_N)
        d["dU_strings"] = st["e"](p.Tp_N, p.Ts_N)
    else:
        d["dU_strings"] = 0.0
    d["dU"] = d["dU_limb"] + d["dU_strings"]
    return d


def _with_stretch(fields, tb: float, rb: float):
    """The model's tables with the string's whole stretch in delta (module docstring). tb, rb: string tension and
    cable / string tension ratio at brace."""
    f, fam, ix = fields, fields.fam, fields.ix
    xu, h = f.tab.xu, f.tab.h
    col = lambda n: np.asarray(f.tab.cols[ix[n]], float)  # noqa: E731
    r, k = col("ratio"), col("k")
    t0 = tb * (fam.Lp + r * rb * fam.Ls) / (fam.Lp + r * r * fam.Ls)
    t0[xu < 0.0] = tb
    q = t0 * t0 / k * 1e-3  # J, both halves and both cables
    f.tab.cols[ix["tp"]] = t0.tolist()
    f.tab.cols[ix["dtp"]] = np.gradient(t0, h).tolist()
    f.tab.cols[ix["Uc"]] = (col("Uc") + q - float(np.interp(0.0, xu, q))).tolist()
    f.tab.cols[ix["dUc"]] = (col("dUc") + np.gradient(q, h) * 1e3).tolist()
    return f


def _static_min(f, s: float) -> tuple[float, float]:
    """(string tension N, V above brace J) of the modified model held still with the nock at draw s."""
    from scipy.optimize import minimize_scalar

    ix = f.ix

    def tv(b: float) -> tuple[float, float]:
        row = f.tab.at(b)
        d = float(f.spl.ev(b, s))
        return row[ix["tp"]] + row[ix["k"]] * d, row[ix["Uc"]] + (2 * row[ix["tp"]] * d + row[ix["k"]] * d * d) * 1e-3

    b0 = float(np.interp(s, f.s, f.beta))
    m = minimize_scalar(lambda b: tv(b)[1], bounds=(b0 - 3.0, b0), method="bounded", options={"xatol": 1e-7})
    t, v = tv(m.x)
    return t, v - f.fam.U_brace


def run(name: str) -> dict:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import TwinEngine
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.draw_force.stretch import StringStretch
    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.sims.shot_dynamics.sim import family_setup, simulate_kwargs
    from px2_twin.twin import build as B

    t_start = time.time()
    e, ea, at, step, tuned = CASES[name]
    defn = B.load_definition("p2_sized")
    design = B.build_design(defn)
    design.limbs_strings.E_GPa = e
    design.solver.draw_step_mm = step
    if name.endswith("_fine"):
        design.solver.elastica_rk4_steps *= 2
        design.solver.cam_polyline_step_mm /= 2.0
    cad = load_snapshot(B._v(defn, "cad_snapshot"))
    polys = B.cam_polylines(defn, design)
    lky, x_l = float(B._v(defn, "length_kink_y")), float(B._v(defn, "latched_x_B"))
    seats = B.string_seats(defn)
    nut, hook = seats["nut"].kink, seats["sliders"].kink
    stretch = None if ea is None else StringStretch(ea[0] * 1e3, ea[1] * 1e3, at)

    def draw(d, s):
        out, checks, pr, _ = SIM._solve(d, cad, probe_string_xs=[x_l], length_kink_y=lky, cam_polylines=polys,
                                        points_seat=nut, hook_seat=hook, stretch=s)
        return out, checks, pr[0]

    def shown(out, probe) -> dict:
        st = None
        if s := getattr(out, "string_stretch", None):
            e_b = s.energy_J(out.brace.Tp_N, out.brace.Ts_N)
            st = {"mm": s.stretch_mm, "e": lambda tp, ts: s.energy_J(tp, ts) - e_b}
        ub = out.brace.U_J
        return dict(brace=dict(x=out.brace.x_B, Tp=out.brace.Tp_N, Ts=out.brace.Ts_N, strain=out.brace.strain_pct),
                    latch=_state(probe, ub, st), full=_state(out.points[-1], ub, st),
                    full_hooks=_state(out.hook_points[-1], ub, st),
                    rear=_state(out.overtravel_points[-1], ub, st), stored_J=out.stored_energy_J,
                    work_energy_diff_J=out.work_energy_diff_J, peak_hook_N=out.peak_hook_N, Ls_mm=out.Ls_mm)

    res: dict = {"case": name, "E_GPa": e, "EA_kN": ea, "lengths_at": at, "draw_step_mm": step}
    if tuned:  # shorten the cable until the limb strain at full draw is today's
        ref, _, _ = draw(design, None)
        want, base = ref.points[-1].strain_pct, design.limbs_strings.delta_Ls_mm

        def miss(d_ls: float) -> float:
            design.limbs_strings.delta_Ls_mm = base + d_ls
            return draw(design, stretch)[0].points[-1].strain_pct - want

        a, b = 0.0, -0.5
        fa, fb = miss(a), miss(b)
        while abs(fb) > 1e-5:
            a, b, fa = b, b - fb * (b - a) / (fb - fa), fb
            fb = miss(b)
        res["cable_change_mm"] = b
    out, checks, probe = draw(design, stretch)
    res.update(shown(out, probe))
    res["curve"] = [[p.string_x_B, p.hook_N, p.strain_pct] for p in out.points]
    res["curve_hooks"] = [[p.string_x_B, p.hook_N, p.strain_pct] for p in out.hook_points + out.overtravel_points[1:]]
    res["checks"] = {c.id: c.status for c in checks}
    cs, cs_checks = TwinEngine().sims["carriage_statics"].run(design, cad, {"draw_force": out})
    res["hand"] = {k: v for k, v in cs.model_dump(mode="json").items() if "hand" in k and isinstance(v, (int, float))}
    res["cs_checks"] = {c.id: [c.value, c.limit, c.status] for c in cs_checks}
    print(name, "draw done", round(time.time() - t_start), "s", flush=True)

    if name in SHOT_EA:
        nky, nkr = B.nock_kink(defn)
        setup = family_setup(design, cad, nky, lky, B.cam_mass_overrides(defn, design, cad), polys, nkr)
        _, pr = SIM.solve_at_string_x(design, cad, [x_l], kink_y=nut[0], length_kink_y=lky, cam_polylines=polys,
                                      kink_r=nut[1])
        ub = float(setup.family.U_brace)
        fam, ea_n = setup.family, SHOT_EA[name] * 1e3
        nk, npr = SIM.solve_at_string_x(design, cad, [x_l], kink_y=nky, length_kink_y=lky, cam_polylines=polys,
                                        kink_r=nkr, stretch=stretch)
        rows = {}
        for dt in (0.5, 0.25):
            kw = simulate_kwargs(dt)
            f = setup.fields(ea_n)
            old = simulate(f, 190.0 * GRAIN_G, float(pr[0].U_J) - ub, x_l, **kw)
            f222 = simulate(setup.fields(222.5e3), 190.0 * GRAIN_G, float(pr[0].U_J) - ub, x_l, **kw)
            b_l = f.beta_at_energy(res["latch"]["dU_limb"])
            g = _with_stretch(setup.fields(ea_n), float(fam.Tp[0]), float(fam.Ts[0] / fam.Tp[0]))
            new = simulate(g, 190.0 * GRAIN_G, g.uc(b_l) - ub, x_l, **kw)
            t_s, v_s = _static_min(g, float(fam.x_brace - x_l))
            s_ = nk.string_stretch
            rows[str(dt)] = {
                k: dict(v=r.v_bolt_mps, KE=r.KE_bolt_J, eff=r.efficiency, Tp=r.Tp_peak_N, Ts=r.Ts_peak_N,
                        pin=r.axle_peak_N, clamp=r.clamp_peak_N, T_release=r.T_release_N,
                        residual_J=r.energy_residual_max_J, partition=r.exit_partition_J)
                for k, r in (("today", old), ("stretch", new), ("today_EA222.5", f222))}
            rows[str(dt)]["static_check"] = dict(
                model_T_N=t_s, draw_force_T_N=npr[0].Tp_N, model_E_J=v_s,
                draw_force_E_J=npr[0].U_J - nk.brace.U_J + s_.energy_J(npr[0].Tp_N, npr[0].Ts_N)
                - s_.energy_J(nk.brace.Tp_N, nk.brace.Ts_N))
        res["shot"] = dict(EA_kN=SHOT_EA[name], E_latch_today_J=float(pr[0].U_J) - ub, dt_us=rows)
    res["seconds"] = round(time.time() - t_start)
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, "done", res["seconds"], "s", flush=True)
    return res


def table() -> None:
    """The committed results (rounded raw numbers, no curves but the 10 mm one) and the tables of README.md."""
    raw = {c: json.loads((RAW / f"{c}.json").read_text(encoding="utf-8")) for c in CASES}
    rnd = lambda o: ({k: rnd(v) for k, v in o.items()} if isinstance(o, dict) else [rnd(v) for v in o]  # noqa: E731
                     if isinstance(o, list) else round(o, 5) if isinstance(o, float) else o)
    draws = list(range(20, 141, 10))

    def at_draws(r: dict, key: str) -> list[float]:
        c = np.array(sorted(r[key], key=lambda q: -q[0]))
        return [float(np.interp(d, raw["rigid"]["brace"]["x"] - c[:, 0], c[:, 1])) for d in draws]

    out = {"task": "DRAW-STRETCH", "label": "simulated on assumed inputs (p2_sized; string EA, limb thickness, masses)",
           "script": "docs/strings/DRAW-STRETCH/study.py",
           "curve": {"draw_from_brace_mm": draws, **{f"{c}_{k}": at_draws(raw[c], k) for c in
                     ("rigid", "ea145", "ea170", "ea195") for k in ("curve", "curve_hooks")}},
           "ea_huge_max_dF_N": max(float(np.abs(np.array(raw["rigid"][k]) - np.array(raw["ea_huge"][k]))[:, 1].max())
                                   for k in ("curve", "curve_hooks")),
           "step_0.5_vs_0.25_max_rel": max(abs(raw[a][w][q] / raw[a + "_half"][w][q] - 1.0) for a in ("rigid", "ea170")
                                           for w in ("latch", "full", "rear") for q in ("F", "dU", "strain")),
           "fine_vs_nominal": {a: {f"{w}_{q}": raw[a + "_fine"][w][q] - raw[a][w][q] for w in ("latch", "rear")
                                   for q in ("F", "dU", "strain")} for a in ("rigid", "ea170")},
           "cases": {c: {k: v for k, v in r.items() if k not in ("curve", "curve_hooks", "seconds")}
                     for c, r in raw.items()}}
    (HERE / "results.json").write_text(json.dumps(rnd(out), indent=1) + "\n", encoding="utf-8", newline="\n")

    cols = ["rigid", "ea145", "ea170", "ea195"]
    rows = [("Brace, string / cable N", lambda r: f"{r['brace']['Tp']:.1f} / {r['brace']['Ts']:.1f}"),
            ("Latched on the nut, N", lambda r: f"{r['latch']['F']:.1f}"),
            ("Full draw on the hooks, N", lambda r: f"{r['full_hooks']['F']:.1f}"),
            ("Rear stop on the hooks, N", lambda r: f"{r['rear']['F']:.1f}"),
            ("Energy latched: limbs + strings = total, J", lambda r: f"{r['latch']['dU_limb']:.2f} + "
             f"{r['latch']['dU_strings']:.2f} = {r['latch']['dU']:.2f}"),
            ("Limb strain, full draw, bending / with membrane, %", lambda r: f"{r['full_hooks']['strain']:.4f} / "
             f"{r['full_hooks']['strain_total']:.4f}"),
            ("Limb strain, rear stop, bending / with membrane, %", lambda r: f"{r['rear']['strain']:.4f} / "
             f"{r['rear']['strain_total']:.4f}"),
            ("Highest hand force, N", lambda r: f"{r['hand']['hand_peak_whole_travel_N']:.1f}"),
            ("Stretch latched, string half / cable, mm", lambda r: "0 / 0" if r["EA_kN"] is None else
             f"{r['latch']['stretch_primary_mm']:.2f} / {r['latch']['stretch_cable_mm']:.2f}")]
    for n, fn in rows:
        print(f"| {n} | " + " | ".join(fn(raw[c]) for c in cols) + " |")
    print()
    for c in ("rigid", "ea170", "ea170_slack", "strands13", "ea170_tuned", "rigid_E35", "ea170_E35", "ea222"):
        r = raw[c]
        print(f"| {c} | {r['latch']['F']:.1f} | {r['rear']['F']:.1f} | {r['latch']['dU']:.2f} | "
              f"{r['full_hooks']['strain_total']:.4f} | {r['hand']['hand_peak_whole_travel_N']:.1f} |")
    print()
    for c in SHOT_EA:
        d = raw[c]["shot"]["dt_us"]["0.25"]
        a, b = d["today"], d["stretch"]
        print(f"| {c} | " + " | ".join(f"{a[k]:.{n}f} / {b[k]:.{n}f}" for k, n in
                                       (("KE", 2), ("v", 1), ("Tp", 0), ("Ts", 0), ("pin", 0), ("clamp", 0))) + " |")
    print()
    for i, d in enumerate(draws):
        print(f"| {d} | " + " | ".join(f"{out['curve'][c + '_curve_hooks'][i]:.1f}" for c in cols) + " |")
    print("huge", out["ea_huge_max_dF_N"], "step", out["step_0.5_vs_0.25_max_rel"], "fine", out["fine_vs_nominal"])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        for c in sys.argv[2:]:
            run(c)
    else:
        table()
