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
    load_designs,
    read_guide,
    read_nut,
    read_spring,
    slack_at_release,
    string_shaft_clearance,
)
from px2_twin.sims.bolt.schema import BoltOutput, BoltRow, Interface, NockDesign
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import EA_NOMINAL_N, ZETA_NOMINAL, ShotPath, launch
from px2_twin.sims.shot_energy.masses import latest_cad_export, load_mass_model, virtual_mass

PROVENANCE = (
    "bolt and nock dimensions, materials and tolerance bands assumed (BAL-08 design, bolts_v1.json); fit against "
    "geometry read from the CAD (NutV2: snapshot 2026-12-01_asbuilt; BoltGuide and BoltSpring: CAD-01 export meshes); "
    "string position at the latch and cam tangent points simulated (latch_contact, draw_force); launch simulated by "
    "the energy balance of shot_energy (BAL-02 as merged) on assumed masses, string EA, damping and limb E; shaft and "
    "tang strength are hand formulas with assumed constants, given as numbers for BAL-05, not as checks. Nothing measured"
)
FROZEN_PRESET = "frozen_2026_11_29"
F_DESIGN_N = 600.0  # nut overload (NORTH_STAR section 4), assumed as the bolt's design load
FROZEN_E_SHOT_J = 19.501  # shot_energy's own E on the frozen preset's path at the latched x (kink 5.352)
NORTH_STAR_ASSUMED_EFFICIENCY = 0.65
MASS_TOL = 0.02
# CAD's drawn Load pose of the string (STR-11, cad_path.meets_cam_at_B): the CAD string is 20 mm shorter than the
# build's, so this pose is a bound, not the build
CAD_POSE_CAM_POINT = (-66.8367, 14.958)


