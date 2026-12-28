"""shot_dynamics plugin: BAL-03 time-domain shot model (see model.py for the model, build.py for its inputs).

From sear release to bolt departure in physical time: nock (+ bolt) and bow (limbs, cams on their static
family, strings elastic), string bent at the nock. Outputs bolt speed, timing, string and cable tension, axle
load, where the energy is at departure, the peaks over the run, and a timeline for the cycle contract.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.draw_force.stretch import state_of, stored_J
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
PROVENANCE = (  # {limb_E}, {tested}: the build's own label (provenance_of)
    "simulated: two degrees of freedom (nock with the bolt, bow on draw_force's static family solved with the "
    "string bent at the nock), exact plan-view string length from draw_force's wrap routine, elastic string and "
    "cable in series through the cam ratio, RK4 in physical time; masses BAL-01 (assumed, CAD volume x density), "
    "string EA, damping and rail friction assumed, {limb_E}. No limb modes, no hysteresis "
    "(limb_loss 0), no cam-relative DOF, instant release. {tested}"
)


def provenance_of(design: DesignSpec) -> str:
    ls = design.limbs_strings
    return PROVENANCE.format(limb_E=ls.limb_E_label(), tested=(
        "No shot has been measured or validated" if ls.E_provenance == "measured" else
        "Nothing here is measured or validated"))


# The nut-held start (audit BAL-03.1 F1, SUP 05:50 / 06:55 / 11:10): the shot starts from the string on the nut at
# the latched x. The nut kink is the preset's nut half-width + the CAD's offset of the kink-arc centre from the nut's
# side face (2026-12-01_asbuilt.json: arc centre y 3.5236 on a face at 3.4, offset 0.1236; STR-11 uses the same
# construction for the frozen nut, face 3.25 -> 3.3736). The nut width is latch.nut_thickness_mm, or the
# latch_contact legacy rule 2 (mid_outer - t_mid) - 0.5 when the preset leaves it None (frozen preset: 6.5).
ASBUILT_SNAPSHOT = Path(__file__).resolve().parents[3] / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"


def nut_kink_y(design: DesignSpec) -> tuple[float, str]:
    """Kink y of the string on the nut for this preset, with where it comes from."""
    snap = json.loads(ASBUILT_SNAPSHOT.read_text(encoding="utf-8"))
    arc_y = float(snap["strings"]["anchors"]["primary"]["kink_arc"]["c_B"][1])
    face = max(abs(float(v)) for v in snap["y_extents"]["NutV2-1"]["y_levels"])
    if design.latch.nut_thickness_mm is not None:
        w, w_src = float(design.latch.nut_thickness_mm), "latch.nut_thickness_mm"
    else:
        ps = design.plates_sliders
        w = max(2.0, 2.0 * (ps.mid_outer_y_mm - ps.t_mid_mm) - 0.5)
        w_src = "latch_contact legacy rule 2 (mid_outer - t_mid) - 0.5 (latch.nut_thickness_mm is None)"
    ky = 0.5 * w + (arc_y - face)
    return ky, (f"nut half-width {0.5 * w:.4f} ({w_src}, {w:.3f} wide) + {arc_y - face:.4f}, the CAD's kink-arc centre "
                f"{arc_y:.4f} above the NutV2 side face {face:.4f} (2026-12-01_asbuilt.json, as STR-11); CAD geometry, "
                "the preset's nut width as given")


NOT_MODELLED = [
    "limb vibration modes: the limbs keep the static family's shapes (BAL-11)",
    "hysteresis in the glass limbs (limb_loss 0 in the nominal; an upper estimate of efficiency)",
    "the cam turning relative to the limb tip (cam inertia is in the bow mass; the cable tension and the pin and "
    "clamp loads are recovered from the cam and tip kinematics, Newton-Euler on rigid bodies; the stretch split "
    "between string and cable stays at the static cam ratio)",
    "friction in the cam bore on its axle pin (the pin load is computed; its friction loss is not)",
    "nut and sear dynamics: release is instantaneous (the release snap's height rests on it)",
    "string transverse waves and the string's distributed mass (BAL-11; lumped at the nock here), air, friction of "
    "the string on the nock and of the cam on its axle (BAL-11; a first-order estimate in the study)",
    "out-of-plane (y-z) motion of the bolt and the string; the third direction",
]


def _latched(fam_x_lo: float, fam_x_hi: float, upstream: dict[str, Any], x_full: float | None = None) -> tuple[float, float | None, str]:
    """Latched string x (and z) of this preset from latch_contact's first trigger_pull frame."""
    lc = upstream.get("latch_contact")
    if lc is not None:
        lc = lc.model_dump() if hasattr(lc, "model_dump") else lc
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr:
            x, z = float(fr[0]["string_B"][0]), float(fr[0]["string_B"][1])
            if fam_x_lo <= x <= fam_x_hi:
                return x, z, "latch_contact of this preset, first trigger_pull frame (simulated)"
            return (x_full if x_full is not None else fam_x_lo), z, (
                f"full draw: latch_contact's latched x {x:.3f} is outside the nock-path family")
    # Fallback: draw_force's full-draw point (the last of `points`, not the over-travel end at the rear stop, where
    # the nut-held energy can exceed what the narrower nock path holds)
    return (x_full if x_full is not None else fam_x_lo), None, "full draw: latch_contact gave no trigger_pull frame"


