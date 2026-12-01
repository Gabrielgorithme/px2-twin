"""BAL-03 study: every table of docs/ballistics/shot_dynamics.md.

    python -m px2_twin.sims.shot_dynamics.study <out.txt> [<sweep.csv>]

Single process (about 8 min on Winder). Frozen preset (E 35 GPa assumed); the build string is STR-11's
(length kink 3.5236, Lp 184.810; docs/strings/cad_string_path.md, merged); the handoff string is draw_force's
default (length kink 5.352). Every number printed is simulated on assumed masses, EA, damping, friction and E.
"""

from __future__ import annotations

import csv
import sys
import time

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import bal02_wrap_table, simulate
from px2_twin.sims.shot_dynamics.sim import CROSSBOW_MASS_G, GRAIN_G

PRESET = "frozen_2026_11_29"
X_LATCHED = -183.135  # latch_contact on Winder, frozen preset (STR-11 uses the same x)
BUILD_LKY = 3.5236  # STR-11 build string: length defined on the nut path (Lp 184.810)
NOCK_KY = 1.25  # half the 2.5 mm flat tang (CAD_CHANGES section 10; asbuilt presets), assumed
KINKS = (NOCK_KY, 3.5236, 5.352)
# STR-11 (merged), docs/strings/cad_string_path.md section 9 / cad_string_path_metrics.json; E 35
E_RIGID = 19.567  # build string on the nut, rigid string = lengths are loaded lengths
E_UNSTRETCHED = {600e3: 19.512, 300e3: 19.458, 150e3: 19.351, 75e3: 19.140}  # lengths are unstretched lengths
E_BY_MODULUS = {30.0: 16.771, 40.0: 22.362}  # rigid, build string (SUP 11:10)
BOLTS = (154.0, 250.0, 400.0)
SWEEP_BOLTS = (154.0, 200.0, 250.0, 300.0, 350.0, 400.0)
SWEEP_EA = (75e3, 150e3, 300e3, 600e3, 1200e3)
BAL02_REF = {154.0: 58.32, 250.0: 47.44, 400.0: 38.13}  # reference_2dof, docs/ballistics/shot_energy.md section 3
BAL02_RESULT = {154.0: 57.48, 250.0: 47.27, 400.0: 38.10}  # BAL-02 as merged (closure), same section


def _p(out, *a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.append(s)


def shot_line(r) -> str:
    p = r.exit_partition_J
    left = p["nock_string_KE_J"] + p["bow_KE_J"] + p["bow_PE_above_brace_J"] + p["string_stretch_J"]
    v = r.v_bolt_mps if r.bolt_g > 0 else (r.nock_speed_brace_mps or 0.0)
    return (f"v {v:8.3f} m/s  KE {r.KE_bolt_J:6.3f} J  eff {r.efficiency:.4f}  t_exit {r.t_exit_ms:6.3f} ms  "
            f"taut {r.t_first_taut_ms:5.3f} ms  Tp launch {r.Tp_peak_on_N:6.0f} N @ {r.Tp_peak_on_s_mm:6.2f}  "
            f"Tp run {r.Tp_peak_N:6.0f} N @ {r.Tp_peak_s_mm:6.2f} ({r.Tp_peak_t_ms:6.3f} ms)  Ts {r.Ts_peak_N:6.0f}  "
            f"axle {r.axle_peak_N:6.0f} (launch {r.axle_peak_on_N:6.0f}, release {r.axle_release_N:5.0f})  "
            f"left {left:5.3f} J  res {r.energy_residual_max_J * 1e3:6.2f} mJ")


def main(argv: list[str]) -> None:
    out_txt = argv[0]
    out_csv = argv[1] if len(argv) > 1 else None
    t0 = time.time()
    cad = load_snapshot()
    d = load_preset(PRESET)
    out: list[str] = []
    _p(out, f"# BAL-03 study, preset {PRESET}, latched x {X_LATCHED}, crossbow {CROSSBOW_MASS_G} g (assumed)")
    _p(out, "# simulated on assumed masses (BAL-01), EA, zeta 0.05, rail mu 0.2, limb E; dt 0.5 us unless said")

    # 1. BAL-02's path (handoff string, kink 5.352): term by term
    _p(out, "\n## 1. Against BAL-02 on its own path (handoff string, string bent at 5.352), E = draw_force at x")
    h = solve_family(d, cad, None)
    f = h.fields(300e3)
    e_h = f.energy_above_brace_at_x(X_LATCHED)
    _p(out, f"E_shot {e_h:.4f} J; Uc residual {f.Uc_residual_J * 1e3:.3f} mJ; delta on family max {f.delta_on_family_max_mm:.2e} mm")
    w2 = bal02_wrap_table(h.family, f.beta, h.wrap)
    from px2_twin.sims.shot_dynamics.model import Fields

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
                left = p["nock_string_KE_J"] + p["bow_KE_J"] + p["bow_PE_above_brace_J"] + p["string_stretch_J"]
                v = r.v_bolt_mps if gr else (r.nock_speed_brace_mps or 0.0)
                rows.append(dict(ea_kN=ea / 1e3, E_conv=conv, E_J=e, bolt_gr=gr, v_mps=round(v, 3),
                                 KE_J=round(r.KE_bolt_J, 4), eff=round(r.efficiency, 4), t_exit_ms=round(r.t_exit_ms, 3),
                                 Tp_launch_N=round(r.Tp_peak_on_N, 1), Tp_launch_draw_mm=round(r.Tp_peak_on_s_mm, 2),
                                 Tp_run_N=round(r.Tp_peak_N, 1), Tp_run_draw_mm=round(r.Tp_peak_s_mm, 2),
                                 Tp_run_t_ms=round(r.Tp_peak_t_ms, 3), Ts_run_N=round(r.Ts_peak_N, 1),
                                 axle_run_N=round(r.axle_peak_N, 1), axle_launch_N=round(r.axle_peak_on_N, 1),
                                 axle_release_N=round(r.axle_release_N, 1), T_release_N=round(r.T_release_N, 1),
                                 taut_ms=round(r.t_first_taut_ms, 3),
                                 left_J=round(left, 4), bow_KE_J=round(p["bow_KE_J"], 4),
                                 bow_PE_J=round(p["bow_PE_above_brace_J"], 4), stretch_J=round(p["string_stretch_J"], 4),
                                 nock_KE_J=round(p["nock_string_KE_J"], 4), damping_J=round(p["damping_and_limb_loss_J"], 4),
                                 recoil_mps=round(r.recoil["free_recoil_mps"], 4), residual_mJ=round(r.energy_residual_max_J * 1e3, 3)))
                _p(out, f"   EA {ea / 1e3:5.0f} kN  {conv:11s} E {e:.3f}  {gr:5.0f} gr  {shot_line(r)}")
    if out_csv:
        with open(out_csv, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)

    # 4. Convergence at the nominal build case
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
        fe = se.fields(300e3)
        for gr in BOLTS + (0.0,):
            r = simulate(fe, gr * GRAIN_G, e, X_LATCHED)
            _p(out, f"   limb E {em:.0f} GPa, E_shot {e:.3f} {gr:5.0f} gr  {shot_line(r)}")
    _p(out, f"\n# {time.time() - t0:.0f} s")
    with open(out_txt, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
