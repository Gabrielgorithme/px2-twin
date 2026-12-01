"""BAL-03 study: every table of docs/ballistics/shot_dynamics.md.

    python -m px2_twin.sims.shot_dynamics.study <out.txt> [<sweep.csv>]
    python -m px2_twin.sims.shot_dynamics.study --convergence <out.txt>
    python -m px2_twin.sims.shot_dynamics.study --axle-friction <out.txt>

Single process each (main study 4 to 8 min on Winder, convergence 3 to 6 min; they can run side by side). Frozen
preset (E 35 GPa assumed); the build string is STR-11's (length kink 3.5236, Lp 184.810; docs/strings/
cad_string_path.md, merged); the handoff string is draw_force's default (length kink 5.352). Every number printed
is simulated on assumed masses, EA, damping, friction and E.
"""

from __future__ import annotations

import csv
import sys
import time

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import Fields, bal02_wrap_table, build_wrap_table, simulate
from px2_twin.sims.shot_dynamics.sim import CROSSBOW_MASS_G, GRAIN_G, nut_kink_y

PRESET = "frozen_2026_11_29"
X_LATCHED = -183.135  # latch_contact on Winder, frozen preset (STR-11 uses the same x)
BUILD_LKY = 3.5236  # STR-11 build string: length defined on the nut path (Lp 184.810)
NOCK_KY = 1.25  # half the 2.5 mm flat tang (CAD_CHANGES section 10; asbuilt presets), assumed
KINKS = (NOCK_KY, 3.5236, 5.352)
NUT_TODAY, NUT_FROZEN = 3.5236, 3.3736  # STR-11 section 0: today's NutV2 (CAD) and the frozen-design nut (derived)
# STR-11 (merged), docs/strings/cad_string_path.md section 9 / cad_string_path_metrics.json; E 35
E_RIGID = 19.567  # build string on the nut, rigid string = lengths are loaded lengths
E_UNSTRETCHED = {600e3: 19.512, 300e3: 19.458, 150e3: 19.351, 75e3: 19.140}  # lengths are unstretched lengths
E_BY_MODULUS = {30.0: 16.771, 40.0: 22.362}  # rigid, build string (SUP 11:10)
BOLTS = (154.0, 250.0, 400.0)
SWEEP_BOLTS = (154.0, 200.0, 250.0, 300.0, 350.0, 400.0)
SWEEP_EA = (75e3, 150e3, 300e3, 600e3, 1200e3)
BAL02_REF = {154.0: 58.32, 250.0: 47.44, 400.0: 38.13}  # reference_2dof, docs/ballistics/shot_energy.md section 3
BAL02_RESULT = {154.0: 57.48, 250.0: 47.27, 400.0: 38.10}  # BAL-02 as merged (closure), same section
DRY_BRACE_KEYS = ("Tp", "Ts", "cam", "pin", "clamp")


