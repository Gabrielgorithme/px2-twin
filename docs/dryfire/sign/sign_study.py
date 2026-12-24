"""DRYFIRE-SIGN: the dry fire and the shot with the string's arc on the nock counted with its sign, old beside new.

    python -m docs.dryfire.sign.sign_study cases     the bow at limb E 37 and 35, stretch tables old and new (scratch/sign)
    python -m docs.dryfire.sign.sign_study hand      one position past the straight line, worked three ways
    python -m docs.dryfire.sign.sign_study lumped    the load table: old / new, E, cord EA, damping; shots; table step
    python -m docs.dryfire.sign.sign_study locked    second method: free_tip's own string-on-cam geometry, one piece
    python -m docs.dryfire.sign.sign_study cams      the same with the cam saved in his CAD (d13) and CAM-TRACKS' t5
    python -m docs.dryfire.sign.sign_study chain     the string and cable as chains, limb tip and cam free

Results in sign.json beside this file, one record per run; a record already there is not run again. The setup is
DRYFIRE-EA-LOAD's (docs/dryfire/ea_load/ea_load_study.py). "old" puts the unsigned arc back on top of the corrected
wrap routine. Loads per side, N: Tp string half, Ts cable, pin cam on its axle, clamp tip assembly on the limb.
Simulated on assumed inputs (cord EA, damping, masses, limb E)."""

from __future__ import annotations

import contextlib
import inspect
import json
import math
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCR = REPO / "scratch" / "sign"
OUT = HERE / "sign.json"
KEYS = ("Tp", "Ts", "pin", "clamp")
GRAIN_G = 0.06479891
EA_DESIGN = 312.8
T_END_MS = 8.5


@contextlib.contextmanager
def unsigned():
    """The wrap angle as it was before DRYFIRE-SIGN: acos, positive on both sides of the straight line."""
    from px2_twin.sims.draw_force import sim

    new = sim._nock_wrap_angle
    sim._nock_wrap_angle = lambda u: abs(new(u))
    try:
        yield
    finally:
        sim._nock_wrap_angle = new


def cam_definition(step: Path, name: str) -> dict:
    """p2_sized with this cam's mass, axle inertia and centre of mass, as docs/cam_dryproof/price.py does it."""
    from docs.cam_dryproof.price import props
    from docs.dryfire.ea_load.ea_load_study import definition
    from px2_twin.twin import build as B

    d = json.loads(json.dumps(definition(False)))
    c = d["cam_mass_properties"]
    rec = json.loads(B._repo_path(c["file"]).read_text(encoding="utf-8"))
    k = rec["components"][c["component"]]
    m0, I0, c0 = props("docs/fe/inputs/LeftCam_FLOOR_rampdown.step")  # the cam that record was taken from
    m1, I1, c1 = props(step)
    m, com = float(k["mass_g"]), np.array(k["part_frame"]["com_mm"], float)
    k["mass_g"] = m + m1 - m0
    k["part_frame"]["com_mm"] = ((m * com + m1 * c1 - m0 * c0) / (m + m1 - m0)).tolist()
    k["part_frame"]["I_axle_gmm2"] = float(k["part_frame"]["I_axle_gmm2"]) + I1 - I0
    f = SCR / f"cam_{name}.json"
    f.write_text(json.dumps(rec), encoding="utf-8", newline="\n")
    d["cam_mass_properties"]["file"] = str(f.relative_to(REPO)).replace("\\", "/")
    if d.get("tip_assembly_mass"):
        d["tip_assembly_mass"]["value"] = float(d["tip_assembly_mass"]["value"]) + m1 - m0
    print(name, round(m1, 3), "g", round(I1, 1), "g mm2", flush=True)
    return d


CAMS = {"d13": "docs/fe/inputs/LeftCam_2026-12-23_dp4.step", "t5": "scratch/sign/t5.step"}  # the saved cam's export; CAM-TRACKS' shape, copied from its branch


def build_case(name: str) -> None:
    """name: 'E37', 'E35' (today's twin build) or a cam of CAMS at limb E 37."""
    from docs.dryfire.ea_load.ea_load_study import definition, setup_case
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.shot_dynamics.free_tip import make_case
    from px2_twin.sims.shot_dynamics.model import build_wrap_table, family_beta
    from px2_twin.sims.shot_dynamics.past_brace import past_wrap_table
    from px2_twin.twin.build import _v, build_design, cam_polylines, string_seats

    p = SCR / f"case_{name}.pkl"
    if p.exists():
        return
    t0 = time.time()
    e = float(name[1:]) if name[0] == "E" else 37.0
    d = definition(False) if name[0] == "E" else cam_definition(CAMS[name], name)
    nut, lky = string_seats(d)["nut"], float(_v(d, "length_kink_y"))
    c = setup_case(d, e)
    s, ps = c["setup"], c["poses"]
    fam, b = s.family, family_beta(s.family)
    c["dry"] = {"new": c.pop("tab")}
    c["shot"] = {"new": build_wrap_table(fam, b, s.cam_polyline)}
    if name[0] == "E":
        c["dry"]["fine"] = past_wrap_table(fam, b, s.cam_polyline, ps, s_min=-80.0, s_step_near=0.5)
    with unsigned():
        c["dry"]["old"] = past_wrap_table(fam, b, s.cam_polyline, ps, s_min=-80.0)
        c["shot"]["old"] = build_wrap_table(fam, b, s.cam_polyline)
    des = build_design(d)
    des.limbs_strings.E_GPa = e
    cad = load_snapshot(_v(d, "cad_snapshot"))
    polys = cam_polylines(d, des)
    _, pr = SIM.solve_at_string_x(des, cad, [c["x_l"]], kink_y=nut.kink_y_B, length_kink_y=lky, cam_polylines=polys,
                                  kink_r=nut.kink_r_mm)
    c["ft"] = make_case(s, des, cad, polys, pr[0], c["x_l"], c["e_shot"], (nut.kink_y_B, nut.kink_r_mm))
    p.write_bytes(pickle.dumps(c))
    print(p.name, f"{time.time() - t0:.0f} s", flush=True)


