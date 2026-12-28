"""bolt plugin (BAL-08): three bolts (154, 250, ~400 gr) with a flat-tang nock for the NutV2 3.0 mm groove,
their fit against the CAD, and their launch from the energy balance (shot_energy, BAL-02 as merged).

BAL-05 (bolt on the rail) extends this package; the design data is bolts_v1.json.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.bolt.design import (
    DESIGN_FILE,
    BOLT_REST_DZ,
    GRAIN_G,
    STR11_METRICS,
    STRING_R,
    STRING_Z_CAD_SKETCH,
    STRING_Z_LATCH_SIM,
    bolts_from,
    equivalent_kink_y,
    euler_linear,
    euler_pinned,
    floor_z_at,
    GuideClearance,
    load_designs,
    MARGIN_MIN_CAL,
    MARGIN_MIN_PCT_L,
    read_guide,
    read_nut,
    read_spring,
    slack_at_release,
    static_margin,
    string_samples,
    string_shaft_clearance,
    string_z_at_nock,
    underside_at,
)
from px2_twin.sims.bolt.schema import BoltOutput, BoltRow, Interface, NockDesign, StringAtNock
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import EA_NOMINAL_N, ZETA_NOMINAL, ShotPath, launch
from px2_twin.sims.shot_energy.masses import latest_cad_export, load_mass_model, virtual_mass

PROVENANCE = (  # {limb_E}, {tested}: the build's own label
    "bolt and nock dimensions, materials and tolerance bands assumed (BAL-08 design, bolts_v1.json); fit against "
    "geometry read from the CAD (NutV2: snapshot 2026-12-01_asbuilt; BoltGuide and BoltSpring: CAD-01 export meshes); "
    "string position at the latch and cam tangent points simulated (latch_contact, draw_force); launch simulated by "
    "the energy balance of shot_energy (BAL-02 as merged) on assumed masses, string EA and damping, {limb_E}; shaft and "
    "tang strength are hand formulas with assumed constants, given as numbers for BAL-05, not as checks. {tested}"
)
FROZEN_PRESET = "frozen_2026_11_29"
F_DESIGN_N = 600.0  # nut overload (NORTH_STAR section 4), assumed as the bolt's design load
FROZEN_E_SHOT_J = 19.501  # shot_energy's own E on the frozen preset's path at the latched x (kink 5.352)
NORTH_STAR_ASSUMED_EFFICIENCY = 0.65
MASS_TOL = 0.02
# CAD's drawn Load pose of the string (STR-11, cad_path.meets_cam_at_B): the CAD string is 20 mm shorter than the
# build's, so this pose is a bound, not the build
CAD_POSE_CAM_POINT = (-66.8367, 14.958)
# nock travel from the latch at which the string's z is evaluated, besides draw_force's own points: fine near the
# latch, where BAL-03 puts the peak force (about 0.1 mm into the stroke) and where the string climbs onto the walls
EARLY_STROKE_MM = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.5, 10.0)
GABRIEL_STRAIN_CAP_PCT = 0.77  # Gabriel 2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md)


def _str11_build_energy() -> tuple[float, str, tuple[float, float]]:
    d = json.loads(STR11_METRICS.read_text(encoding="utf-8"))
    p = d["E_sweep"]["35"]["cad_today"]["nut_asbuilt"]["positions"]["latched"]
    strain = (float(p["strain_bending_pct"]), float(p["strain_with_membrane_pct"]))
    return float(p["U_above_brace_J"]), (
        f"STR-11 as merged: build string (CAD path, Lp 184.810) on today's nut, latched x {p['string_x_B']}, E 35 "
        f"(assumed), rigid: {p['U_above_brace_J']:.3f} J above brace, {p['hook_N']:.1f} N on the nut, limb strain "
        f"{strain[0]:.3f} % bending / {strain[1]:.3f} % with membrane, ABOVE Gabriel's {GABRIEL_STRAIN_CAP_PCT} % cap: "
        "the joules are this build's; the build at 0.77 % is not simulated yet (STR-13 / STR-03) "
        "(docs/strings/cad_string_path_metrics.json E_sweep.35.cad_today.nut_asbuilt.positions.latched; simulated)"), strain


def _nut_kink_y() -> tuple[float, str]:
    d = json.loads(STR11_METRICS.read_text(encoding="utf-8"))
    h = d["holders"]["nut_asbuilt"]
    return float(h["kink_y"]), "STR-11 as merged, holders.nut_asbuilt (CAD: NutV2 side face 3.4, corner at face + 1.5)"


def _latched_z(upstream: dict[str, Any]) -> tuple[float, str]:
    lc = upstream.get("latch_contact")
    if lc is not None:
        lc = lc.model_dump() if hasattr(lc, "model_dump") else lc
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr:
            return float(fr[0]["string_B"][1]), "latch_contact, first trigger_pull frame (simulated)"
    return STRING_Z_LATCH_SIM, "latch_contact's latched z as recorded by STR-11 (simulated); latch_contact not supplied"


def _check(cid: str, name: str, value: float, limit: float, unit: str, ok: bool, level: str, note: str,
           warn_only: bool = False) -> CheckResult:
    status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
    return CheckResult(id=cid, sim="bolt", name=name, value=round(value, 4), limit=limit, unit=unit,
                       margin=round(value - limit, 4), status=status, validation_level=level, note=note)


class BoltSim(SimModule):
    name = "bolt"
    label = "Bolt and nock (BAL-08)"
    plane = "XZ"
    version = "1.2.0"  # BOLT-NOCK: nock groove, CAD saddle and fletch mass, rest line +0.053, display pose
    requires = ["draw_force", "latch_contact", "shot_energy"]
    design_sections = ("limbs_strings", "solver", "latch")
    OutputModel = BoltOutput
    design_file = DESIGN_FILE  # the bolt designs (data): a test or a what-if may point this at another file

    def design_cache_slice(self, design_dict: dict[str, Any]) -> Any:
        """The DesignSpec sections, plus the bolt data file and the CAD export it reads: editing bolts_v1.json
        (Gabriel's override) must not return a cached result."""
        sl = {sec: design_dict[sec] for sec in self.design_sections}
        sl["_bolts_file_sha256"] = hashlib.sha256(Path(self.design_file).read_bytes()).hexdigest()
        exp = latest_cad_export()
        sl["_cad_export"] = exp.name if exp is not None else None
        return sl

    def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict) -> tuple[BoltOutput, list[CheckResult]]:
        doc = load_designs(self.design_file)
        bolts = bolts_from(doc)
        tang = doc["tang"]
        tol = doc["tolerance"]
        nut = read_nut()
        exp = latest_cad_export()
        if exp is None:
            raise FileNotFoundError("no CAD export under data/cad_exports: the BoltGuide and BoltSpring are read from it")
        guide = read_guide(exp)

        df = upstream["draw_force"]
        se = upstream["shot_energy"]
        se = se.model_dump() if hasattr(se, "model_dump") else se
        x_l = float(se["latched_string_x_B"])
        z_l, z_src = _latched_z(upstream)

        # --- where the bolt sits
        x_r = x_l + STRING_R  # rear face of the tang on the string's front, at the latch
        a = 0.5 * tang["thickness_mm"]
        r_c = tang["plan_end_radius_mm"]
        od = doc["shaft"]["od_mm"]

        def z_axis(x: float) -> float:
            # BAL-08's nock checks stay on BOLT-G's fitted floor line + r. BOLT-NOCK: the CAD bolt rests BOLT_REST_DZ
            # higher (display_pose below); on that line the floor and string-on-tang margins grow by 0.053, the spring gap
            # WARN shrinks by 0.053, and
            # the latch offset below the axis is 0.627 instead of 0.574 (docs/handoffs/BOLT-NOCK.md D4)
            return guide["bottom_z0"] + guide["bottom_slope"] * x + 0.5 * od

        za = z_axis(x_r)
        z_lo, z_hi = za - 0.5 * tang["height_mm"], za + 0.5 * tang["height_mm"]
        zs = (min(z_l, STRING_Z_CAD_SKETCH), max(z_l, STRING_Z_CAD_SKETCH))
        eb = tang["edge_break_mm"]
        z_margin_latch = min(zs[0] - (z_lo + eb), (z_hi - eb) - zs[1])

        # --- fit in the groove (y)
        g = nut["groove_width"]
        t = tang["thickness_mm"]
        c_nom = 0.5 * (g - t)
        c_min = 0.5 * ((g + tol["groove_width_band_mm"][0]) - (t + tol["tang_thickness_band_mm"][1]))
        c_pos = c_min - max(abs(v) for v in tol["bolt_axis_to_groove_y_band_mm"])
        floor_c = z_lo - floor_z_at(nut, a)
        play = guide["trough_R"] - 0.5 * od  # a round shaft in the round trough: centred by gravity only (audit #1 F3)
        cant = tuple(math.degrees(math.asin(min(1.0, c / play))) if c > 0 else 0.0 for c in (c_nom, c_min, c_pos))

        # --- string path along the stroke (draw_force's cam tangent points), from the latch to brace
        pts = [p for p in df.points if p.string_x_B >= x_l - 1e-9]
        clear = []
        for p in pts:
            tgt = np.array(p.primary_tangent_xy, float)
            clear.append(string_shaft_clearance(p.string_x_B + STRING_R, a, tang["length_mm"], od, tgt, r_c))
        # at the latch itself (interpolated tangent point)
        xs = np.array([p.string_x_B for p in df.points])
        ty = np.array([p.primary_tangent_xy for p in df.points])
        order = np.argsort(xs)
        tgt_l = np.array([np.interp(x_l, xs[order], ty[order, 0]), np.interp(x_l, xs[order], ty[order, 1])])
        c_latch = string_shaft_clearance(x_r, a, tang["length_mm"], od, tgt_l, r_c)
        c_stroke = min([c_latch] + clear)
        c_cad = string_shaft_clearance(x_r, a, tang["length_mm"], od, np.array(CAD_POSE_CAM_POINT), r_c)
        def tgt_at(x: float) -> np.ndarray:
            return np.array([np.interp(x, xs[order], ty[order, 0]), np.interp(x, xs[order], ty[order, 1])])

        # --- where the string bears on the nock in z, latch to brace (audit #1 F1)
        gc = GuideClearance(exp)
        x_brace = max(p.string_x_B for p in df.points)
        sx = sorted({round(x_l + d, 6) for d in EARLY_STROKE_MM} | {round(p.string_x_B, 6) for p in pts})
        sx = [x for x in sx if x <= x_brace + 1e-9]
        at_nock = []
        for x in sx:
            xr_i = x + STRING_R
            zg, at = string_z_at_nock(gc, xr_i, a, tgt_at(x), r_c)
            z_free = zs if x <= x_l + 1e-9 else (zs[1], zs[1])  # after release the string is in its own plane
            band = (max(z_free[0], zg), max(z_free[1], zg))
            at_nock.append(StringAtNock(
                stroke_mm=x - x_l, string_x_B=x, axis_z_B=z_axis(xr_i), z_guide_B=zg if math.isfinite(zg) else None,
                z_band_B=band, z_band_walls_cut_B=z_free, binds_at_xy_B=at))
        h2 = 0.5 * tang["height_mm"]
        z_margin = min(min(q.z_band_B[0] - (q.axis_z_B - h2 + eb), (q.axis_z_B + h2 - eb) - q.z_band_B[1]) for q in at_nock)
        z_margin_cut = min(min(q.z_band_walls_cut_B[0] - (q.axis_z_B - h2 + eb),
                               (q.axis_z_B + h2 - eb) - q.z_band_walls_cut_B[1]) for q in at_nock)
        lifted = [q for q in at_nock if q.z_guide_B is not None and q.z_guide_B > zs[1] + 1e-9]
        lift_off = lifted[0].stroke_mm if lifted else None
        above = ((min(q.z_band_B[0] - q.axis_z_B for q in lifted), max(q.z_band_B[1] - q.axis_z_B for q in lifted))
                 if lifted else (float("nan"), float("nan")))
        above_cut = (min(q.z_band_walls_cut_B[0] - q.axis_z_B for q in at_nock),
                     max(q.z_band_walls_cut_B[1] - q.axis_z_B for q in at_nock))
        crossed = [q for q in at_nock if q.z_band_B[0] > q.axis_z_B]
        cross = crossed[0].stroke_mm if crossed else None
        plateau = [q.z_band_B[0] - q.axis_z_B for q in at_nock if q.stroke_mm >= 7.5 - 1e-9]
        e_max = max(max(abs(q.z_band_B[0] - q.axis_z_B), abs(q.z_band_B[1] - q.axis_z_B)) for q in at_nock)

        # --- BoltSpring over the bolt (audit #1 F2: its underside hump, not its lead-in lip)
        spring = read_spring(exp, x_from=x_r)

        def bolt_top(x: float, h_t: float) -> float:
            return z_axis(x) + (0.5 * h_t if x < x_r + tang["length_mm"] else 0.5 * od)

        def spring_gap_for(h_t: float) -> float:
            return min(z - bolt_top(x, h_t) for x, z in zip(spring["profile_x"], spring["profile_z"]))

        spring_gap = spring_gap_for(tang["height_mm"])
        # the string passes under the spring as the nock goes by: cord top against the underside (audit #1 O2)
        ss_drawn, ss_cut = math.inf, math.inf
        for q in at_nock:
            for w in string_samples(q.string_x_B + STRING_R, a, tgt_at(q.string_x_B), r_c):
                u = underside_at(spring, float(w[0]))
                if math.isfinite(u):
                    ss_drawn = min(ss_drawn, u - (q.z_band_B[1] + STRING_R))
                    ss_cut = min(ss_cut, u - (q.z_band_walls_cut_B[1] + STRING_R))

        k_eq = equivalent_kink_y(x_r, a, tgt_l, r_c)
        nut_k, nut_k_src = _nut_kink_y()
        slack = slack_at_release(x_r, a, tgt_l, nut_k, r_c)
        slack_sq = slack_at_release(x_r, a, tgt_l, nut_k, 0.0)

        # --- string over the BoltGuide walls
        g_over = (guide["wall_top_min"] - (zs[1] - STRING_R), guide["wall_top_max"] - (zs[0] - STRING_R))

        # --- launch: energy balance (BAL-02)
        from px2_twin.sims.draw_force.sim import limb_frame_cad

        cad_m = limb_frame_cad(design, cad)  # LIMB-TWIN: masses in draw_force's limb frame
        mm = load_mass_model(design, cad_m)
        vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad_m.limb.free_length_mm, cad.hook_pin_y_B)
        path = ShotPath(df, vm)
        s_l = path.s_at_x(x_l)
        e_own = path.energy_above_brace(s_l)
        frozen = getattr(design, "name", None) == FROZEN_PRESET and abs(e_own - FROZEN_E_SHOT_J) < 0.01
        strain = None
        basis_note = None
        if frozen:
            e_shot, e_basis, strain = _str11_build_energy()
        else:
            e_shot, e_basis = None, ("this preset's own draw_force path: limb energy above brace at the latched x "
                                     f"({e_own:.3f} J); the STR-11 build-string energy belongs to the frozen preset")
            if getattr(design, "name", None) == FROZEN_PRESET:
                # audit #1 O3: the gate must not switch the basis silently
                basis_note = (f"the frozen preset's own energy at the latch is {e_own:.3f} J, not the {FROZEN_E_SHOT_J} J "
                              "it had when BAL-08 was written: draw_force or latch_contact moved, so the STR-11 build "
                              "energy was NOT applied and the launch rows are on this preset's own energy")
                e_basis = "WARNING: " + basis_note + ". " + e_basis
        fields = ElasticFields(path)
        F_latch = float(np.interp(-x_l, -np.array([p.string_x_B for p in df.points]),
                                  np.array([p.hook_N for p in df.points])))

        rows = []
        for b in bolts:
            m = b.mass_g()
            r = launch(path, m, s_l, EA_NOMINAL_N, ZETA_NOMINAL, e_shot_j=e_shot, fields=fields)
            E = float(r["E_shot_J"])
            ke65 = NORTH_STAR_ASSUMED_EFFICIENCY * E
            free = b.length - b.lt
            e_t = e_max  # largest string-to-axis offset, latch to brace, guide as drawn
            A_t = b.t * b.h
            sig_t = F_DESIGN_N / A_t + F_DESIGN_N * e_t / (b.t * b.h ** 2 / 6.0)
            p_t = math.pi ** 2 * b.E_GPa * 1e3 * (b.h * b.t ** 3 / 12.0) / (2.0 * b.lt) ** 2
            target = [d for d in doc["designs"] if d["id"] == b.id][0]["target_gr"]
            sm, sm5 = static_margin(b), static_margin(b, 5.0)
            fins = b.vanes is not None
            rows.append(BoltRow(
                id=b.id, material=b.material, target_gr=target, length_mm=b.length, mass_g=m, mass_gr=m / GRAIN_G,
                mass_provenance="assumed (design volume x handbook density; rod + PLA vanes, glue and saddle)",
                com_from_nock_mm=b.com_from_rear(), foc_pct=b.foc_pct(), tip_x_B=x_r + b.length, shaft_free_length_mm=free,
                E_shot_J=E, v_mps=float(r["v_mps"]), v_fps=float(r["v_fps"]), KE_bolt_J=float(r["KE_bolt_J"]),
                efficiency=float(r["efficiency"]), method=str(r["method"]), left_in_bow_J=float(r["E_left_in_bow_J"]),
                T_peak_N=r.get("T_peak_N"), KE_at_65pct_J=ke65, v_at_65pct_mps=math.sqrt(2.0 * ke65 / (m * 1e-3)),
                euler_const_N=euler_pinned(b.E_GPa, b.od, free), euler_linear_N=euler_linear(b.E_GPa, b.od, free),
                F_latch_N=F_latch, tang_stress_MPa=sig_t, tang_buckling_N=p_t, yield_MPa=b.yield_MPa,
                string_shaft_clearance_mm=c_stroke, spring_gap_mm=spring_gap_for(b.h),
                rod_mass_g=b.rod_mass_g(), vane_mass_g=b.vane_mass_g(),
                rod_foc_pct=100.0 * (b.rod_com_from_rear() - 0.5 * b.length) / b.length,
                static_margin_cal=sm["margin_cal"], static_margin_pct_L=sm["margin_pct_L"],
                static_margin_body5_cal=sm5["margin_cal"], static_margin_body5_pct_L=sm5["margin_pct_L"],
                cg_from_tip_mm=sm["cg_tip"], cp_from_tip_mm=sm["cp_tip"],
                static_margin_provenance=("assumed: Barrowman hand calculation (BOLT-WING options.py, moved to "
                                          "bolt.design.static_margin), weaker plane, "
                                          + ("vanes of bolts_v1.json" if fins else "bare rod, no vanes")),
            ))

        nock = NockDesign(
            thickness_mm=t, height_mm=tang["height_mm"], length_mm=tang["length_mm"],
            plan_end_radius_mm=tang["plan_end_radius_mm"], centre_y_B=nut["groove_centre_y"], rear_face_x_B=x_r,
            z_band_B=(z_lo, z_hi), kink_y_sharp_B=a, kink_y_equivalent_B=k_eq, nut_kink_y_B=nut_k,
            slack_at_release_mm=slack, slack_at_release_square_end_mm=slack_sq, groove_width_mm=g,
            clearance_per_side_nominal_mm=c_nom, clearance_per_side_min_mm=c_min,
            clearance_per_side_min_with_position_mm=c_pos,
            fit=(f"clearance (sliding) fit: {t:.2f} tang in the {g:.2f} groove, {c_nom:.2f} per side nominal, {c_min:.2f} "
                 f"at the machining bands, {c_pos:.2f} with the trough centre "
                 f"{max(abs(v) for v in tol['bolt_axis_to_groove_y_band_mm']):.2f} off the groove centre, for a bolt lying "
                 f"level at the bottom of the trough. The trough does not hold the bolt sideways: a Ø{od:g} shaft in the "
                 f"R {guide['trough_R']:.3f} trough has {play:.3f} mm of radial play and is centred by gravity only; rolled "
                 f"by an angle phi it moves {play:.3f} sin(phi) sideways, so the tang meets a groove wall at {cant[0]:.1f} deg "
                 f"nominal, {cant[1]:.1f} deg at the bands, {cant[2]:.1f} deg with the position band. Past that the groove "
                 "guides the tang, with a fraction of the bolt's weight"),
            floor_clearance_mm=floor_c, string_z_band_B=zs, string_z_margin_mm=z_margin,
            string_z_margin_latch_mm=z_margin_latch,
            string_offset_below_axis_mm=(za - zs[1], za - zs[0]),
            string_lift_off_stroke_mm=lift_off, string_crosses_axis_stroke_mm=cross, string_above_axis_over_guide_mm=above,
            string_above_axis_walls_cut_mm=above_cut, lateral_play_mm=play, cant_groove_contact_deg=cant,
        )

        interfaces = [
            Interface(name="groove width", value=g, unit="mm", provenance="CAD", source=nut["source"]),
            Interface(name="groove centre y", value=nut["groove_centre_y"], unit="mm", provenance="CAD", source=nut["source"]),
            Interface(name="claw outer face |y|", value=nut["claw_face_y"], unit="mm", provenance="CAD", source=nut["source"]),
            Interface(name="groove floor bottom z (saved = latched pose)", value=nut["groove_floor_z"], unit="mm",
                      provenance="CAD", source=nut["source"]),
            Interface(name="nut front x", value=nut["nut_front_x"], unit="mm", provenance="CAD", source=nut["source"]),
            Interface(name="nut top z", value=nut["nut_top_z"], unit="mm", provenance="CAD", source=nut["source"]),
            Interface(name="BoltGuide rear end x", value=guide["rear_x"], unit="mm", provenance="CAD", source=guide["source"]),
            Interface(name="BoltGuide front end x", value=guide["front_x"], unit="mm", provenance="CAD", source=guide["source"]),
            Interface(name="BoltGuide trough radius", value=guide["trough_R"], unit="mm", provenance="CAD", source=guide["source"]),
            Interface(name="BoltGuide trough bottom z at the nock (extrapolated)", value=z_axis(x_r) - 0.5 * od, unit="mm",
                      provenance="CAD", source=guide["source"]),
            Interface(name="BoltGuide trough slope (rises forward)", value=math.degrees(math.atan(guide["bottom_slope"])),
                      unit="deg", provenance="CAD", source=guide["source"]),
            Interface(name="BoltSpring underside, lowest over the bolt (hump) z", value=spring["hump_z"], unit="mm",
                      provenance="CAD", source=spring["source"]),
            Interface(name="BoltSpring hump x", value=spring["hump_x"], unit="mm", provenance="CAD", source=spring["source"]),
            Interface(name="BoltSpring lead-in lip bottom z (not the contact)", value=spring["lip_bottom_z"], unit="mm",
                      provenance="CAD", source=spring["source"]),
            Interface(name="bolt lateral play in the trough (radial)", value=play, unit="mm", provenance="CAD",
                      source=guide["source"] + "; minus the assumed shaft radius"),
            Interface(name="BoltSpring front x", value=spring["front_x"], unit="mm", provenance="CAD", source=spring["source"]),
            Interface(name="string x at the latch", value=x_l, unit="mm", provenance="simulated",
                      source="shot_energy.latched_string_x_B (latch_contact)"),
            Interface(name="string z at the latch", value=z_l, unit="mm", provenance="simulated", source=z_src),
            Interface(name="string z, CAD sketch plane", value=STRING_Z_CAD_SKETCH, unit="mm", provenance="CAD",
                      source="2026-12-01_asbuilt strings.anchors.primary.on_centreline_at_nut_B"),
            Interface(name="force on the string holder at the latch", value=F_latch, unit="N", provenance="simulated",
                      source="draw_force hook_N at the latched x, this preset's path"),
        ]

        findings = []
        hx, hz = spring["hump_x"], spring["hump_z"]
        if spring_gap > 0:
            findings.append(
                f"BoltSpring does not reach the bolt: its underside hump is at z {hz:.2f}, x {hx:.2f}, over the tang; the "
                f"tang top there is {bolt_top(hx, tang['height_mm']):.2f} (gap {spring_gap:.2f} mm). A full-height (Ø{od:g}) "
                f"section under the hump would leave {spring_gap_for(od):.2f}; a Ø7 shaft would sit "
                f"{(z_axis(hx) - 0.5 * od + 7.0) - hz:.2f} mm into it. The lead-in lip ({spring['lip_bottom_z']:.2f}) is not "
                "the contact. The spring is hidden in Load, so its free shape says little about intent; CAD/Gabriel")
        if g_over[1] > 0:
            findings.append(
                f"The BoltGuide walls reach {g_over[0]:.2f} to {g_over[1]:.2f} mm above the free string's underside (wall top z "
                f"{guide['wall_top_min']:.2f}..{guide['wall_top_max']:.2f} at |y| {guide['half_width'] - 0.5:.1f}..{guide['half_width']:.1f}; "
                f"string centre z {zs[0]:.2f}..{zs[1]:.2f}, Ø3). The string rides on the guide walls from "
                f"{lift_off if lift_off is not None else float('nan'):.2f} mm after the latch to brace: friction and wear that "
                "no model here carries (BAL-03 has rail friction on the bolt only)")
        off_lo, off_hi = za - zs[1], za - zs[0]
        findings.append(
            f"Where the string bears on the nock (Ø{od:g} axis): at the latch, where BAL-03 puts the peak force, "
            f"{off_lo:.2f} to {off_hi:.2f} mm BELOW the axis (nose-up); "
            + (f"the guide walls lift it from {lift_off:.2f} mm after the latch; it crosses the axis at "
               f"{cross if cross is not None else float('nan'):.2f} mm and sits {min(plateau):.2f} to {max(plateau):.2f} mm "
               f"ABOVE the axis from 7.5 mm to brace (largest {above[1]:.2f}; nose-down, into the trough). " if lifted else "")
            + f"With the walls cut below the string (CAD-1796133406) it stays {-above_cut[1]:.2f} to {-above_cut[0]:.2f} mm "
            "below the axis over the whole stroke (the trough rises 0.174 deg). For BAL-05")
        if ss_drawn < 0.5:
            findings.append(
                f"The string passes {ss_drawn:.2f} mm under the BoltSpring as the nock goes by (walls as drawn; "
                f"{ss_cut:.2f} with the walls cut). A spring brought down onto the tang top "
                f"({bolt_top(hx, tang['height_mm']):.2f}) is in the string's path unless the walls are cut: any spring "
                "change has to clear the string as well as hold the bolt")
        notes = [
            "string path: draw_force's cam tangent points of this preset (string bent at its default kink); the slack "
            "phase after release (BAL-03) is not a straight string and is not checked",
            f"string to shaft end on the CAD's drawn Load pose (string 20 mm shorter than the build): {c_cad:.2f} mm",
            f"tang stress and buckling at F_design {F_DESIGN_N:.0f} N (nut overload, assumed) with the largest string-to-axis "
            f"offset of the stroke, {e_max:.2f} mm; the dynamic peak on the bolt after the slack is taken up is BAL-03/BAL-05's",
            f"string on the tang, walls cut below the string: margin {z_margin_cut:.2f} mm (latch to brace)",
        ]
        if basis_note:
            notes.insert(0, basis_note)
        if strain is not None and strain[0] > GABRIEL_STRAIN_CAP_PCT:
            notes.insert(0, f"energy case at {strain[0]:.3f} % bending strain ({strain[1]:.3f} % with membrane), over "
                            f"Gabriel's {GABRIEL_STRAIN_CAP_PCT} % cap: the efficiencies and the mass comparison carry over, "
                            "the joules belong to this build; the 0.77 % build is STR-13 / STR-03's")

        out = BoltOutput(
            provenance=PROVENANCE.format(
                limb_E=design.limbs_strings.limb_E_label(),
                tested=("No bolt or shot measured" if design.limbs_strings.E_provenance == "measured" else "Nothing measured")), design_file=Path(self.design_file).name,
            interfaces=interfaces, nock=nock, rows=rows, E_shot_basis=e_basis, F_design_N=F_DESIGN_N,
            string_clearance_stroke_min_mm=c_stroke, string_clearance_cad_pose_mm=c_cad, guide_over_string_mm=g_over,
            string_at_nock=at_nock, spring_hump_xz_B=(hx, hz), spring_lip_bottom_z_B=spring["lip_bottom_z"],
            spring_gap_mm=spring_gap, spring_string_clearance_mm=(ss_drawn, ss_cut), E_shot_strain_pct=strain,
            findings=findings, notes=notes,
            tang_end=bolts[0].tang_end_mesh_local() if bolts else None,
            display_pose={
                "rear_face_dx_mm": STRING_R, "axis_z0_mm": guide["bottom_z0"] + 0.5 * od + BOLT_REST_DZ,
                "axis_slope": guide["bottom_slope"], "pitch_deg": math.degrees(math.atan(guide["bottom_slope"])),
                "source": "BOLT-NOCK: the drawn bolt's local origin (tang rear face on the axis) sits STRING_R ahead of "
                          "the payload's bolt origin (the string centre, shot_dynamics bolt_x_B), on the bolt's rest line "
                          "z = BOLT-G floor line + r + 0.053 (the CAD pose, BOLT-VANES D10), pitched with the line. "
                          "At the latch: rear face B (-181.635, 0, 25.5546) as the CAD Load pose."},
            fletch=({**bolts[0].vanes.mesh_local(), "mass_g": bolts[0].vanes.mass_g(),
                     "tip_radius_mm": bolts[0].vanes.tip_radius(), "source": "bolts_v1.json vanes (BOLT-WING option A)"}
                    if bolts and bolts[0].vanes is not None else None),
        )

        mass_err = max(abs(r.mass_gr - r.target_gr) / r.target_gr for r in rows)
        sm_min_cal = min(r.static_margin_cal for r in rows)
        sm_min_pct = min(r.static_margin_pct_L for r in rows)
        checks = [
            _check("bolt_nock_fits_groove", "Nock tang fits the NutV2 groove (worst case per side)", c_pos, 0.0, "mm",
                   c_pos > 0.0, "assumed", nock.fit),
            _check("bolt_tang_clears_groove_floor", "Tang bottom above the groove floor", floor_c, 0.0, "mm",
                   floor_c > 0.0, "assumed", f"tang bottom z {z_lo:.2f}, floor z {floor_z_at(nut, a):.2f} at |y| {a:.2f}"),
            _check("bolt_string_on_tang", "String contact inside the tang's z band, latch to brace", z_margin, 0.0, "mm",
                   z_margin > 0.0, "simulated",
                   f"guide as drawn: string z {min(q.z_band_B[0] for q in at_nock):.2f}..{max(q.z_band_B[1] for q in at_nock):.2f} "
                   f"over the stroke (latch {zs[0]:.2f}..{zs[1]:.2f}), tang {z_lo:.2f}..{z_hi:.2f} at the latch, rising with "
                   f"the trough, less {eb} edge break; latch only {z_margin_latch:.2f}, walls cut {z_margin_cut:.2f}"),
            _check("bolt_string_clears_shaft", "String clears the shaft's rear end, latch to brace", c_stroke, 0.0, "mm",
                   c_stroke > 0.0, "simulated", f"CAD drawn pose {c_cad:.2f} mm (not the build string)"),
            _check("bolt_mass_on_target", "Bolt masses on 154 / 250 / 400 gr (complete, with the vanes)", 100.0 * mass_err, 100.0 * MASS_TOL, "%",
                   mass_err <= MASS_TOL, "assumed", ", ".join(f"{r.id} {r.mass_gr:.1f} gr" for r in rows)),
            _check("bolt_static_margin", f"Static margin >= {MARGIN_MIN_CAL:g} cal and >= {MARGIN_MIN_PCT_L:g} % L "
                   "(Barrowman, weakest bolt)", sm_min_cal, MARGIN_MIN_CAL, "cal",
                   sm_min_cal >= MARGIN_MIN_CAL and sm_min_pct >= MARGIN_MIN_PCT_L, "assumed",
                   "criterion assumed (slender-body rule of thumb, BOLT-WING); margins "
                   + ", ".join(f"{r.id} {r.static_margin_cal:.2f} cal / {r.static_margin_pct_L:.1f} % L "
                               f"(body lift a 5 deg {r.static_margin_body5_cal:.2f} / {r.static_margin_body5_pct_L:.1f} %)"
                               for r in rows)
                   + f"; least % L {sm_min_pct:.1f}. Flight is Gabriel's paper-tune / 10 m group", warn_only=True),
            # TWIN-REVIEW-FIX: bolt_spring_reaches_bolt and bolt_string_clears_guide are no longer checks. Both read the
            # CAD-01 export (11-30): BoltSpring left the CAD on 12-06 (BOLT-G, audited: the BoltHold arm holds the bolt,
            # foot 1.54 N; the 12-14 CAD has BoltHoldArm / BoltHoldSpring and no BoltSpring), and BOLT-G's guide (zone A
            # lid 0.15 mm) gives the string +0.29 mm (audited, docs/ballistics/bolt_guide_g.txt). The numbers stay in
            # the output (spring_gap_mm, guide_over_string_mm, findings) as the old CAD's record.
        ]
        return out, checks


SIM = BoltSim()