def peak_phase(r: ShotResult) -> dict[str, str]:
    """Per load: 'stroke' (bow before brace, the release snap included) or 'stop' (bow at or past brace), whichever
    holds the larger value (audit BAL-03.2 F1)."""
    return {k: ('stroke' if r.stroke_peaks.get(k, 0.0) > r.stop_peaks.get(k, 0.0) else 'stop') for k in r.stop_peaks}


def _row(r: ShotResult, bal02: dict[float, float], e_ratio: float | None) -> ShotRow:
    p = r.exit_partition_J
    left = p["nock_string_KE_J"] + p["bow_KE_J"] + p["bow_PE_above_brace_J"] + p["string_stretch_J"]
    gr = round(r.bolt_g / GRAIN_G, 1) if r.bolt_g > 0 else 0.0
    v2 = bal02.get(round(gr))
    v_same = r.v_bolt_mps * math.sqrt(e_ratio) if (v2 and e_ratio) else None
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
        bal02_diff_same_E_pct=(100.0 * (v_same / v2 - 1.0) if v_same else None),
        cam_load_peak_N=r.cam_load_peak_N, clamp_peak_N=r.clamp_peak_N, clamp_peak_t_ms=r.clamp_peak_t_ms,
        limb_end_peak_N=r.limb_end_peak_N, Ts_min_N=r.Ts_min_N, cam_load_peak_launch_N=r.cam_load_peak_on_N,
        clamp_peak_launch_N=r.clamp_peak_on_N, at_brace=r.at_brace, release_loads=r.release_loads,
        stop_peaks=r.stop_peaks, stop_peaks_t_ms=r.stop_peaks_t_ms, stop_peaks_draw_mm=r.stop_peaks_s_mm,
        stroke_peaks=r.stroke_peaks, stroke_peaks_t_ms=r.stroke_peaks_t_ms, stroke_peaks_draw_mm=r.stroke_peaks_s_mm,
        peak_phase=peak_phase(r),
        end_partition_J=r.end_partition_J,
    )


