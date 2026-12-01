"""shot_dynamics plugin: BAL-03 time-domain shot model (see model.py for the model, build.py for its inputs).

From sear release to bolt departure in physical time: nock (+ bolt) and bow (limbs, cams on their static
family, strings elastic), string bent at the nock. Outputs bolt speed, timing, string and cable tension, axle
load, where the energy is at departure, the peaks over the run, and a timeline for the cycle contract.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import (
    DT_US_NOMINAL,
    EA_NOMINAL_N,
    LIMB_LOSS_NOMINAL,
    RAIL_MU_NOMINAL,
    ZETA_NOMINAL,
    ShotResult,
    simulate,
)
from px2_twin.sims.shot_dynamics.schema import ShotDynamicsOutput, ShotRow, TimelineSample

GRAIN_G = 0.06479891
BOLTS_GR = (154.0, 250.0, 400.0)  # Gabriel 2026-12-01: 154, 250 and ~400 gr side by side
TIMELINE_BOLT_GR = 250.0  # the heavier bolt Gabriel decided on is not designed yet (BAL-08); 250 gr is the middle case
TIMELINE_STEP_US = 50.0
# SUP 2026-12-01 05:00 (audit CAD-09.1): whole crossbow 1880.79 g, assumed (CAD volume x database density);
# export 2026-11-30_v1 gives 1889.32 g, which counts the stray A. Riser-1/TopCylLimbRetainer-2 (8.535 g).
CROSSBOW_MASS_G = 1880.79
CROSSBOW_MASS_SOURCE = ("assumed: CAD volume x database density, export 2026-11-30_v1 total 1889.32 g less the stray "
                        "A. Riser-1/TopCylLimbRetainer-2 (8.535 g, duplicate confirmed by audit CAD-09.1); SUP 2026-12-01 05:00")
AGREE_PCT = 5.0  # lane brief: a disagreement over 5 % on bolt speed is a finding to explain term by term
CONSERVATION_TOL = 1e-3  # stated tolerance: |energy residual| <= 0.1 % of the shot energy at every instant
PROVENANCE = (
    "simulated: two degrees of freedom (nock with the bolt, bow on draw_force's static family solved with the "
    "string bent at the nock), exact plan-view string length from draw_force's wrap routine, elastic string and "
    "cable in series through the cam ratio, RK4 in physical time; masses BAL-01 (assumed, CAD volume x density), "
    "string EA, damping and rail friction assumed, limb E assumed (preset). No limb modes, no hysteresis "
    "(limb_loss 0), no cam-relative DOF, instant release. Nothing here is measured or validated"
)
NOT_MODELLED = [
    "limb vibration modes: the limbs keep the static family's shapes",
    "hysteresis in the glass limbs (limb_loss 0 in the nominal; an upper estimate of efficiency)",
    "the cam turning relative to the limb tip (cam inertia is lumped into the bow mass)",
    "nut and sear dynamics: release is instantaneous",
    "string transverse waves, air, friction of the string on the nock and the cam axle",
    "out-of-plane (y-z) motion of the bolt and the string; the third direction",
]


def _latched(fam_x_lo: float, fam_x_hi: float, upstream: dict[str, Any]) -> tuple[float, float | None, str]:
    """Latched string x (and z) of this preset from latch_contact's first trigger_pull frame."""
    lc = upstream.get("latch_contact")
    if lc is not None:
        lc = lc.model_dump() if hasattr(lc, "model_dump") else lc
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr:
            x, z = float(fr[0]["string_B"][0]), float(fr[0]["string_B"][1])
            if fam_x_lo <= x <= fam_x_hi:
                return x, z, "latch_contact of this preset, first trigger_pull frame (simulated)"
            return fam_x_lo, z, f"full draw: latch_contact's latched x {x:.3f} is outside the nock-path family"
    return fam_x_lo, None, "full draw: latch_contact gave no trigger_pull frame"


