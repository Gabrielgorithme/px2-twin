"""Carriage statics plugin: rigid carriage Coulomb friction + slider-crank lever (Frame B)."""

from __future__ import annotations

import math

import numpy as np

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.carriage_statics.schema import CarriagePoint, CarriageStaticsOutput
from px2_twin.sims.draw_force.schema import DrawForceOutput


def _lever_joint(pivot: np.ndarray, r: float, L: float, q: np.ndarray) -> tuple[np.ndarray, float, float]:
    dv = q - pivot
    d = float(np.linalg.norm(dv))
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    e = dv / d
    n = np.array([-e[1], e[0]])
    c1 = pivot + a * e + h * n
    c2 = pivot + a * e - h * n
    # Branch below slot line (smallest Z)
    j = c1 if c1[1] < c2[1] else c2
    return j, d, L + r - d


def _solve_point(design: DesignSpec, xR: float, F: float) -> dict:
    cg = design.carriage
    ps = design.plates_sliders
    lv = design.lever

    R = np.array([xR, cg.zR], dtype=float)
    Fp = np.array([xR + cg.dx, cg.zF], dtype=float)
    Q = np.array([xR + cg.qx, cg.zR + cg.qz], dtype=float)
    P = np.array(lv.pivot_B, dtype=float)

    J, _, _ = _lever_joint(P, lv.crank_radius_mm, lv.midarm_length_mm, Q)
    u = (Q - J) / np.linalg.norm(Q - J)

    C = 0.0
    N1 = 0.0
    N2 = 0.0
    conv = False
    s1 = 1.0
    s2 = 1.0

    if F > 0.01:
        mu = ps.mu
        hw = ps.slot_width_mm / 2.0
        cr = lambda p, f: (p[0] - R[0]) * f[1] - (p[1] - R[1]) * f[0]
        rhs = np.array([-F, 0.0, -cr(np.array([xR + cg.hx, cg.zs]), (F, 0.0))], dtype=float)
        for _ in range(20):
            c1 = np.array([Fp[0], Fp[1] - s1 * hw])
            c2 = np.array([R[0], R[1] - s2 * hw])
            A = np.array(
                [
                    [-u[0], mu * s1, mu * s2],
                    [-u[1], 1.0, 1.0],
                    [cr(Q, (-u[0], -u[1])), cr(c1, (mu * s1, 1.0)), cr(c2, (mu * s2, 1.0))],
                ],
                dtype=float,
            )
            det = float(np.linalg.det(A))
            if abs(det) < 1e-12:
                break
            C, N1, N2 = np.linalg.solve(A, rhs)
            n1 = math.copysign(1.0, N1) if N1 != 0.0 else 1.0
            n2 = math.copysign(1.0, N2) if N2 != 0.0 else 1.0
            if n1 == s1 and n2 == s2:
                conv = True
                break
            s1, s2 = n1, n2
    else:
        conv = True

    tau = abs((J[0] - P[0]) * (C * u[1]) - (J[1] - P[1]) * (C * u[0]))
    hand = tau / lv.grip_radius_mm
    area = 2.0 * ps.slider_flat_mm * ps.t_out_mm + 2.0 * ps.slider_flat_mm * ps.t_mid_mm
    p1 = ps.K_uneven * abs(N1) / area
    p2 = ps.K_uneven * abs(N2) / area
    sb1 = 8.0 * abs(N1) * ps.pin_bending_a_mm / (math.pi * ps.dowel_d_mm**3)
    sb2 = 8.0 * abs(N2) * ps.pin_bending_a_mm / (math.pi * ps.dowel_d_mm**3)
    jam = (not conv) or C < -1e-6 or max(abs(N1), abs(N2)) > 40.0 * max(F, 1.0)

    # Lever angle from the slot line (+X direction, measured downward positive = opening angle)
    # Using triangle law / atan2 from slot line (zR = 6.0):
    lever_ang = abs(math.degrees(math.atan2(J[1] - P[1], J[0] - P[0])))

    return dict(
        area=area,
        C=float(C),
        N1=float(N1),
        N2=float(N2),
        hand=float(hand),
        p1=float(p1),
        p2=float(p2),
        sb1=float(sb1),
        sb2=float(sb2),
        J=(float(J[0]), float(J[1])),
        lever_deg=float(lever_ang),
        u=(float(u[0]), float(u[1])),
        jam=bool(jam),
    )