def timeline(f: Any, r: ShotResult, z_string: float | None, step_us: float = TIMELINE_STEP_US,
             indices: list[int] | None = None) -> list[TimelineSample]:
    """Decimated samples of a shot's history (recorded every 10 us) for the cycle contract. ``indices`` (TWIN-RING):
    the history records to sample instead of every ``step_us`` (None, the default: unchanged)."""
    fam = f.fam
    h = r.history
    n = len(h["t_s"])
    every = max(1, int(round(step_us / 10.0)))
    beta_f = f.beta
    limbs = [np.asarray(p["limb_xy"], float) for p in fam.pts]
    ptan = [np.asarray(p["primary_tangent_xy"], float) for p in fam.pts]
    stan = [np.asarray(p["secondary_tangent_xy"], float) for p in fam.pts]
    sig = [float(p["sigma_MPa"]) for p in fam.pts]
    eps = [float(p["strain_pct"]) for p in fam.pts]
    ix = f.ix
    z = float(z_string) if z_string is not None else float("nan")
    out = []
    picks = list(indices) if indices is not None else list(range(0, n, every)) + ([n - 1] if (n - 1) % every else [])
    for i in picks:
        b = h["beta_mm"][i]
        row = f.bow(b)
        j = int(np.clip(np.searchsorted(beta_f, max(b, 0.0)) - 1, 0, len(beta_f) - 2))
        w = float(np.clip((max(b, 0.0) - beta_f[j]) / (beta_f[j + 1] - beta_f[j]), 0.0, 1.0))
        limb = ((1.0 - w) * limbs[j] + w * limbs[j + 1]).round(3).tolist()  # past brace: the brace shape (held)
        pt = (1.0 - w) * ptan[j] + w * ptan[j + 1]
        stg = (1.0 - w) * stan[j] + w * stan[j + 1]
        out.append(TimelineSample(
            time_s=h["t_s"][i], nock_B=(fam.x_brace - h["s_mm"][i], fam.kink_y, z), bolt_x_B=fam.x_brace - h["bolt_s_mm"][i],
            v_bolt_mps=h["v_bolt_mps"][i], v_nock_mps=h["v_nock_mps"][i], contact=bool(h["contact"][i]), Tp_N=h["Tp_N"][i], Ts_N=h["Ts_N"][i],
            pin_load_xy_N=(h["pin_x_N"][i], h["pin_y_N"][i]), strings_on_cam_xy_N=(h["cam_x_N"][i], h["cam_y_N"][i]),
            clamp_load_xy_N=(h["clamp_x_N"][i], h["clamp_y_N"][i]), axle_xy_B=(row[ix["axx"]], row[ix["axy"]]),
            cam_phi_deg=row[ix["phi"]], tip_deg=row[ix["tip"]], beta_mm=b, limb_xy_B=limb,
            # TWIN-5: the directions loads() applies Tp and Ts along (model.py: u_primary = -(upx, upy)), the family's
            # tangent points and limb stress/strain at this beta (as limb_xy_B: linear between family points)
            u_primary_xy=(-row[ix["upx"]], -row[ix["upy"]]), u_secondary_xy=(row[ix["usx"]], row[ix["usy"]]),
            primary_tangent_xy_B=(float(pt[0]), float(pt[1])), secondary_tangent_xy_B=(float(stg[0]), float(stg[1])),
            limb_sigma_MPa=(1.0 - w) * sig[j] + w * sig[j + 1], limb_strain_pct=(1.0 - w) * eps[j] + w * eps[j + 1],
        ))
    return out


def family_setup(design: DesignSpec, cad: CadSnapshot, nock_kink_y: float, length_kink_y: float | None = None,
                 calibration: dict | None = None, cam_polylines=None, nock_kink_r: float | None = None) -> Any:
    """The nock-path static family (build.Setup) exactly as ``ShotDynamicsSim.run`` builds it (run calls this).

    nock_kink_r (STR-MODEL): radius of the string centreline's arc round the nock (None = the snapshot's
    hook_pin_r_mm, unchanged)."""
    cal = dict(calibration or {})
    if cam_polylines is None:
        return solve_family(design, cad, nock_kink_y, length_kink_y, mass_overrides=cal or None,
                            source=f"draw_force.solve_at_string_x kink_y={nock_kink_y}", kink_r=nock_kink_r)
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM

    dff, _ = DRAW_SIM.solve_at_string_x(design, cad, [], kink_y=nock_kink_y, length_kink_y=length_kink_y,
                                        cam_polylines=cam_polylines, kink_r=nock_kink_r)
    setup = solve_family(design, cad, nock_kink_y, length_kink_y, mass_overrides=cal or None, df_out=dff,
                         source=f"draw_force.solve_at_string_x kink_y={nock_kink_y}, cam_polylines given",
                         kink_r=nock_kink_r)
    setup.cam_polyline = cam_polylines[0]
    return setup


def simulate_kwargs(dt_us: float = DT_US_NOMINAL) -> dict[str, Any]:
    """The nominal model settings ``run`` passes to every ``simulate`` call."""
    return dict(zeta=ZETA_NOMINAL, rail_mu=RAIL_MU_NOMINAL, limb_loss=LIMB_LOSS_NOMINAL, dt_us=dt_us,
                crossbow_mass_g=CROSSBOW_MASS_G)