def cases() -> None:
    SCR.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(build_case, ("E37", "E35", *CAMS)))


def load(e: float, cam: str | None = None) -> dict:
    return pickle.loads((SCR / f"case_{cam or f'E{e:g}'}.pkl").read_bytes())


def whole(model):
    """model.simulate without its early end (nock and bow both on the way back), which can fall between the first stop's
    two cable maxima (DRYFIRE-EA-LOAD's whole_window)."""
    src, end = inspect.getsource(model.simulate), "(s < 0.0 and sd > 0.0 and bd > 0.0) or "
    assert src.count(end) == 1
    ns = dict(vars(model))
    exec(compile("from __future__ import annotations\n" + src.replace(end, ""), "simulate_whole", "exec"), ns)
    return ns["simulate"]


def one(j: dict) -> dict:
    from px2_twin.sims.shot_dynamics import free_tip as ft
    from px2_twin.sims.shot_dynamics import model
    from px2_twin.sims.shot_dynamics.model import Fields
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace

    t0, c = time.time(), load(j["E"], j.get("cam"))
    s, ea, z, g = c["setup"], j["ea"] * 1e3, j["zeta"], j.get("gr", 0.0) * GRAIN_G
    if j["kind"] == "shot":
        r = model.simulate(Fields(s.family, ea, s.cam_polyline, wrap_table=c["shot"][j["arc"]]), g, c["e_shot"], c["x_l"],
                           zeta=z, dt_us=0.5)
        out = dict(peak=dict(Tp=r.Tp_peak_N, Ts=r.Ts_peak_N, pin=r.axle_peak_N, clamp=r.clamp_peak_N), v=r.v_bolt_mps,
                   KE=r.KE_bolt_J, s_exit=r.s_exit_mm, s_at_Ts=r.Ts_peak_s_mm, s_min=min(r.history["s_mm"]),
                   res_mJ=1e3 * r.energy_residual_max_J)
    elif j["kind"] == "dry":
        f = fields_past_brace(s, ea, c["dry"][j["arc"]], c["poses"], c["free"])
        r = whole(model)(f, 0.0, c["e_shot"], c["x_l"], zeta=z, dry_fire_past_brace=True, t_max_ms=T_END_MS,
                         dt_us=j.get("dt", 0.5))
        out = dict(peak={k: r.stop_peaks[k] for k in KEYS}, t_Ts=r.stop_peaks_t_ms["Ts"], s_at_Ts=r.stop_peaks_s_mm["Ts"],
                   beta_at_Ts=r.stop_peaks_beta_mm["Ts"], s_min=min(r.history["s_mm"]), beta_min=min(r.history["beta_mm"]),
                   crossing={k: r.at_brace[k] for k in KEYS}, res_mJ=1e3 * r.energy_residual_max_J)
    else:
        o = dict(dt_us=j.get("dt", 0.25), t_max_ms=j.get("t_end", 8.0), zeta=z, n_primary=j["n"])
        if j["kind"] == "locked":
            f = fields_past_brace(s, ea, c["dry"]["new"], c["poses"], c["free"])
            r = ft.shoot_locked(c["ft"], f, g, ft.FreeTipOptions(end="cam", recover="end", **o))
        else:
            r = ft.shoot(c["ft"], ea, g, ft.FreeTipOptions(n_cable=j["n"], **o))
        h = r.history
        i = int(np.argmax(h["Ts_knob"]))
        out = dict(peak={k: r.peaks[k] for k in KEYS}, peaks=r.peaks, t_peaks=r.peaks_t_ms, t_Ts=h["t_ms"][i],
                   s_at_Ts=h["s_mm"][i], s_min=min(h["s_mm"]), res_mJ=1e3 * r.residual_max_J, info=r.info)
    return dict(j, **out, secs=round(time.time() - t0, 1))