def _str11_build_energy() -> tuple[float, str]:
    d = json.loads(STR11_METRICS.read_text(encoding="utf-8"))
    p = d["E_sweep"]["35"]["cad_today"]["nut_asbuilt"]["positions"]["latched"]
    return float(p["U_above_brace_J"]), (
        f"STR-11 as merged: build string (CAD path, Lp 184.810) on today's nut, latched x {p['string_x_B']}, E 35 "
        f"(assumed), rigid: {p['U_above_brace_J']:.3f} J above brace, {p['hook_N']:.1f} N on the nut "
        "(docs/strings/cad_string_path_metrics.json E_sweep.35.cad_today.nut_asbuilt.positions.latched; simulated)")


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
    version = "1.0.0"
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
        spring = read_spring(exp)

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
            return guide["bottom_z0"] + guide["bottom_slope"] * x + 0.5 * od

        za = z_axis(x_r)
        z_lo, z_hi = za - 0.5 * tang["height_mm"], za + 0.5 * tang["height_mm"]
        zs = (min(z_l, STRING_Z_CAD_SKETCH), max(z_l, STRING_Z_CAD_SKETCH))
        eb = tang["edge_break_mm"]
        z_margin = min(zs[0] - (z_lo + eb), (z_hi - eb) - zs[1])

        # --- fit in the groove (y)
        g = nut["groove_width"]
        t = tang["thickness_mm"]
        c_nom = 0.5 * (g - t)
        c_min = 0.5 * ((g + tol["groove_width_band_mm"][0]) - (t + tol["tang_thickness_band_mm"][1]))
        c_pos = c_min - max(abs(v) for v in tol["bolt_axis_to_groove_y_band_mm"])
        floor_c = z_lo - floor_z_at(nut, a)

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
        k_eq = equivalent_kink_y(x_r, a, tgt_l, r_c)
        nut_k, nut_k_src = _nut_kink_y()
        slack = slack_at_release(x_r, a, tgt_l, nut_k, r_c)
        slack_sq = slack_at_release(x_r, a, tgt_l, nut_k, 0.0)

        # --- BoltSpring over the bolt
        nose_lo, nose_hi = spring["nose_x"]
        tops = []
        for xn in (nose_lo, nose_hi):
            on_tang = xn < x_r + tang["length_mm"]
            tops.append(z_axis(xn) + (0.5 * tang["height_mm"] if on_tang else 0.5 * od))
        spring_gap = spring["nose_bottom_z"] - max(tops)

        # --- string over the BoltGuide walls
        g_over = (guide["wall_top_min"] - (zs[1] - STRING_R), guide["wall_top_max"] - (zs[0] - STRING_R))

        # --- launch: energy balance (BAL-02)
        mm = load_mass_model(design, cad)
        vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
        path = ShotPath(df, vm)
        s_l = path.s_at_x(x_l)
        e_own = path.energy_above_brace(s_l)
        frozen = getattr(design, "name", None) == FROZEN_PRESET and abs(e_own - FROZEN_E_SHOT_J) < 0.01
        if frozen:
            e_shot, e_basis = _str11_build_energy()
        else:
            e_shot, e_basis = None, ("this preset's own draw_force path: limb energy above brace at the latched x "
                                     f"({e_own:.3f} J); the STR-11 build-string energy belongs to the frozen preset")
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
            e_t = max(abs(za - zs[0]), abs(za - zs[1]))
            A_t = b.t * b.h
            sig_t = F_DESIGN_N / A_t + F_DESIGN_N * e_t / (b.t * b.h ** 2 / 6.0)
            p_t = math.pi ** 2 * b.E_GPa * 1e3 * (b.h * b.t ** 3 / 12.0) / (2.0 * b.lt) ** 2
            tops_b = [z_axis(xn) + (0.5 * b.h if xn < x_r + b.lt else 0.5 * b.od) for xn in (nose_lo, nose_hi)]
            target = [d for d in doc["designs"] if d["id"] == b.id][0]["target_gr"]
            rows.append(BoltRow(
                id=b.id, material=b.material, target_gr=target, length_mm=b.length, mass_g=m, mass_gr=m / GRAIN_G,
                mass_provenance="assumed (design volume x handbook density)",
                com_from_nock_mm=b.com_from_rear(), foc_pct=b.foc_pct(), tip_x_B=x_r + b.length, shaft_free_length_mm=free,
                E_shot_J=E, v_mps=float(r["v_mps"]), v_fps=float(r["v_fps"]), KE_bolt_J=float(r["KE_bolt_J"]),
                efficiency=float(r["efficiency"]), method=str(r["method"]), left_in_bow_J=float(r["E_left_in_bow_J"]),
                T_peak_N=r.get("T_peak_N"), KE_at_65pct_J=ke65, v_at_65pct_mps=math.sqrt(2.0 * ke65 / (m * 1e-3)),
                euler_const_N=euler_pinned(b.E_GPa, b.od, free), euler_linear_N=euler_linear(b.E_GPa, b.od, free),
                F_latch_N=F_latch, tang_stress_MPa=sig_t, tang_buckling_N=p_t, yield_MPa=b.yield_MPa,
                string_shaft_clearance_mm=c_stroke, spring_gap_mm=spring["nose_bottom_z"] - max(tops_b),
            ))

        nock = NockDesign(
            thickness_mm=t, height_mm=tang["height_mm"], length_mm=tang["length_mm"],
            plan_end_radius_mm=tang["plan_end_radius_mm"], centre_y_B=nut["groove_centre_y"], rear_face_x_B=x_r,
            z_band_B=(z_lo, z_hi), kink_y_sharp_B=a, kink_y_equivalent_B=k_eq, nut_kink_y_B=nut_k,
            slack_at_release_mm=slack, slack_at_release_square_end_mm=slack_sq, groove_width_mm=g,
            clearance_per_side_nominal_mm=c_nom, clearance_per_side_min_mm=c_min,
            clearance_per_side_min_with_position_mm=c_pos,
            fit=(f"clearance (sliding) fit: {t:.2f} tang in the {g:.2f} groove, {c_nom:.2f} per side nominal, {c_min:.2f} "
                 f"at the machining bands, {c_pos:.2f} with the bolt axis {max(abs(v) for v in tol['bolt_axis_to_groove_y_band_mm']):.2f} "
                 "off the groove centre. The groove does not guide the bolt: the BoltGuide trough does"),
            floor_clearance_mm=floor_c, string_z_band_B=zs, string_z_margin_mm=z_margin,
            string_offset_below_axis_mm=(za - zs[1], za - zs[0]),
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
            Interface(name="BoltSpring nose bottom z", value=spring["nose_bottom_z"], unit="mm", provenance="CAD",
                      source=spring["source"]),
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
        if spring_gap > 0:
            findings.append(
                f"BoltSpring does not reach the bolt: its nose bottom is at z {spring['nose_bottom_z']:.2f} over x "
                f"{nose_lo:.1f}..{nose_hi:.1f}, over the tang; the bolt top there is {max(tops):.2f} (gap {spring_gap:.2f} mm). "
                f"The top of a Ø7 bolt lying in the same trough would be at {z_axis(nose_hi) - 0.5 * od + 7.0:.2f}: the spring "
                "matches a Ø7 bolt, or is meant to be bent down on assembly; CAD/Gabriel")
        if g_over[1] > 0:
            findings.append(
                f"The BoltGuide walls reach {g_over[0]:.2f} to {g_over[1]:.2f} mm above the string's underside (wall top z "
                f"{guide['wall_top_min']:.2f}..{guide['wall_top_max']:.2f} at |y| {guide['half_width'] - 0.5:.1f}..{guide['half_width']:.1f}; "
                f"string centre z {zs[0]:.2f}..{zs[1]:.2f}, Ø3). The string rides on the guide walls over the whole power "
                "stroke: friction and wear that no model here carries (BAL-03 has rail friction on the bolt only)")
        off_lo, off_hi = za - zs[1], za - zs[0]
        if off_hi > 0:
            findings.append(
                f"The string pushes the nock {off_lo:.2f} to {off_hi:.2f} mm below the bolt axis (axis z {za:.2f}): a nose-up "
                "moment on the bolt during the stroke, for BAL-05")
        notes = [
            "string path: draw_force's cam tangent points of this preset (string bent at its default kink); the slack "
            "phase after release (BAL-03) is not a straight string and is not checked",
            f"string to shaft end on the CAD's drawn Load pose (string 20 mm shorter than the build): {c_cad:.2f} mm",
            f"tang stress and buckling at F_design {F_DESIGN_N:.0f} N (nut overload, assumed); the dynamic peak on the bolt "
            "after the slack is taken up is BAL-03/BAL-05's",
        ]

        out = BoltOutput(
            provenance=PROVENANCE, design_file=Path(self.design_file).name,
            interfaces=interfaces, nock=nock, rows=rows, E_shot_basis=e_basis, F_design_N=F_DESIGN_N,
            string_clearance_stroke_min_mm=c_stroke, string_clearance_cad_pose_mm=c_cad, guide_over_string_mm=g_over,
            findings=findings, notes=notes,
        )

        mass_err = max(abs(r.mass_gr - r.target_gr) / r.target_gr for r in rows)
        checks = [
            _check("bolt_nock_fits_groove", "Nock tang fits the NutV2 groove (worst case per side)", c_pos, 0.0, "mm",
                   c_pos > 0.0, "assumed", nock.fit),
            _check("bolt_tang_clears_groove_floor", "Tang bottom above the groove floor", floor_c, 0.0, "mm",
                   floor_c > 0.0, "assumed", f"tang bottom z {z_lo:.2f}, floor z {floor_z_at(nut, a):.2f} at |y| {a:.2f}"),
            _check("bolt_string_on_tang", "String contact inside the tang's z band", z_margin, 0.0, "mm", z_margin > 0.0,
                   "assumed", f"string z {zs[0]:.2f}..{zs[1]:.2f}, tang {z_lo:.2f}..{z_hi:.2f} less {eb} edge break"),
            _check("bolt_string_clears_shaft", "String clears the shaft's rear end, latch to brace", c_stroke, 0.0, "mm",
                   c_stroke > 0.0, "simulated", f"CAD drawn pose {c_cad:.2f} mm (not the build string)"),
            _check("bolt_mass_on_target", "Bolt masses on 154 / 250 / 400 gr", 100.0 * mass_err, 100.0 * MASS_TOL, "%",
                   mass_err <= MASS_TOL, "assumed", ", ".join(f"{r.id} {r.mass_gr:.1f} gr" for r in rows)),
            _check("bolt_spring_reaches_bolt", "BoltSpring nose on the bolt", spring_gap, 0.0, "mm", spring_gap <= 0.0,
                   "assumed", findings[0] if spring_gap > 0 else "", warn_only=True),
            _check("bolt_string_clears_guide", "String clear of the BoltGuide walls", -g_over[1], 0.0, "mm", g_over[1] <= 0.0,
                   "simulated", "the string rides on the guide walls" if g_over[1] > 0 else "", warn_only=True),
        ]
        return out, checks


SIM = BoltSim()