def rerun_shot(base: dict[str, Any], f: Any, bolt_gr: float | None, shot_energy: dict[str, Any] | None = None,
               dry: ShotResult | None = None, with_dry: bool = True) -> tuple[dict[str, Any], ShotResult | None]:
    """TWIN-6: one shot setting re-run on a run's own family, without re-solving the family.

    ``base``: a ``ShotDynamicsOutput`` dump of ``run`` (its E_shot_J, latched x and z, dt_us are reused as given);
    ``f``: ``Fields`` of that run's family (``family_setup(...).fields(ea_n)``) at the string EA wanted;
    ``bolt_gr``: the bolt (None: the dry fire only); ``shot_energy``: the run's upstream shot_energy dump (BAL-02
    comparison columns of the row, as ``run``); ``dry``: the dry fire already simulated on ``f`` (None: simulate it);
    ``with_dry`` False: keep ``base``'s dry fire as it is (when ``f`` is at ``base``'s own EA, it is the same run).
    Returns the output dict of that setting (``rows`` = the one bolt, ``timeline`` its timeline; for the dry fire
    ``rows`` and ``timeline`` are empty and ``timeline_bolt_gr`` None) and the dry-fire ShotResult. Same
    ``simulate``, ``_row`` and ``timeline`` calls as ``run``, so a bolt of ``run``'s list gives its row exactly."""
    e_shot, x_l = float(base["E_shot_J"]), float(base["latched_string_x_B"])
    tl0 = (base.get("timeline") or base.get("dry_fire_timeline") or [{}])[0]
    z_l = tl0.get("nock_B", [None, None, None])[2]
    se = shot_energy or {}
    e_bal02 = float(se["E_shot_J"]) if se.get("E_shot_J") is not None else None
    bal02 = {round(float(r["bolt_gr"])): float(r["v_mps"]) for r in se.get("rows", [])}
    e_ratio = (e_bal02 / e_shot) if (e_bal02 and e_shot) else None
    kw = simulate_kwargs(float(base["dt_us"]))
    out = dict(base)
    out.update(
        ea_N=float(f.ea), E_nock_path_at_latch_J=f.energy_above_brace_at_x(x_l), Uc_residual_J=f.Uc_residual_J,
        wrap_table={k: (v if isinstance(v, (int, float, str)) or v is None else str(v))
                    for k, v in f.wrap.items() if k not in ("beta", "s", "delta")},
        rows=[], timeline=[], timeline_bolt_gr=None)
    if with_dry:
        if dry is None:
            dry = simulate(f, 0.0, e_shot, x_l, **kw)
        out.update(dry_fire=_row(dry, {}, None).model_dump(),
                   dry_fire_timeline=[s.model_dump() for s in timeline(f, dry, z_l)])
    if bolt_gr is not None:
        r = simulate(f, float(bolt_gr) * GRAIN_G, e_shot, x_l, **kw)
        out.update(rows=[_row(r, bal02, e_ratio).model_dump()], timeline_bolt_gr=float(bolt_gr),
                   timeline=[s.model_dump() for s in timeline(f, r, z_l)])
    return out, dry