def _p(out, *a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    out.append(s)


def left_in_bow(p: dict) -> float:
    return p["nock_string_KE_J"] + p["bow_KE_J"] + p["bow_PE_above_brace_J"] + p["string_stretch_J"]


def shot_line(r) -> str:
    v = r.v_bolt_mps if r.bolt_g > 0 else (r.nock_speed_brace_mps or 0.0)
    s = (f"v {v:8.3f} m/s  KE {r.KE_bolt_J:6.3f} J  eff {r.efficiency:.4f}  t_exit {r.t_exit_ms:6.3f} ms  "
         f"taut {r.t_first_taut_ms:5.3f} ms  Tp launch {r.Tp_peak_on_N:6.1f} N @ {r.Tp_peak_on_s_mm:6.2f}  "
         f"Tp run {r.Tp_peak_N:6.1f} N @ {r.Tp_peak_s_mm:6.2f} ({r.Tp_peak_t_ms:6.3f} ms)  Ts {r.Ts_peak_N:6.1f} (min {r.Ts_min_N:5.1f})  "
         f"cam {r.cam_load_peak_N:6.1f}  pin {r.axle_peak_N:6.1f} (launch {r.axle_peak_on_N:6.1f}, release {r.axle_release_N:5.1f})  "
         f"clamp {r.clamp_peak_N:6.1f} ({r.clamp_peak_t_ms:6.3f} ms)  limb end {r.limb_end_peak_N:6.1f}  "
         f"left at exit {left_in_bow(r.exit_partition_J):5.3f} J  res {r.energy_residual_max_J * 1e3:6.2f} mJ")
    sp = r.stop_peaks
    if sp:
        s += ("  | stop (bow past brace): " + " ".join(f"{k} {sp[k]:6.1f}" for k in ("Tp", "Ts", "cam", "pin", "clamp", "limb_end"))
              + f" (pin at {r.stop_peaks_t_ms['pin']:6.3f} ms)")
    kp = r.stroke_peaks
    if kp:  # audit BAL-03.2 F1: the bow before brace (release snap included), value @ t ms / nock draw mm
        s += ("  | stroke (bow before brace): " + " ".join(
            f"{k} {kp[k]:6.1f}@{r.stroke_peaks_t_ms[k]:5.2f}/{r.stroke_peaks_s_mm[k]:6.1f}" for k in ("Tp", "Ts", "pin", "clamp")))
    if r.bolt_g == 0 and r.at_brace:
        s += "  | at brace: " + " ".join(f"{k} {r.at_brace[k]:6.1f}" for k in DRY_BRACE_KEYS)
    return s


def mu_compare(setup, f) -> str:
    """Audit BAL-03.2 F2: the bow mass referred to beta from the kinematics (the model's) against BAL-01's quotient
    m_bow / (dbeta/ds)^2 on the same family points."""
    import numpy as np

    fam = setup.family
    kin = np.asarray(sum(np.asarray(v, float) for v in fam.mu_beta_terms.values()), float)
    with np.errstate(divide="ignore", invalid="ignore"):
        q = fam.m_bow / f.dbeta_ds**2
    ok = fam.s >= 5.0
    rel = np.abs(kin[ok] / q[ok] - 1.0)
    j = [int(np.argmin(np.abs(fam.s - v))) for v in (3.5, 4.5, 5.0)]
    return (f"bow mass referred to beta: kinematic {kin[0]:.3f} g at brace; against BAL-01's m_bow/(dbeta/ds)^2 from 5 mm of "
            f"draw on: max {100 * rel.max():.2f} %, median {100 * float(np.median(rel)):.3f} %; quotient at draw "
            + ", ".join(f"{fam.s[i]:.2f}: {q[i]:.2f} g (kinematic {kin[i]:.2f})" for i in j))


def run_main(out_txt: str, out_csv: str | None) -> None:
    t0 = time.time()
    cad = load_snapshot()
    d = load_preset(PRESET)
    out: list[str] = []
    _p(out, f"# BAL-03 study, preset {PRESET}, latched x {X_LATCHED}, crossbow {CROSSBOW_MASS_G} g (assumed)")
    _p(out, "# simulated on assumed masses (BAL-01), EA, zeta 0.05, rail mu 0.2, limb E; dt 0.5 us unless said")
    _p(out, "# loads per side: Ts = cable (cam moment balance), cam = string + cable on the cam, pin = cam on its axle pin,"
            " clamp = tip assembly on the limb, limb end = at draw_force's free-limb end")

    # 0. The engine case (audit BAL-03.1 F1): the preset's own (handoff) string, nut-held start
    _p(out, "\n## 0. Engine case: the preset's own string (handoff, length kink 5.352), nut-held start, nock kink 3.0")
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM

    ky_pre, src_pre = nut_kink_y(d)
    _p(out, f"nut kink of the preset: {ky_pre:.4f} ({src_pre})")
    e_nut = {}
    for lab, ky in (("frozen-design nut", NUT_FROZEN), ("today's nut", NUT_TODAY), ("5.352 kink (BAL-02)", 5.352)):
        dfn, pr = DRAW_SIM.solve_at_string_x(d, cad, [X_LATCHED], kink_y=ky)
        e_nut[ky] = float(pr[0].U_J) - float(dfn.brace.U_J)
        _p(out, f"   {lab:22s} kink {ky:.4f}: E {e_nut[ky]:.4f} J, nut force {pr[0].hook_N:.1f} N, Lp {dfn.Lp_mm:.3f}")
    eng = solve_family(d, cad, 3.0, None)
    fe = eng.fields(300e3)
    for ky in (NUT_FROZEN, NUT_TODAY, 5.352):
        for gr in BOLTS + (0.0,):
            r = simulate(fe, gr * GRAIN_G, e_nut[ky], X_LATCHED)
            _p(out, f"   E {e_nut[ky]:.3f} (nut {ky}) {gr:5.0f} gr  {shot_line(r)}")

    # 1. BAL-02's path (handoff string, kink 5.352): term by term
    _p(out, "\n## 1. Against BAL-02 on its own path (handoff string, string bent at 5.352), E = draw_force at x")
    h = solve_family(d, cad, None)
    f = h.fields(300e3)
    e_h = f.energy_above_brace_at_x(X_LATCHED)
    _p(out, f"E_shot {e_h:.4f} J; Uc residual {f.Uc_residual_J * 1e3:.3f} mJ; delta on family max {f.delta_on_family_max_mm:.2e} mm")
    w2 = bal02_wrap_table(h.family, f.beta, h.wrap)
    cfgs = [
        ("a BAL-02 system in this code (G(s)-beta, k at brace, no rail friction)", Fields(h.family, 300e3, None, wrap_table=w2, k_at_brace=True), 0.0),
        ("b + k(beta) (cam ratio of the state)", Fields(h.family, 300e3, None, wrap_table=w2), 0.0),
        ("c + exact wrap (string length from draw_force's wrap routine)", f, 0.0),
        ("d + rail friction mu 0.2 = this model on BAL-02's path", f, 0.2),
    ]
    for gr in BOLTS + (0.0,):
        _p(out, f"-- {gr:.0f} gr" + ("" if gr else " (dry fire, nock at brace)")
           + (f": BAL-02 reference_2dof {BAL02_REF[gr]}, BAL-02 result (closure) {BAL02_RESULT[gr]}" if gr else ": BAL-02 147.36"))
        for lab, ff, mu in cfgs:
            r = simulate(ff, gr * GRAIN_G, e_h, X_LATCHED, rail_mu=mu)
            _p(out, f"   {lab:72s} {shot_line(r)}")

    # 2. Build cases: build string, nut-held energy, force path at three kinks
    _p(out, "\n## 2. Build string (STR-11, Lp on the nut path), nut-held start, string bent at the nock kink")
    setups = {}
    for ky in KINKS:
        s = solve_family(d, cad, ky, BUILD_LKY)
        setups[ky] = s
        fk = s.fields(300e3)
        _p(out, f"-- nock kink {ky}: Lp {s.family.Lp:.3f}, family at x {X_LATCHED}: {fk.energy_above_brace_at_x(X_LATCHED):.4f} J "
                f"(nut-held {E_RIGID}); Uc residual {fk.Uc_residual_J * 1e3:.3f} mJ")
        _p(out, "   " + mu_compare(s, fk))
        for conv, e in (("rigid / loaded lengths", E_RIGID), ("unstretched lengths at EA 300 kN", E_UNSTRETCHED[300e3])):
            for gr in BOLTS + (0.0,):
                r = simulate(fk, gr * GRAIN_G, e, X_LATCHED)
                _p(out, f"   E {e:.3f} ({conv:32s}) {gr:5.0f} gr  {shot_line(r)}")

    # 3. Sweep bolt x EA at the nock kink, build string
    _p(out, f"\n## 3. Bolt x EA, nock kink {NOCK_KY}, build string; E rigid {E_RIGID} and unstretched (where STR-11 gives it)")
    s = setups[NOCK_KY]
    rows = []
    for ea in SWEEP_EA:
        fk = s.fields(ea)
        for conv, e in (("rigid", E_RIGID), ("unstretched", E_UNSTRETCHED.get(ea))):
            if e is None:
                continue
            for gr in SWEEP_BOLTS + (0.0,):
                if conv == "unstretched" and gr not in BOLTS + (0.0,):
                    continue
                r = simulate(fk, gr * GRAIN_G, e, X_LATCHED)
                p = r.exit_partition_J
                v = r.v_bolt_mps if gr else (r.nock_speed_brace_mps or 0.0)
                rows.append(dict(ea_kN=ea / 1e3, E_conv=conv, E_J=e, bolt_gr=gr, v_mps=round(v, 3),
                                 KE_J=round(r.KE_bolt_J, 4), eff=round(r.efficiency, 4), t_exit_ms=round(r.t_exit_ms, 3),
                                 Tp_launch_N=round(r.Tp_peak_on_N, 1), Tp_launch_draw_mm=round(r.Tp_peak_on_s_mm, 2),
                                 Tp_run_N=round(r.Tp_peak_N, 1), Tp_run_draw_mm=round(r.Tp_peak_s_mm, 2),
                                 Tp_run_t_ms=round(r.Tp_peak_t_ms, 3), Ts_run_N=round(r.Ts_peak_N, 1),
                                 Ts_min_N=round(r.Ts_min_N, 1), pin_run_N=round(r.axle_peak_N, 1),
                                 pin_launch_N=round(r.axle_peak_on_N, 1), cam_load_run_N=round(r.cam_load_peak_N, 1),
                                 clamp_run_N=round(r.clamp_peak_N, 1), limb_end_run_N=round(r.limb_end_peak_N, 1),
                                 Tp_stop_N=round(r.stop_peaks["Tp"], 1), Ts_stop_N=round(r.stop_peaks["Ts"], 1),
                                 pin_stop_N=round(r.stop_peaks["pin"], 1), clamp_stop_N=round(r.stop_peaks["clamp"], 1),
                                 limb_end_stop_N=round(r.stop_peaks["limb_end"], 1),
                                 **{f"{k}_stroke{suf}": round(src[k], 3 if suf == "_t_ms" else 1)
                                    for k in ("Tp", "Ts", "pin", "clamp", "limb_end")
                                    for suf, src in (("_N", r.stroke_peaks), ("_t_ms", r.stroke_peaks_t_ms),
                                                     ("_draw_mm", r.stroke_peaks_s_mm))},
                                 pin_release_N=round(r.axle_release_N, 1), T_release_N=round(r.T_release_N, 1),
                                 taut_ms=round(r.t_first_taut_ms, 3),
                                 left_at_exit_J=round(left_in_bow(p), 4), bow_KE_J=round(p["bow_KE_J"], 4),
                                 bow_PE_J=round(p["bow_PE_above_brace_J"], 4), stretch_J=round(p["string_stretch_J"], 4),
                                 nock_KE_J=round(p["nock_string_KE_J"], 4), damping_J=round(p["damping_and_limb_loss_J"], 4),
                                 recoil_mps=round(r.recoil["free_recoil_mps"], 4), residual_mJ=round(r.energy_residual_max_J * 1e3, 3)))
                _p(out, f"   EA {ea / 1e3:5.0f} kN  {conv:11s} E {e:.3f}  {gr:5.0f} gr  {shot_line(r)}")
    if out_csv:
        with open(out_csv, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)

    # 4. Time step at the nominal build case
    _p(out, f"\n## 4. Time step, nock kink {NOCK_KY}, build string, E {E_RIGID}, EA 300 kN")
    fk = s.fields(300e3)
    for gr in BOLTS + (0.0,):
        for dt in (1.0, 0.5, 0.25):
            r = simulate(fk, gr * GRAIN_G, E_RIGID, X_LATCHED, dt_us=dt)
            _p(out, f"   {gr:5.0f} gr dt {dt:4.2f} us  {shot_line(r)}")

    # 5. Sensitivities at the nominal build case
    _p(out, f"\n## 5. Sensitivities, nock kink {NOCK_KY}, build string, E {E_RIGID}, EA 300 kN")
    for lab, kw in (("rail mu 0", dict(rail_mu=0.0)), ("rail mu 0.4", dict(rail_mu=0.4)), ("zeta 0.02", dict(zeta=0.02)),
                    ("zeta 0.2", dict(zeta=0.2)), ("limb loss 0.02", dict(limb_loss=0.02)), ("limb loss 0.05", dict(limb_loss=0.05))):
        for gr in BOLTS:
            r = simulate(fk, gr * GRAIN_G, E_RIGID, X_LATCHED, **kw)
            _p(out, f"   {lab:15s} {gr:5.0f} gr  {shot_line(r)}")
    # audit BAL-03.2 F2: the bow mass of the first two builds (BAL-01's m_bow / (dbeta/ds)^2 held below 3.5 or 5 mm)
    # against the nominal, referred to beta from the kinematics
    for hold in (3.5, 5.0):
        fm = s.fields(300e3, mu_source="held", mu_hold_mm=hold)
        _p(out, f"   bow mass held below {hold} mm (first two builds): mu at brace {fm.bow(0.0)[fm.ix['mu']]:.3f} g "
                f"(nominal, kinematic: {fk.bow(0.0)[fk.ix['mu']]:.3f} g)")
        for gr in BOLTS + (0.0,):
            r = simulate(fm, gr * GRAIN_G, E_RIGID, X_LATCHED)
            _p(out, f"   mu held {hold} mm  {gr:5.0f} gr  {shot_line(r)}")
    # tip mass: +5 g per side on the tip assembly (a 20 mm limb build needs a deeper spacer, SUP 06:55)
    tip0 = s.mass_model.items["tip_assembly_total"].value
    ov = {"tip_assembly_total": {"value": tip0 + 5.0, "provenance": "assumed",
                                 "source": "BAL-03 study: +5 g per side, sensitivity only"}}
    st = solve_family(d, cad, NOCK_KY, BUILD_LKY, mass_overrides=ov, df_out=s.df_out)
    st.wrap = s.wrap
    ft = st.fields(300e3)
    for gr in BOLTS:
        r = simulate(ft, gr * GRAIN_G, E_RIGID, X_LATCHED)
        _p(out, f"   tip +5 g/side ({tip0:.2f} -> {tip0 + 5:.2f} g) {gr:5.0f} gr  {shot_line(r)}")
    # limb E
    for em, e in E_BY_MODULUS.items():
        dE = apply_overrides(d, {"limbs_strings.E_GPa": em})
        se = solve_family(dE, cad, NOCK_KY, BUILD_LKY)
        fe2 = se.fields(300e3)
        for gr in BOLTS + (0.0,):
            r = simulate(fe2, gr * GRAIN_G, e, X_LATCHED)
            _p(out, f"   limb E {em:.0f} GPa, E_shot {e:.3f} {gr:5.0f} gr  {shot_line(r)}")

    # 6. Dry fire run on past brace: an indication for BAL-04, outside the checked extrapolation range
    _p(out, "\n## 6. Dry fire run on past brace to the bow's first stop (indication for BAL-04, NOT a result: the pose "
            "past brace is extrapolated, checked to beta -1.6 mm)")
    r = simulate(fk, 0.0, E_RIGID, X_LATCHED, dry_fire_past_brace=True)
    i = max(range(len(r.history["Tp_N"])), key=lambda j: r.history["Tp_N"][j])
    _p(out, f"   dry fire past brace: {shot_line(r)}; at the Tp peak beta {r.history['beta_mm'][i]:.3f} mm, nock s "
            f"{r.history['s_mm'][i]:.2f} mm; end of run {r.t_end_ms:.3f} ms; end partition "
            + " ".join(f"{k} {v:.3f}" for k, v in r.end_partition_J.items()))
    _p(out, f"\n# {time.time() - t0:.0f} s")
    with open(out_txt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


def run_convergence(out_txt: str) -> None:
    """Audit BAL-03.1 F4: every solver step halved twice, not only dt: draw_force's draw step (with the elastica
    steps doubled) and the stretch table's s grid, separately and together. Nominal build case."""
    t0 = time.time()
    cad = load_snapshot()
    d = load_preset(PRESET)
    out: list[str] = []
    _p(out, f"# BAL-03 convergence (audit BAL-03.1 F4), preset {PRESET}, nock {NOCK_KY}, build string, E {E_RIGID}, EA 300 kN, dt 0.5 us")
    grids = ((1.0, 2.0), (0.5, 1.0), (0.25, 0.5))
    for step, rk in ((0.5, 60), (0.25, 120), (0.125, 240)):
        dd = apply_overrides(d, {"solver.draw_step_mm": step, "solver.elastica_rk4_steps": rk})
        s = solve_family(dd, cad, NOCK_KY, BUILD_LKY)
        f0 = s.fields(300e3)  # default wrap grid (1/2)
        for near, far in (grids if step == 0.5 else ((1.0, 2.0), grids[{0.25: 1, 0.125: 2}[step]])):
            if (near, far) == (1.0, 2.0):
                f = f0
            else:
                w = build_wrap_table(s.family, f0.beta, s.cam_polyline, s_step_near=near, s_step_far=far)
                f = Fields(s.family, 300e3, None, wrap_table=w)
            _p(out, f"-- draw step {step} mm, elastica {rk}, wrap s {near}/{far}: {len(s.family.s)} family points, "
                    f"mu at brace {f.bow(0.0)[f.ix['mu']]:.3f} g, Uc residual {f.Uc_residual_J * 1e3:.3f} mJ, "
                    f"delta on family {f.delta_on_family_max_mm:.1e} mm  [{time.time() - t0:.0f} s]")
            for gr in BOLTS + (0.0,):
                r = simulate(f, gr * GRAIN_G, E_RIGID, X_LATCHED)
                _p(out, f"   {gr:5.0f} gr  {shot_line(r)}")
    _p(out, f"\n# {time.time() - t0:.0f} s")
    with open(out_txt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


PIN_R_MM = 3.0  # cam bore on the 6X25 axle pin (BAL-01 section 1: no bearing or bushing in the CAD), assumed
PIN_MU = (0.05, 0.15, 0.30)  # assumed: lubricated / dry steel on 6061 band, no source


def axle_friction(f, r, mu: float, pin_r_mm: float = PIN_R_MM) -> float:
    """First-order friction loss in the two cam bores over a shot (J): integral of mu |P| r |omega_rel| dt on the
    model's pin-load history, omega_rel = cam angle rate less tip angle rate. Not fed back into the dynamics."""
    import numpy as np

    h = r.history
    t = np.asarray(h["t_s"])
    b = np.asarray(h["beta_mm"])
    bd = np.gradient(b, t)  # mm/s
    ix = f.ix
    rel = np.array([f.bow(float(x))[ix["vphi"]] - f.bow(float(x))[ix["vtip"]] for x in b])  # deg per mm of beta
    w = np.abs(np.radians(rel) * bd)  # rad/s
    p = mu * np.asarray(h["pin_N"]) * pin_r_mm * 1e-3 * w  # W per side
    return float(2.0 * np.trapezoid(p, t))


def run_axle_friction(out_txt: str) -> None:
    """BAL-06 section 4 lists axle friction as computed by BAL-03: a first-order estimate on the pin-load history."""
    t0 = time.time()
    cad = load_snapshot()
    d = load_preset(PRESET)
    out: list[str] = []
    s = solve_family(d, cad, NOCK_KY, BUILD_LKY)
    f = s.fields(300e3)
    _p(out, f"# BAL-03 axle friction, first order (not fed back), build case nock {NOCK_KY}, E {E_RIGID}, EA 300 kN; "
            f"pin radius {PIN_R_MM} mm assumed, mu assumed {PIN_MU}")
    for gr in BOLTS + (0.0,):
        r = simulate(f, gr * GRAIN_G, E_RIGID, X_LATCHED, record_every_us=2.0)
        losses = {mu: axle_friction(f, r, mu) for mu in PIN_MU}
        ke = r.KE_bolt_J
        _p(out, f"   {gr:5.0f} gr  bolt KE {ke:6.3f} J (eff {r.efficiency:.4f}); bore friction both cams "
           + "  ".join(f"mu {mu}: {v:.3f} J ({100 * v / E_RIGID:.2f} % of E)" for mu, v in losses.items())
           + f"  over {r.t_end_ms:.2f} ms (to the end of the run{'; dry fire to brace' if gr == 0 else ''})")
    _p(out, f"\n# {time.time() - t0:.0f} s")
    with open(out_txt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


def main(argv: list[str]) -> None:
    if argv and argv[0] == "--convergence":
        run_convergence(argv[1])
    elif argv and argv[0] == "--axle-friction":
        run_axle_friction(argv[1])
    else:
        run_main(argv[0], argv[1] if len(argv) > 1 else None)


if __name__ == "__main__":
    main(sys.argv[1:])