class CarriageStaticsSim(SimModule):
    name = "carriage_statics"
    label = "Carriage Friction Statics & Lever (XZ)"
    plane = "XZ"
    version = "1.0.0"
    requires = ["draw_force"]
    design_sections = ("carriage", "plates_sliders", "lever", "limits", "solver")
    OutputModel = CarriageStaticsOutput

    def design_cache_slice(self, design_dict: dict) -> dict:
        sv = design_dict.get("solver", {})
        return {
            "carriage": design_dict["carriage"],
            "plates_sliders": design_dict["plates_sliders"],
            "lever": design_dict["lever"],
            "limits": design_dict["limits"],
            "solver": {"carriage_samples": sv.get("carriage_samples", 300)},
        }

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict,
    ) -> tuple[CarriageStaticsOutput, list[CheckResult]]:
        df: DrawForceOutput = upstream["draw_force"]
        xs = np.array([p.string_x_B for p in df.points], dtype=float)
        fs = np.array([p.hook_N for p in df.points], dtype=float)
        order = np.argsort(xs)
        xs = xs[order]
        fs = fs[order]
        xb = df.brace.x_B

        n_samples = max(20, int(design.solver.carriage_samples))
        pts: list[CarriagePoint] = []
        for sx in np.linspace(xb, float(xs.min()), n_samples):
            F = float(np.interp(sx, xs, fs))
            if F < 0.5:
                continue
            xR = float(sx - design.carriage.hx)
            r = _solve_point(design, xR, F)
            pts.append(
                CarriagePoint(
                    draw_mm=float(xb - sx),
                    string_x_B=float(sx),
                    xR_B=xR,
                    F_N=F,
                    C_N=r["C"],
                    N1_N=r["N1"],
                    N2_N=r["N2"],
                    hand_N=r["hand"],
                    p1_MPa=r["p1"],
                    p2_MPa=r["p2"],
                    sb1_MPa=r["sb1"],
                    sb2_MPa=r["sb2"],
                    lever_joint_B=r["J"],
                    lever_angle_deg=r["lever_deg"],
                    u_coupler=r["u"],
                    jam=r["jam"],
                )
            )

        area = 2.0 * design.plates_sliders.slider_flat_mm * (
            design.plates_sliders.t_out_mm + design.plates_sliders.t_mid_mm
        )
        worst_p_pt = max(pts, key=lambda p: max(p.p1_MPa, p.p2_MPa))
        worst_flank = max(worst_p_pt.p1_MPa, worst_p_pt.p2_MPa)
        worst_bend = max(max(p.sb1_MPa, p.sb2_MPa) for p in pts)
        worst_hand = max(p.hand_N for p in pts)
        worst_n = max(max(abs(p.N1_N), abs(p.N2_N)) for p in pts)
        worst_c = max(p.C_N for p in pts)
        full_draw_lever_deg = pts[-1].lever_angle_deg
        jam_any = any(p.jam for p in pts if p.F_N > 5.0)

        out = CarriageStaticsOutput(
            flank_area_per_pin_mm2=float(area),
            points=pts,
            worst_flank_MPa=float(worst_flank),
            worst_flank_at_draw_mm=float(worst_p_pt.draw_mm),
            worst_bend_MPa=float(worst_bend),
            worst_hand_N=float(worst_hand),
            worst_N_abs_N=float(worst_n),
            worst_C_N=float(worst_c),
            full_draw_lever_deg=float(full_draw_lever_deg),
            jam_detected=bool(jam_any),
        )

        lim = design.limits
        flank_status = (
            "FAIL"
            if worst_flank > lim.w300_static_limit_MPa
            else ("WARN" if worst_flank > lim.flank_pressure_target_MPa else "PASS")
        )
        lever_status = (
            "PASS"
            if full_draw_lever_deg <= design.lever.usable_angle_deg
            else "WARN"
        )
        checks = [
            CheckResult(
                id="carriage_flank_pressure",
                sim=self.name,
                name="Max iglidur flank pressure (concept)",
                value=round(worst_flank, 2),
                limit=lim.w300_static_limit_MPa,
                unit="MPa",
                margin=round(lim.w300_static_limit_MPa - worst_flank, 2),
                status=flank_status,
                validation_level="simulated",
                fix_id="#1",
                note=f"Target <= {lim.flank_pressure_target_MPa} MPa at mu={design.plates_sliders.mu}.",
            ),
            CheckResult(
                id="carriage_pin_bending",
                sim=self.name,
                name="Max dowel bending stress (concept)",
                value=round(worst_bend, 1),
                limit=lim.pin_bending_limit_MPa,
                unit="MPa",
                margin=round(lim.pin_bending_limit_MPa - worst_bend, 1),
                status="PASS" if worst_bend <= lim.pin_bending_limit_MPa else "FAIL",
                validation_level="simulated",
                fix_id="#12",
            ),
            CheckResult(
                id="carriage_hand_force",
                sim=self.name,
                name="Max lever hand force",
                value=round(worst_hand, 1),
                limit=lim.hand_force_limit_N,
                unit="N",
                margin=round(lim.hand_force_limit_N - worst_hand, 1),
                status="PASS" if worst_hand <= lim.hand_force_limit_N else "FAIL",
                validation_level="simulated",
                fix_id="#30",
            ),
            CheckResult(
                id="carriage_no_jam",
                sim=self.name,
                name="Self-locking / jam check",
                value=not jam_any,
                limit=True,
                status="PASS" if not jam_any else "FAIL",
                validation_level="simulated",
                fix_id="#1",
            ),
            CheckResult(
                id="lever_full_draw_angle",
                sim=self.name,
                name="Lever opening angle at full draw",
                value=round(full_draw_lever_deg, 1),
                limit=design.lever.max_cad_angle_deg,
                unit="deg",
                margin=round(design.lever.max_cad_angle_deg - full_draw_lever_deg, 1),
                status=lever_status,
                validation_level="simulated",
                fix_id="#38/#41",
                note=f"Usable CAD {design.lever.usable_angle_deg} deg, max {design.lever.max_cad_angle_deg} deg; lever gets priority, handles adapt.",
            ),
        ]
        return out, checks


SIM = CarriageStaticsSim()