def _row(r: ShotResult, bal02: dict[float, float]) -> ShotRow:
    p = r.exit_partition_J
    left = p["nock_string_KE_J"] + p["bow_KE_J"] + p["bow_PE_above_brace_J"] + p["string_stretch_J"]
    gr = round(r.bolt_g / GRAIN_G, 1) if r.bolt_g > 0 else 0.0
    v2 = bal02.get(round(gr))
    return ShotRow(
        bolt_gr=gr, bolt_g=r.bolt_g, v_bolt_mps=r.v_bolt_mps, v_bolt_fps=r.v_bolt_mps / 0.3048, KE_bolt_J=r.KE_bolt_J,
        efficiency=r.efficiency, t_exit_ms=r.t_exit_ms, exit_draw_mm=r.s_exit_mm, separations=r.separations,
        Tp_peak_launch_N=r.Tp_peak_on_N, Tp_peak_launch_draw_mm=r.Tp_peak_on_s_mm, Ts_peak_launch_N=r.Ts_peak_on_N,
        axle_peak_launch_N=r.axle_peak_on_N, Tp_peak_N=r.Tp_peak_N, Tp_peak_t_ms=r.Tp_peak_t_ms,
        Tp_peak_draw_mm=r.Tp_peak_s_mm, Ts_peak_N=r.Ts_peak_N, Ts_peak_t_ms=r.Ts_peak_t_ms, axle_peak_N=r.axle_peak_N,
        axle_peak_t_ms=r.axle_peak_t_ms, axle_peak_draw_mm=r.axle_peak_s_mm, t_end_ms=r.t_end_ms,
        T_release_N=r.T_release_N, axle_release_N=r.axle_release_N, slack_ms=r.slack_ms, t_first_taut_ms=r.t_first_taut_ms, exit_partition_J=p,
        left_in_bow_J=left, energy_residual_max_J=r.energy_residual_max_J,
        free_recoil_mps=r.recoil["free_recoil_mps"], free_recoil_J=r.recoil["free_recoil_energy_J"],
        bal02_v_mps=v2, bal02_diff_pct=(100.0 * (r.v_bolt_mps / v2 - 1.0) if v2 else None),
    )


def timeline(f: Any, r: ShotResult, z_string: float | None, step_us: float = TIMELINE_STEP_US) -> list[TimelineSample]:
    """Decimated samples of a shot's history (recorded every 10 us) for the cycle contract."""
    fam = f.fam
    h = r.history
    n = len(h["t_s"])
    every = max(1, int(round(step_us / 10.0)))
    beta_f = f.beta
    limbs = [np.asarray(p["limb_xy"], float) for p in fam.pts]
    ix = f.ix
    z = float(z_string) if z_string is not None else float("nan")
    out = []
    for i in list(range(0, n, every)) + ([n - 1] if (n - 1) % every else []):
        b = h["beta_mm"][i]
        row = f.bow(b)
        j = int(np.clip(np.searchsorted(beta_f, max(b, 0.0)) - 1, 0, len(beta_f) - 2))
        w = float(np.clip((max(b, 0.0) - beta_f[j]) / (beta_f[j + 1] - beta_f[j]), 0.0, 1.0))
        limb = ((1.0 - w) * limbs[j] + w * limbs[j + 1]).round(3).tolist()  # past brace: the brace shape (held)
        out.append(TimelineSample(
            time_s=h["t_s"][i], nock_B=(fam.x_brace - h["s_mm"][i], fam.kink_y, z), bolt_x_B=fam.x_brace - h["bolt_s_mm"][i],
            v_bolt_mps=h["v_bolt_mps"][i], contact=bool(h["contact"][i]), Tp_N=h["Tp_N"][i], Ts_N=h["Ts_N"][i],
            axle_force_xy_N=(h["axle_x_N"][i], h["axle_y_N"][i]), axle_xy_B=(row[ix["axx"]], row[ix["axy"]]),
            cam_phi_deg=row[ix["phi"]], tip_deg=row[ix["tip"]], beta_mm=b, limb_xy_B=limb,
        ))
    return out


