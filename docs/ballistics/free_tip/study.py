"""SHOT-FREE-TIP batch: limit checks, convergence and the load table of the free-tip shot model.

    python -m docs.ballistics.free_tip.study cases            build the cases once (scratch/ft/ft_*.pkl, about 10 min)
    python -m docs.ballistics.free_tip.study <group> [...]     groups: limits pick converge sens loads (4 processes)

Results are appended to docs/ballistics/free_tip/runs.json, one record per run, keyed by the group and its settings;
a record already there is not run again. Loads per side, N. Everything simulated on assumed inputs.
"""

from __future__ import annotations

import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCR = REPO / "scratch" / "ft"
OUT = HERE / "runs.json"
GRAIN_G = 0.06479891


def cases() -> None:
    """p2_sized at limb E 37 and 35 (DRYFIRE-EA-LOAD's setup_case), and BAL-04's own build (STR-03 pick)."""
    from docs.dryfire.ea_load.ea_load_study import definition, setup_case
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.shot_dynamics import after_shot_pick as asp
    from px2_twin.sims.shot_dynamics.free_tip import make_case
    from px2_twin.twin.build import _v, build_design, cam_polylines, string_seats

    SCR.mkdir(parents=True, exist_ok=True)
    d = definition(False)
    nut, lky = string_seats(d)["nut"], float(_v(d, "length_kink_y"))
    for e in (37.0, 35.0):
        if (SCR / f"ft_E{e:g}.pkl").exists():
            continue
        c = setup_case(d, e)
        des = build_design(d)
        des.limbs_strings.E_GPa = e
        cad = load_snapshot(_v(d, "cad_snapshot"))
        polys = cam_polylines(d, des)
        _, pr = SIM.solve_at_string_x(des, cad, [c["x_l"]], kink_y=nut.kink_y_B, length_kink_y=lky, cam_polylines=polys,
                                      kink_r=nut.kink_r_mm)
        k = make_case(c["setup"], des, cad, polys, pr[0], c["x_l"], c["e_shot"], (nut.kink_y_B, nut.kink_r_mm))
        (SCR / f"ft_E{e:g}.pkl").write_bytes(pickle.dumps(k))
        print(f"E {e:g}", flush=True)
    asp._init()
    x = asp._CTX
    des, cad = x["d"], load_snapshot()
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    polys = cam_polylines_d(des.solver.cam_polyline_step_mm)
    _, pr = SIM.solve_at_string_x(des, cad, [asp.X_LATCHED], kink_y=asp.BUILD_LKY, length_kink_y=asp.BUILD_LKY,
                                  cam_polylines=polys)
    k = make_case(x["s"], des, cad, polys, pr[0], asp.X_LATCHED, x["e"], (asp.BUILD_LKY, float(x["s"].family.pin_r)))
    (SCR / "ft_pick.pkl").write_bytes(pickle.dumps(k))
    print("pick", flush=True)