def groups() -> dict[str, list[dict]]:
    d = dict(kind="dry")
    lum = [dict(d, arc=a, E=e, ea=ea, zeta=z) for a in ("old", "new") for e in (37.0, 35.0) for ea in (222.5, EA_DESIGN)
           for z in (0.025, 0.05, 0.1)]
    lum += [dict(d, arc="new", E=37.0, ea=EA_DESIGN, zeta=z) for z in (0.0, 0.15)]
    lum += [dict(d, arc="fine", E=37.0, ea=EA_DESIGN, zeta=0.05), dict(d, arc="new", E=37.0, ea=EA_DESIGN, zeta=0.05, dt=0.25)]
    lum += [dict(kind="shot", arc=a, E=e, ea=222.5, zeta=0.05, gr=gr) for a in ("old", "new") for e in (37.0, 35.0)
            for gr in (190.0, 250.0, 400.0)]
    lum += [dict(kind="shot", arc="new", E=37.0, ea=222.5, zeta=z, gr=190.0) for z in (0.025, 0.1)]
    b = dict(E=37.0, zeta=0.05)
    cams = [dict(b, kind="dry", arc=a, ea=EA_DESIGN, cam=c, zeta=z) for c in CAMS for a in ("old", "new") for z in (0.05, 0.025)]
    cams += [dict(b, kind="shot", arc=a, ea=222.5, gr=190.0, cam=c) for c in CAMS for a in ("old", "new")]
    cams += [dict(b, kind="free", n=16, ea=EA_DESIGN, cam=c, zeta=z) for c in CAMS for z in (0.05, 0.025)]
    return dict(lumped=lum, cams=cams,
                locked=[dict(b, kind="locked", n=1, ea=ea, dt=0.5) for ea in (EA_DESIGN, 222.5)],
                chain=[dict(b, kind="free", n=n, ea=EA_DESIGN) for n in (1, 8, 16, 24)]
                + [dict(b, kind="free", n=16, ea=EA_DESIGN, zeta=z) for z in (0.025, 0.1)]
                + [dict(b, kind="free", n=16, ea=222.5)])


def key(j: dict) -> str:
    return json.dumps(j, sort_keys=True)


def save(d: dict) -> None:
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


def hand() -> dict:
    """E 37, the bow at its deepest past-brace pose of the design dry fire, the nock 17 mm in front of brace: the string's
    length from the centre line to the cam's fixed end by the old rule, the new rule, and a string drawn point by point."""
    from px2_twin.sims.draw_force.sim import _primary_wrap

    c = load(37.0)
    fam, (p, s, tau) = c["setup"].family, c["setup"].cam_polyline
    q = min(c["poses"], key=lambda a: abs(a.beta_mm + 6.0))
    x_n, r = fam.x_brace + 17.0, fam.pin_r
    a = (p, s, tau, fam.kink_y, r, np.array(q.axle_xy), q.phi_deg, x_n + r)
    w = _primary_wrap(*a)
    with unsigned():
        old = _primary_wrap(*a)["L"]
    # drawn: the shortest string from the centre-line point over the cam's track (every polyline vertex tried as the
    # last contact), then the length left on the cam; no nock arc anywhere
    ph = math.radians(q.phi_deg)
    P = np.asarray(p, float) @ np.array([[math.cos(ph), math.sin(ph)], [-math.sin(ph), math.cos(ph)]]) + np.array(q.axle_xy)
    leg = np.hypot(P[:, 0] - x_n, P[:, 1] - fam.kink_y)
    i = int(np.argmin(np.hypot(*(P - w["t"]).T)))
    drawn = float(leg[i] + s[i] + fam.kink_y)
    th = math.acos(-w["u"][1])
    return dict(E=37.0, beta_mm=q.beta_mm, nock_in_front_of_brace_mm=17.0, nock_x=x_n, tangent_xy=[float(v) for v in w["t"]],
                nock_r_mm=r, angle_deg=math.degrees(th), arc_mm=r * th, span_mm=float(w["span"]),
                on_cam_mm=float(w["L"] - w["span"] + r * th - fam.kink_y), L_old=float(old), L_new=float(w["L"]), L_drawn=drawn,
                straight_leg_mm=float(leg[i]))


def main(args: list[str]) -> None:
    if args == ["cases"]:
        return cases()
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"note": __doc__.split("\n\n")[-1], "runs": {}}
    if args == ["hand"]:
        d["hand"] = hand()
        print(json.dumps(d["hand"], indent=1))
        return save(d)
    js = [j for a in args for j in groups()[a] if key(j) not in d["runs"]]
    print(len(js), "runs", flush=True)
    with ProcessPoolExecutor(4) as ex:
        fu = {ex.submit(one, j): j for j in js}
        for x in as_completed(fu):
            j = fu[x]
            try:
                r = x.result()
            except Exception as err:  # noqa: BLE001 - recorded as it is
                r = dict(j, error=repr(err)[:300])
            d["runs"][key(j)] = r
            save(d)
            print(key(j), {k: round(v) for k, v in r.get("peak", {}).items()} or r.get("error"),
                  {k: round(r[k], 2) for k in ("s_at_Ts", "beta_at_Ts", "s_min", "KE", "res_mJ", "t_Ts") if k in r}, r.get("secs"), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