class ShotDynamicsSim(SimModule):
    name = "shot_dynamics"
    label = "Shot dynamics, time domain (0D + timeline)"
    plane = "XY"
    version = "1.0.0"
    requires = ["draw_force", "latch_contact", "shot_energy"]
    design_sections = ("limbs_strings", "solver", "latch")
    # CORE-03: the engine passes this package's calibration items (BAL-01 mass items, the shape
    # load_mass_model(overrides=...) takes) as run(..., calibration=items)
    calibration_namespace = "shot_energy"
    OutputModel = ShotDynamicsOutput

    def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict, calibration: dict | None = None,
            nock_kink_y: float | None = None, length_kink_y: float | None = None, bolts_gr: tuple = BOLTS_GR,
            ea_n: float = EA_NOMINAL_N, dt_us: float = DT_US_NOMINAL) -> tuple[ShotDynamicsOutput, list[CheckResult]]:
        if nock_kink_y is None:
            nock_kink_y = 0.5 * float(design.latch.bolt_nock_tang_width_mm)
            k_src = (f"assumed: half the preset's bolt_nock_tang_width_mm ({design.latch.bolt_nock_tang_width_mm} mm); "
                     "there is no bolt or nock part in the CAD (CAD-09 'nock_tang': not readable). The frozen preset "
                     "carries the schema default 6.0; the as-built presets 2.5 (CAD_CHANGES section 10)")
        else:
            k_src = "given by the caller"
        cal = dict(calibration or {})
        setup = solve_family(design, cad, nock_kink_y, length_kink_y, mass_overrides=cal or None,
                             source=f"draw_force.solve_at_string_x kink_y={nock_kink_y}")
        fam = setup.family
        f = setup.fields(ea_n)
        x_lo, x_hi = fam.x_brace - float(fam.s[-1]), fam.x_brace
        x_l, z_l, src = _latched(x_lo, x_hi, upstream)
        se = upstream.get("shot_energy")
        se = se.model_dump() if hasattr(se, "model_dump") else (se or {})
        # energy for the shot: draw_force's nut-held latched state on the preset's own string path, as BAL-02
        if se.get("E_shot_J") is not None:
            e_shot = float(se["E_shot_J"])
            basis = "shot_energy E_shot_J: " + str(se.get("E_shot_basis", ""))
        else:
            e_shot = f.energy_above_brace_at_x(x_l)
            basis = "the nock-path family's own energy at the latched x (shot_energy not given)"
        bal02 = {round(float(r["bolt_gr"])): float(r["v_mps"]) for r in se.get("rows", [])}
        kw = dict(zeta=ZETA_NOMINAL, rail_mu=RAIL_MU_NOMINAL, limb_loss=LIMB_LOSS_NOMINAL, dt_us=dt_us,
                  crossbow_mass_g=CROSSBOW_MASS_G)
        results = {gr: simulate(f, gr * GRAIN_G, e_shot, x_l, **kw) for gr in bolts_gr}
        dry = simulate(f, 0.0, e_shot, x_l, **kw)
        rows = [_row(results[gr], bal02) for gr in bolts_gr]
        tl_gr = TIMELINE_BOLT_GR if TIMELINE_BOLT_GR in results else bolts_gr[0]
        out = ShotDynamicsOutput(
            provenance=PROVENANCE,
            model="px2_twin/sims/shot_dynamics/model.py (docs/ballistics/shot_dynamics.md)",
            nock_kink_y_B=fam.kink_y, nock_kink_source=k_src, string_length_kink_y_B=length_kink_y,
            Lp_mm=fam.Lp, Ls_mm=fam.Ls, latched_string_x_B=x_l, latched_source=src, E_shot_J=e_shot, E_shot_basis=basis,
            E_nock_path_at_latch_J=f.energy_above_brace_at_x(x_l), ea_N=ea_n, zeta=ZETA_NOMINAL, rail_mu=RAIL_MU_NOMINAL,
            limb_loss=LIMB_LOSS_NOMINAL, dt_us=dt_us, crossbow_mass_g=CROSSBOW_MASS_G,
            crossbow_mass_source=CROSSBOW_MASS_SOURCE,
            wrap_table={k: (v if isinstance(v, (int, float, str)) or v is None else str(v))
                        for k, v in f.wrap.items() if k not in ("beta", "s", "delta")},
            Uc_residual_J=f.Uc_residual_J, rows=rows, dry_fire=_row(dry, {}), timeline_bolt_gr=tl_gr,
            timeline=timeline(f, results[tl_gr], z_l), calibration_applied=sorted(cal), not_modelled=NOT_MODELLED,
        )
        worst = max([r.energy_residual_max_J for r in results.values()] + [dry.energy_residual_max_J])
        checks = [
            CheckResult(
                id="shot_dynamics_energy_conserved", sim=self.name,
                name="Energy conserved over every shot (kinetic + potential + losses against the start)",
                value=round(worst, 5), limit=round(CONSERVATION_TOL * e_shot, 5), unit="J",
                margin=round(CONSERVATION_TOL * e_shot - worst, 5),
                status="PASS" if worst <= CONSERVATION_TOL * e_shot else "FAIL", validation_level="simulated",
                note=f"max over {len(bolts_gr)} bolts and the dry fire, dt {dt_us} us; tolerance 0.1 % of E_shot {e_shot:.3f} J",
            )
        ]
        diffs = [(r.bolt_gr, r.bal02_diff_pct) for r in rows if r.bal02_diff_pct is not None]
        if diffs:
            gr_w, d_w = max(diffs, key=lambda t: abs(t[1]))
            checks.append(CheckResult(
                id="shot_dynamics_vs_energy_balance", sim=self.name,
                name="Bolt speed against BAL-02 (shot_energy) at the same bolt",
                value=round(d_w, 2), limit=AGREE_PCT, unit="%", margin=round(AGREE_PCT - abs(d_w), 2),
                status="PASS" if abs(d_w) <= AGREE_PCT else "WARN", validation_level="simulated",
                note=(f"largest difference at {gr_w:.0f} gr; BAL-02 runs on draw_force's points (kink "
                      f"{cad.hook_pin_y_B}), this model on the nock (kink {fam.kink_y}). Over 5 % is a finding, explained "
                      "term by term in docs/ballistics/shot_dynamics.md, not a failure of either model"),
            ))
        return out, checks


SIM = ShotDynamicsSim()