def groups() -> dict[str, list[dict]]:
    lim = [dict(kind="lumped")]
    lim += [dict(kind="bal11", n=n) for n in (4, 8, 16)]
    lim += [dict(kind="locked", n=n, end="family", recover="mean") for n in (1, 4, 8, 16)]
    lim += [dict(kind="locked", n=8, end="family", recover="end")]
    lim += [dict(kind="lumped", arc="signed")]
    lim += [dict(kind="locked", n=n, end="cam", recover="end") for n in (1, 4, 8, 16, 32)]
    pick = [dict(kind=k, case="pick", gr=154.0, ea=300.0, **o) for k, o in (
        ("lumped", {}), ("bal11", dict(n=8)), ("bal11", dict(n=8, all=True)),
        ("locked", dict(n=1, end="family", recover="mean")), ("locked", dict(n=8, end="family", recover="mean")),
        ("locked", dict(n=8, end="cam", recover="end")), ("free", dict(n=8, split_ea=False)),
        ("free", dict(n=16, split_ea=False)))]
    conv = [dict(kind="free", n=n) for n in (1, 4, 6, 8, 12, 16, 24)]
    conv += [dict(kind="free", n=n, dt=dt) for n in (8, 16) for dt in (0.5, 0.125) if (n, dt) != (16, 0.5)]
    conv += [dict(kind="free", n=n, n_limb=24) for n in (8, 16)]
    conv += [dict(kind="free", n=16, n_cable=8), dict(kind="free", n=8, n_cable=16)]
    sens = [dict(kind="free", n=16, **o) for o in (
        dict(zeta_wave=0.02), dict(zeta_wave=0.15), dict(zeta=0.0), dict(zeta=0.025), dict(zeta=0.1), dict(split_ea=False),
        dict(bearing_mu=0.0), dict(bearing_mu=0.15), dict(limb_eta=0.005), dict(limb_eta=0.05), dict(start="nock"),
        dict(tip=0.97), dict(tip=1.03))]
    sens += [dict(kind="free", n=16, ea=ea, zeta=0.025) for ea in (170.0, 250.0)]  # the two largest one-at-a-time effects together
    sens += [dict(kind="free", n=n, ea=170.0, zeta=0.025) for n in (8, 24)]  # that corner is the highest: is it converged
    sens += [dict(kind="lumped", zeta=z) for z in (0.0, 0.025, 0.1)]
    loads = []
    for case, ea in (("E37", 222.5), ("E37", 170.0), ("E37", 209.0), ("E37", 250.0), ("E35", 222.5), ("E35", 170.0), ("E35", 250.0)):
        for gr in (190.0, 250.0, 400.0):
            loads.append(dict(kind="lumped", case=case, ea=ea, gr=gr))
            loads += [dict(kind="free", n=n, case=case, ea=ea, gr=gr)
                      for n in ((8, 16, 24) if (case, ea) == ("E37", 222.5) else (16,))]
    return dict(limits=lim, pick=pick, converge=conv, sens=sens, loads=loads)


def key(j: dict) -> str:
    return json.dumps(dict(case="E37", gr=190.0, ea=222.5) | j, sort_keys=True)