class ShotDynamicsSim(SimModule):
    name = "shot_dynamics"
    label = "Shot dynamics, time domain (0D + timeline)"
    plane = "XY"
    version = "1.6.0"  # STRETCH-ON: runs on the draw curve of strings that stretch when the design asks for it, energy for the shot limbs + strings; fixed lengths unchanged. 1.5.0 SHOT-SEAM: the string stiffness passes brace without a kink, stretch table wide enough for a soft cord (one-step force spikes gone; peaks of the string stop up to 1 % higher). 1.4.0 STR-MODEL: optional nock_kink_r (sized cord round the nock's rear round); default None unchanged. 1.3.0 STR-SEAT: optional nut_kink_r (the nut seat's arc radius) for the nut-held energy probe; default None unchanged. 1.2.1 TWIN-CHK: additive timeline field v_nock_mps (the model's own history column); nothing computed changes. 1.2.0 TWIN-5: additive timeline fields (load directions, tangent points, limb strain) and dry_fire_timeline; nothing computed changes. 1.1.0 TWIN-1: optional cam_polylines argument (a proposed cam, e.g. STR-03's cam D), passed to its own draw_force solves (family and nut probe); default None unchanged. 1.0.0 BAL-03
    requires = ["draw_force", "latch_contact", "shot_energy"]
    design_sections = ("limbs_strings", "solver", "latch")
    # CORE-03: the engine passes this package's calibration items (BAL-01 mass items, the shape
    # load_mass_model(overrides=...) takes) as run(..., calibration=items)
    calibration_namespace = "shot_energy"
    OutputModel = ShotDynamicsOutput

    def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict, calibration: dict | None = None,
            nock_kink_y: float | None = None, length_kink_y: float | None = None, bolts_gr: tuple = BOLTS_GR,
            ea_n: float = EA_NOMINAL_N, dt_us: float = DT_US_NOMINAL, nut_kink: float | None = None,
            nut_kink_r: float | None = None,
            e_shot_j: float | None = None, cam_polylines=None, nock_kink_r: float | None = None) -> tuple[ShotDynamicsOutput, list[CheckResult]]:
        """cam_polylines (TWIN-1): other cam pitch curves, as draw_force.solve_at_string_x takes them, used by this
        sim's own draw_force solves (the nock-path family and the nut-held probe) and as the family's primary track,
        as shot_dynamics.after_shot_pick does for the STR-03 pick. None = the snapshot's cam (default, unchanged).
        upstream["draw_force"] must then come from the same cam."""
        if nock_kink_y is None:
            nock_kink_y = 0.5 * float(design.latch.bolt_nock_tang_width_mm)
            k_src = (f"assumed: half the preset's bolt_nock_tang_width_mm ({design.latch.bolt_nock_tang_width_mm} mm); "
                     "there is no bolt or nock part in the CAD (CAD-09 'nock_tang': not readable). The frozen preset "
                     "carries the schema default 6.0; the as-built presets 2.5 (CAD_CHANGES section 10)")
        else:
            k_src = "given by the caller"
        cal = dict(calibration or {})
        setup = family_setup(design, cad, nock_kink_y, length_kink_y, cal, cam_polylines, nock_kink_r)
        if nock_kink_r is not None:
            k_src += f"; kink arc radius {float(nock_kink_r):.4f} (STR-MODEL: nock rear round R1.25 + served offset)"
        fam = setup.family
        f = setup.fields(ea_n)
        x_lo, x_hi = fam.x_brace - float(fam.s[-1]), fam.x_brace
        pts = setup.df_out.points
        x_full = float(max(pts, key=lambda p_: p_.draw_mm).string_x_B) if pts else None
        x_l, z_l, src = _latched(x_lo, x_hi, upstream, x_full)
        se = upstream.get("shot_energy")
        se = se.model_dump() if hasattr(se, "model_dump") else (se or {})
        e_bal02 = float(se["E_shot_J"]) if se.get("E_shot_J") is not None else None
        # Energy for the shot (audit BAL-03.1 F1): the nut-held latched state of the preset's own string, i.e. the
        # limb energy above brace with the string bent on the nut at the latched x (one draw_force probe). Not
        # shot_energy's E_shot_J, which is on draw_force's 5.352 kink (BAL-02's reference path).
        if nut_kink is None:
            nut_ky, nut_src = nut_kink_y(design)
        else:
            nut_ky, nut_src = float(nut_kink), "given by the caller"
        if nut_kink_r is not None:  # STR-SEAT: the nut seat's arc radius (px2_twin.core.string_seat)
            nut_src += f"; kink arc radius {float(nut_kink_r):.4f} (string_seat nut: R0.5 roll-out + served offset)"
        e_shot, basis, nut_held = None, "", False
        if e_shot_j is not None:
            e_shot, basis = float(e_shot_j), "given by the caller"
        else:
            from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM

            dfn, probes = DRAW_SIM.solve_at_string_x(design, cad, [x_l], kink_y=nut_ky, length_kink_y=length_kink_y,
                                                     cam_polylines=cam_polylines, kink_r=nut_kink_r)
            if probes and probes[0] is not None:
                e_shot = stored_J(dfn, probes[0]) - stored_J(dfn, dfn.brace)
                st = state_of(dfn)
                nut_held = True
                basis = (f"nut-held latched state: {'limb' if st is None else 'limb and string'} energy above brace with the string on the nut (kink {nut_ky:.4f}) "
                         f"at the latched x {x_l:.3f}, draw_force.solve_at_string_x on the preset's string (length kink "
                         f"{cad.hook_pin_y_B if length_kink_y is None else length_kink_y}, Lp {dfn.Lp_mm:.3f}); "
                         + ("rigid string, i.e. the lengths read as loaded lengths (STR-11 section 9)" if st is None else
                            f"strings that stretch, EA {st.ea_primary_N / 1000.0:g} kN in the slow draw (assumed), lengths "
                            "true at brace")
                         + f"; simulated, {design.limbs_strings.limb_E_label()}")
        if e_shot is None:
            e_shot = e_bal02 if e_bal02 is not None else f.energy_above_brace_at_x(x_l)
            basis = ("NOT nut-held: the nut probe at the latched x did not converge; "
                     + ("shot_energy E_shot_J (draw_force's 5.352 kink)" if e_bal02 is not None
                        else "the nock-path family's own energy at the latched x"))
        bal02 = {round(float(r["bolt_gr"])): float(r["v_mps"]) for r in se.get("rows", [])}
        e_ratio = (e_bal02 / e_shot) if (e_bal02 and e_shot) else None
        kw = simulate_kwargs(dt_us)
        results = {gr: simulate(f, gr * GRAIN_G, e_shot, x_l, **kw) for gr in bolts_gr}
        dry = simulate(f, 0.0, e_shot, x_l, **kw)
        rows = [_row(results[gr], bal02, e_ratio) for gr in bolts_gr]
        tl_gr = TIMELINE_BOLT_GR if TIMELINE_BOLT_GR in results else bolts_gr[0]
        out = ShotDynamicsOutput(
            provenance=provenance_of(design),
            model="px2_twin/sims/shot_dynamics/model.py (docs/ballistics/shot_dynamics.md)",
            nock_kink_y_B=fam.kink_y, nock_kink_source=k_src, string_length_kink_y_B=length_kink_y,
            Lp_mm=fam.Lp, Ls_mm=fam.Ls, latched_string_x_B=x_l, latched_source=src, E_shot_J=e_shot, E_shot_basis=basis,
            E_shot_nut_held=nut_held, nut_kink_y_B=nut_ky, nut_kink_source=nut_src, E_energy_balance_J=e_bal02,
            E_nock_path_at_latch_J=f.energy_above_brace_at_x(x_l), ea_N=ea_n, zeta=ZETA_NOMINAL, rail_mu=RAIL_MU_NOMINAL,
            limb_loss=LIMB_LOSS_NOMINAL, dt_us=dt_us, crossbow_mass_g=CROSSBOW_MASS_G,
            crossbow_mass_source=CROSSBOW_MASS_SOURCE,
            wrap_table={k: (v if isinstance(v, (int, float, str)) or v is None else str(v))
                        for k, v in f.wrap.items() if k not in ("beta", "s", "delta")},
            Uc_residual_J=f.Uc_residual_J, rows=rows, dry_fire=_row(dry, {}, None), timeline_bolt_gr=tl_gr,
            timeline=timeline(f, results[tl_gr], z_l), dry_fire_timeline=timeline(f, dry, z_l), calibration_applied=sorted(cal), not_modelled=NOT_MODELLED,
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
        diffs = [(r.bolt_gr, r.bal02_diff_pct, r.bal02_diff_same_E_pct) for r in rows if r.bal02_diff_pct is not None]
        if diffs:
            gr_w, d_w, d_e = max(diffs, key=lambda t: abs(t[1]))
            e_term = (f"; of it, the start energy: this model {e_shot:.3f} J (nut-held) against BAL-02's {e_bal02:.3f} J "
                      f"(5.352 kink), {100.0 * (1.0 / math.sqrt(e_ratio) - 1.0):+.2f} % on speed; at the same energy the "
                      f"models differ by {d_e:+.2f} %") if (e_ratio and d_e is not None) else ""
            checks.append(CheckResult(
                id="shot_dynamics_vs_energy_balance", sim=self.name,
                name="Bolt speed against BAL-02 (shot_energy) at the same bolt",
                value=round(d_w, 2), limit=AGREE_PCT, unit="%", margin=round(AGREE_PCT - abs(d_w), 2),
                status="PASS" if abs(d_w) <= AGREE_PCT else "WARN", validation_level="simulated",
                note=(f"largest difference at {gr_w:.0f} gr{e_term}. BAL-02 runs on draw_force's points (kink "
                      f"{cad.hook_pin_y_B}), this model on the nock (kink {fam.kink_y}). Both share the bow model (static "
                      "family, BAL-01 masses), so agreement checks the code, not the physics left out of both (limb modes, "
                      "hysteresis, axle friction). Over 5 % is a finding, explained term by term in "
                      "docs/ballistics/shot_dynamics.md, not a failure of either model"),
            ))
        return out, checks


SIM = ShotDynamicsSim()