def one(j: dict) -> dict:
    import numpy as np

    from px2_twin.sims.shot_dynamics import free_tip as ft
    from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
    from px2_twin.sims.shot_dynamics.model import Fields, simulate

    t0 = time.time()
    j = dict(case="E37", gr=190.0, ea=222.5) | j
    k = pickle.loads((SCR / f"ft_{j['case']}.pkl").read_bytes())
    g, ea, kind = j["gr"] * GRAIN_G, j["ea"] * 1e3, j["kind"]
    if kind != "free":
        f = k["setup"].fields(ea)
    if kind == "lumped":
        if j.get("arc") == "signed":  # the stretch table with the nock arc's sign right in front of the string's line
            fam = f.fam
            trk = ft.CamTrack(k["polys"][0])
            w = {a: (b.copy() if hasattr(b, "copy") else b) for a, b in f.wrap.items()}
            r = fam.pin_r * 1e-3
            for a, b in enumerate(w["beta"]):
                row = f.bow(float(b))
                ax, ph = (row[f.ix["axx"]] * 1e-3, row[f.ix["axy"]] * 1e-3), float(np.radians(row[f.ix["phi"]]))
                for c, s in enumerate(w["s"]):
                    if s < 0.0:
                        cen = ((fam.x_brace - s) * 1e-3 + r, fam.kink_y * 1e-3)
                        al = ft.first_alpha(k["polys"][0], trk, True, cen, r, ax, ph)
                        psi = 0.5 * np.pi - (al + ph)
                        psi = (psi + np.pi) % (2 * np.pi) - np.pi
                        w["delta"][a, c] -= 2e3 * r * max(-psi, 0.0)
            f = Fields(fam, ea, k["polys"][0], wrap_table=w)
        r = simulate(f, g, k["e_shot"], k["x_l"], dt_us=0.5, **{a: j[a] for a in ("zeta",) if a in j})
        pk = dict(Tp=r.Tp_peak_N, Ts=r.Ts_peak_N, pin=r.axle_peak_N, clamp=r.clamp_peak_N)
        out = dict(v=r.v_bolt_mps, KE=r.KE_bolt_J, t_exit=r.t_exit_ms, res_mJ=1e3 * r.energy_residual_max_J, peaks=pk, t_Ts=r.Ts_peak_t_ms)
    elif kind == "bal11":
        o = LossOptions(string_segments=j["n"])
        if j.get("all"):
            from px2_twin.sims.shot_dynamics.losses_study import NOMINAL

            o = LossOptions(limb_t_mm=5.0, **NOMINAL)
        r = simulate_losses(f, k["setup"], o, g, k["e_shot"], k["x_l"], dt_us=0.25)
        out = dict(v=r.v_bolt_mps, KE=r.KE_bolt_J, t_exit=r.t_exit_ms, res_mJ=1e3 * r.energy_residual_max_J,
                   peaks={a: float(b) for a, b in r.peaks.items()}, t_Ts=r.peaks_t_ms["Ts"], t_clamp=r.peaks_t_ms["clamp"])
    else:
        o = dict(t_max_ms={190.0: 9.0, 154.0: 8.5}.get(j["gr"], 10.5 if j["gr"] < 300 else 13.0), dt_us=j.get("dt", 0.25))
        if kind == "locked":
            o |= dict(n_primary=j["n"], end=j["end"], recover=j["recover"])
            if j["end"] == "family":  # the older models stop when the bow has turned back (8.07 ms at 190 gr)
                o["t_max_ms"] = {190.0: 8.07, 154.0: 7.79}[j["gr"]]
            r = ft.shoot_locked(k, f, g, ft.FreeTipOptions(**o))
        else:
            o |= dict(n_primary=j["n"], n_cable=j.get("n_cable", j["n"]))
            o |= {a: j[a] for a in ("n_limb", "zeta", "zeta_wave", "split_ea", "bearing_mu", "limb_eta") if a in j}
            if j.get("start") == "nock":  # held on the nock's own path: no slack at release
                k["nut_kink"] = None
            if "tip" in j:  # tip assembly mass (73 g) times this
                k["setup"].family.bodies["tip_rest_kg"] += (j["tip"] - 1.0) * 0.07308
            r = ft.shoot(k, ea, g, ft.FreeTipOptions(**o))
        h = r.history
        i = max(range(len(h["Ts_knob"])), key=lambda a: h["Ts_knob"][a])
        early = [a for a, t in enumerate(h["t_ms"]) if t < r.t_exit_ms - 1.0]
        out = dict(v=r.v_bolt_mps, KE=r.KE_bolt_J, t_exit=r.t_exit_ms, res_mJ=1e3 * r.residual_max_J, peaks=r.peaks,
                   t_Ts=r.peaks_t_ms["Ts"], t_clamp=r.peaks_t_ms["clamp"], s_at_Ts=h["s_mm"][i], E_start_J=r.E_start_J,
                   snap={a: max(h[a][b] for b in early) for a in ("Tp_nock", "Ts_knob", "pin", "clamp")},
                   info={a: b for a, b in r.info.items()})
    return dict(j, **out, secs=round(time.time() - t0, 1))


def main(args: list[str]) -> None:
    if args == ["cases"]:
        return cases()
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    js = [j for a in args for j in groups()[a] if key(j) not in db]
    print(len(js), "runs", flush=True)
    with ProcessPoolExecutor(4) as ex:
        fu = {ex.submit(one, j): j for j in js}
        for x in as_completed(fu):
            j = fu[x]
            try:
                r = x.result()
            except Exception as err:  # noqa: BLE001 - one failed run is reported, the others go on
                print("FAILED", key(j), repr(err), flush=True)
                continue
            db[key(j)] = r
            p = r["peaks"]
            print(key(j), f"v {r['v']:.2f} Tp {p['Tp']:.0f} Ts {p['Ts']:.0f} pin {p['pin']:.0f} clamp {p['clamp']:.0f}",
                  f"tTs {r['t_Ts']:.2f} tx {r['t_exit']:.2f} res {r['res_mJ']:.2f} {r['secs']}s", flush=True)
            if OUT.exists():  # another batch may have written meanwhile
                db = json.loads(OUT.read_text(encoding="utf-8")) | db
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
