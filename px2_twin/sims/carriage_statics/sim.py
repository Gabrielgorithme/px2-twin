"""Carriage statics plugin: rigid carriage Coulomb friction + slider-crank lever (Frame B)."""

from __future__ import annotations

import math

import numpy as np

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec, LimitsSpec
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


def _carriage_point(design: DesignSpec, sx: float, F: float, xb: float) -> CarriagePoint:
    """Carriage and lever solved with string force F at string x sx (seat = rear pin + carriage.hx)."""
    xR = float(sx - design.carriage.hx)
    r = _solve_point(design, xR, F)
    return CarriagePoint(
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


def overtravel_string_xs(x_full: float, x_end: float, h: float) -> list[float]:
    """String x samples from full draw x_full rearward to x_end, spacing h, x_end always included."""
    out = [float(x_full)]
    k = 1
    while x_full - k * h > x_end + 1e-9:
        out.append(float(x_full - k * h))
        k += 1
    if x_end < x_full - 1e-9:
        out.append(float(x_end))
    return out


def _overtravel(design: DesignSpec, df: DrawForceOutput, x_full: float, xb: float, n_samples: int) -> dict:
    """STR-12: carriage statics from the full-draw string x to the rear stop on draw_force's over-travel."""
    cg = design.carriage
    x_end = float(cg.rear_stop_x_B + cg.hx)
    fields: dict = dict(overtravel_kink_y_B=df.overtravel_kink_y_B, rear_stop_string_x_B=x_end)
    ovp = sorted(df.overtravel_points, key=lambda p: p.string_x_B)
    if x_end >= x_full - 1e-9:
        fields["overtravel_note"] = (f"no over-travel: rear stop {cg.rear_stop_x_B:.3f} + hx {cg.hx:.3f} = "
                                     f"{x_end:.3f} is not behind full draw {x_full:.3f}")
        return dict(fields=fields, pts=[], needed=False)
    if not ovp:
        fields["overtravel_note"] = f"no over-travel in draw_force ({df.overtravel_note or 'empty list'})"
        return dict(fields=fields, pts=[], needed=True)
    oxs = np.array([p.string_x_B for p in ovp], dtype=float)
    ofs = np.array([p.hook_N for p in ovp], dtype=float)
    if x_end < float(oxs.min()) - 1e-9 or float(oxs.max()) < x_full - 1e-9:
        fields["overtravel_note"] = (f"draw_force over-travel covers string x {oxs.min():.3f}..{oxs.max():.3f}, "
                                     f"not {x_end:.3f}..{x_full:.3f}; no carriage over-travel solved")
        return dict(fields=fields, pts=[], needed=True)
    h = (xb - x_full) / (n_samples - 1)
    pts = [_carriage_point(design, sx, float(np.interp(sx, oxs, ofs)), xb)
           for sx in overtravel_string_xs(x_full, x_end, h)]
    rs = pts[-1]
    hp = max(pts, key=lambda p: p.hand_N)
    fields.update(
        overtravel_points=pts,
        overtravel_note=(f"full draw string x {x_full:.3f} to the rear stop {x_end:.3f} (rear pin "
                         f"{cg.rear_stop_x_B:.3f} + hx {cg.hx:.3f}), {len(pts)} samples at {h:.4f} mm, on "
                         f"draw_force overtravel_points: string on the hooks, bent at y "
                         f"{df.overtravel_kink_y_B}; not the `points` curve"),
        rear_stop=rs,
        rear_stop_lever_deg=rs.lever_angle_deg,
        worst_flank_overtravel_MPa=max(max(p.p1_MPa, p.p2_MPa) for p in pts),
        worst_bend_overtravel_MPa=max(max(p.sb1_MPa, p.sb2_MPa) for p in pts),
        worst_hand_overtravel_N=hp.hand_N,
        worst_N_abs_overtravel_N=max(max(abs(p.N1_N), abs(p.N2_N)) for p in pts),
        worst_C_overtravel_N=max(p.C_N for p in pts),
        jam_overtravel=any(p.jam for p in pts if p.F_N > 5.0),
    )
    # limb strain over the same range, from draw_force's over-travel (geometry only, E-free)
    dsel = [p for p in ovp if p.string_x_B >= x_end - 1e-9]
    sb = max(dsel, key=lambda p: p.strain_pct)
    st = [p.strain_total_pct for p in dsel if p.strain_total_pct is not None]
    fields.update(
        overtravel_strain_pct=float(sb.strain_pct),
        overtravel_strain_at_string_x_B=float(sb.string_x_B),
        overtravel_strain_total_pct=float(max(st)) if st else None,
    )
    return dict(fields=fields, pts=pts, needed=True)


def _hook_held(design: DesignSpec, df: DrawForceOutput, sxs: np.ndarray, xb: float,
               pts: list[CarriagePoint]) -> dict:
    """STR-12 rework (audit STR-12.1 finding 1): brace -> full draw with the string on the carriage hooks, at the
    string x samples of `points` (sxs), same solve and same F < 0.5 N rule. From draw_force `hook_points`; when
    draw_force was solved with `points` already on the over-travel's holder (solve_at_string_x with kink_y),
    those are the hook-held curve and `pts` is reused."""
    if df.hook_points:
        hs = sorted(df.hook_points, key=lambda p: p.string_x_B)
        hxs = np.array([p.string_x_B for p in hs], dtype=float)
        hfs = np.array([p.hook_N for p in hs], dtype=float)
        px = [p.string_x_B for p in df.points]
        if float(hxs.min()) > min(px) + 1e-9 or float(hxs.max()) < max(px) - 1e-9:
            # np.interp would hold the edge force over the part draw_force did not solve: no list at all
            return dict(hook_points=[], hook_kink_y_B=None, worst_hand_hook_N=None,
                        hook_note=(f"draw_force hook_points cover string x {hxs.min():.3f}..{hxs.max():.3f}, not "
                                   f"{min(px):.3f}..{max(px):.3f} as `points` ({df.hook_note}); not used"))
        hp = []
        for sx in sxs:
            F = float(np.interp(sx, hxs, hfs))
            if F < 0.5:
                continue
            hp.append(_carriage_point(design, float(sx), F, xb))
        ky = df.hook_kink_y_B
        note = (f"draw_force hook_points (string bent at y {ky}), at the {len(hp)} samples of `points`; "
                f"not the `points` curve (bent at y {df.kink_y_B})")
    elif df.kink_y_B is not None and df.overtravel_kink_y_B is not None and df.kink_y_B == df.overtravel_kink_y_B:
        hp, ky = list(pts), df.kink_y_B
        note = f"draw_force `points` are on the over-travel's holder (y {ky}): hook_points = points"
    else:
        return dict(hook_points=[], hook_kink_y_B=None, worst_hand_hook_N=None,
                    hook_note=f"no hook-held draw from draw_force ({df.hook_note or 'hook_points empty'})")
    return dict(hook_points=hp, hook_kink_y_B=ky, hook_note=note,
                worst_hand_hook_N=max(p.hand_N for p in hp) if hp else None)


def _hand_peak(hk: dict, ov: dict) -> dict:
    """Hand-force peak over the whole travel on ONE holder: hook_points (brace -> full draw) then
    overtravel_points (full draw -> rear stop). Not computed when a part of the travel is missing or the two
    lists are not on the same holder: a max across holders is not a hand force anybody applies."""
    hp, op = hk["hook_points"], ov["pts"]
    ky_h, ky_o = hk["hook_kink_y_B"], ov["fields"].get("overtravel_kink_y_B")
    why = ""
    if not hp:
        why = f"no hook-held draw ({hk['hook_note']})"
    elif ov["needed"] and not op:
        why = f"over-travel not solved ({ov['fields'].get('overtravel_note', '')})"
    elif op and ky_h != ky_o:
        why = f"hook_points bent at y {ky_h}, overtravel_points at y {ky_o}: not one holder"
    if why:
        return dict(hand_peak_whole_travel_N=None, hand_peak_xR_B=None, hand_peak_draw_mm=None, hand_peak_list=None,
                    hand_peak_kink_y_B=None, hand_peak_note="not computed: " + why)
    best = max([(p.hand_N, "hook_points", p) for p in hp] + [(p.hand_N, "overtravel_points", p) for p in op],
               key=lambda t: t[0])
    return dict(hand_peak_whole_travel_N=best[0], hand_peak_xR_B=best[2].xR_B, hand_peak_draw_mm=best[2].draw_mm,
                hand_peak_list=best[1], hand_peak_kink_y_B=ky_h,
                hand_peak_note=(f"brace -> " + ("rear stop" if op else "full draw (no over-travel)")
                                + f", string on the hooks (bent at y {ky_h}); max of hook_points"
                                + (" and overtravel_points" if op else "")))


def _hook_hand_check(sim: str, design: DesignSpec, f: dict) -> list[CheckResult]:
    """STR-12 rework (audit STR-12.1 finding 1): the hand force over the whole cocking travel, string on the
    hooks, next to carriage_hand_force (unchanged, on `points`) with the same limit and rule. No row when the
    whole-travel peak could not be computed on one holder."""
    wh = f.get("hand_peak_whole_travel_N")
    if wh is None:
        return []
    lim = design.limits
    return [
        CheckResult(
            id="carriage_hand_force_hooks",
            sim=sim,
            name="Max lever hand force, brace to rear stop, string on the hooks",
            value=round(wh, 1),
            limit=lim.hand_force_limit_N,
            unit="N",
            margin=round(lim.hand_force_limit_N - wh, 1),
            status="PASS" if wh <= lim.hand_force_limit_N else "FAIL",
            validation_level="simulated",
            fix_id="#30",
            note=(f"Grip radius {design.lever.grip_radius_mm} mm, mu {design.plates_sliders.mu} (both assumed). "
                  f"The cocking curve: string on the carriage hooks bent at y {f['hand_peak_kink_y_B']} (outer face "
                  f"of plates_sliders.plate_y_band, assumed bearing edge) from the brace to the rear stop; peak at "
                  f"rear pin {f['hand_peak_xR_B']:.3f} (draw {f['hand_peak_draw_mm']:.2f} mm, {f['hand_peak_list']})."
                  f" carriage_hand_force reads draw_force `points` (string bent at the CAD Load kink) and is "
                  f"unchanged; this row is the hand force the user applies. Same limit and rule."),
        )
    ]


def _rear_stop_checks(sim: str, design: DesignSpec, ov: dict) -> list[CheckResult]:
    """STR-12: rows next to the existing ones, same limits and status rules, over full draw -> rear stop on the
    hooks. No row when the over-travel could not be solved (a check that cannot be computed must not exist)."""
    f = ov["fields"]
    if not ov["pts"]:
        return []
    lim = design.limits
    rs = f["rear_stop"]
    where = (f"Max over full draw -> rear stop (rear pin {design.carriage.rear_stop_x_B:.3f}, string x "
             f"{f['rear_stop_string_x_B']:.3f}) with the string on the hooks (draw_force overtravel_points, bent at "
             f"y {f['overtravel_kink_y_B']}); at the rear stop F {rs.F_N:.1f} N. Same limit and rule as the row "
             f"without _rear_stop, which covers brace -> full draw on the 'points' curve.")
    wf = f["worst_flank_overtravel_MPa"]
    wb = f["worst_bend_overtravel_MPa"]
    wh = f["worst_hand_overtravel_N"]
    jam = bool(f["jam_overtravel"])
    ss = f["overtravel_strain_pct"]
    # TWIN-CHK item 2: a preset whose fail limit is its full-draw strain target (the Run 2 build presets carry the
    # lock's 0.77 % there) judges the lock at full draw only. Past full draw the row warns above that target and
    # keeps the fail limit it had before TWIN-CHK, the schema's limb_strain_fail_pct default (1.5 %), so a large
    # over-travel strain still FAILs. Every other preset keeps the rule unchanged.
    lock_full_draw = math.isclose(lim.limb_strain_fail_pct, float(lim.limb_strain_target.value), abs_tol=1e-12)
    s_warn = lim.limb_strain_warn_pct
    s_fail = float(LimitsSpec.model_fields["limb_strain_fail_pct"].default) if lock_full_draw \
        else lim.limb_strain_fail_pct
    return [
        CheckResult(
            id="carriage_flank_pressure_rear_stop",
            sim=sim,
            name="Max iglidur flank pressure, full draw to rear stop (concept)",
            value=round(wf, 2),
            limit=lim.w300_static_limit_MPa,
            unit="MPa",
            margin=round(lim.w300_static_limit_MPa - wf, 2),
            status=("FAIL" if wf > lim.w300_static_limit_MPa
                    else ("WARN" if wf > lim.flank_pressure_target_MPa else "PASS")),
            validation_level="simulated",
            fix_id="#1",
            note=f"Target <= {lim.flank_pressure_target_MPa} MPa at mu={design.plates_sliders.mu}. " + where,
        ),
        CheckResult(
            id="carriage_pin_bending_rear_stop",
            sim=sim,
            name="Max dowel bending stress, full draw to rear stop (concept)",
            value=round(wb, 1),
            limit=lim.pin_bending_limit_MPa,
            unit="MPa",
            margin=round(lim.pin_bending_limit_MPa - wb, 1),
            status="PASS" if wb <= lim.pin_bending_limit_MPa else "FAIL",
            validation_level="simulated",
            fix_id="#12",
            note=where,
        ),
        CheckResult(
            id="carriage_hand_force_rear_stop",
            sim=sim,
            name="Max lever hand force, full draw to rear stop",
            value=round(wh, 1),
            limit=lim.hand_force_limit_N,
            unit="N",
            margin=round(lim.hand_force_limit_N - wh, 1),
            status="PASS" if wh <= lim.hand_force_limit_N else "FAIL",
            validation_level="simulated",
            fix_id="#30",
            note=(f"Grip radius {design.lever.grip_radius_mm} mm, mu {design.plates_sliders.mu} (both assumed). "
                  f"Lever angle at the rear stop {rs.lever_angle_deg:.2f} deg. " + where),
        ),
        CheckResult(
            id="carriage_no_jam_rear_stop",
            sim=sim,
            name="Self-locking / jam check, full draw to rear stop",
            value=not jam,
            limit=True,
            status="PASS" if not jam else "FAIL",
            validation_level="simulated",
            fix_id="#1",
            note=where,
        ),
        # SUP 2026-12-01 03:50 (audit STR-09.1 O4): peak limb strain past full draw, same limits and rule as
        # draw_force's draw_strain, whose row is untouched. Emitted here, with the other rear-stop rows, so that
        # draw_force's outputs and checks stay exactly as merged (see docs/strings/baseline.md section 10).
        CheckResult(
            id="draw_strain_rear_stop",
            sim=sim,
            name="Peak limb surface strain, full draw to rear stop",
            value=round(ss, 3),
            limit=s_fail,
            unit="%",
            margin=round(s_fail - ss, 3),
            status="FAIL" if ss > s_fail else ("WARN" if ss > s_warn else "PASS"),
            validation_level="simulated",
            fix_id="#32",
            note=(f"Bending strain, max over draw_force overtravel_points up to the rear stop string x "
                  f"{f['rear_stop_string_x_B']:.3f}, at string x {f['overtravel_strain_at_string_x_B']:.3f}; with "
                  f"the membrane term "
                  + (f"{f['overtravel_strain_total_pct']:.3f} %" if f['overtravel_strain_total_pct'] is not None
                     else "n/a")
                  + f". Solved with the string bent at y {f['overtravel_kink_y_B']} (hook plates, outer face of "
                  f"plates_sliders.plate_y_band) on the string lengths of the CAD Load pose. Geometry only, "
                  f"independent of E."
                  + (f" Warn {s_warn} % / fail {s_fail} %. Warn is the lock's full-draw strain limit "
                     f"(run2/DESIGN_LOCK.md section 2, "
                     f"limb_strain_target {lim.limb_strain_target.value} %), which the lock judges at full draw only "
                     f"(STR-03, STR-08): past full draw this row WARNs above it. Fail is the rear-stop fail limit "
                     f"{s_fail} %, the fail limit this row had before TWIN-CHK (schema default "
                     f"limb_strain_fail_pct), kept so a large over-travel strain still FAILs (TWIN-CHK)."
                     if lock_full_draw else
                     f" Same limits (warn {lim.limb_strain_warn_pct} / fail {lim.limb_strain_fail_pct} %) and rule "
                     f"as draw_strain (draw_force, full draw, unchanged).")),
        ),
    ]


class CarriageStaticsSim(SimModule):
    name = "carriage_statics"
    label = "Carriage Friction Statics & Lever (XZ)"
    plane = "XZ"
    version = "1.2.0"  # STR-12 rework: hook_points (cocking curve), whole-travel hand peak on one holder, row carriage_hand_force_hooks. 1.1.0 STR-12: over-travel to the rear stop on the hooks, rear-stop rows; lever row display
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
        # NB (STR-12, STR-04 line of 01:00): draw_force has no point at the brace; its point nearest the brace
        # is ~2 mm behind it (frozen: string x -40.143, 0.648 N). np.interp holds that edge value forward of
        # it, so the first samples here carry ~0.65 N where the true string force at the brace is 0. Kept
        # as is: the outputs over this range are bit-identical by requirement.
        pts: list[CarriagePoint] = []
        sxs = np.linspace(xb, float(xs.min()), n_samples)
        for sx in sxs:
            F = float(np.interp(sx, xs, fs))
            if F < 0.5:
                continue
            pts.append(_carriage_point(design, float(sx), F, xb))

        # STR-12: full draw -> rear stop, on draw_force's over-travel (string on the hook plates). Same carriage
        # solve, same sample spacing as above, the last sample exactly at the rear stop.
        ov = _overtravel(design, df, float(xs.min()), xb, n_samples)
        # STR-12 rework: brace -> full draw on the hooks (the cocking curve), then the whole-travel hand peak on
        # that one holder. Nothing above reads it.
        hk = _hook_held(design, df, sxs, xb, pts)
        ov["fields"].update(hk)
        ov["fields"].update(_hand_peak(hk, ov))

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
            **ov["fields"],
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
            # STR-12 (request STR-1796117553, display only): the status is set by usable_angle_deg (PASS at or
            # below, else WARN), so limit and margin now show that bound; max_cad_angle_deg is named in the note.
            # The status rule and both preset values are unchanged.
            CheckResult(
                id="lever_full_draw_angle",
                sim=self.name,
                name="Lever opening angle at full draw",
                value=round(full_draw_lever_deg, 1),
                limit=design.lever.usable_angle_deg,
                unit="deg",
                margin=round(design.lever.usable_angle_deg - full_draw_lever_deg, 1),
                status=lever_status,
                validation_level="simulated",
                fix_id="#38/#41",
                note=(f"Limit and margin are the usable CAD angle {design.lever.usable_angle_deg} deg, which sets "
                      f"the status (PASS at or below, WARN above; this row never FAILs). Max CAD angle "
                      f"{design.lever.max_cad_angle_deg} deg (margin "
                      f"{round(design.lever.max_cad_angle_deg - full_draw_lever_deg, 1)}); the rear stop is "
                      f"judged by the core row lever_rear_stop_angle. Lever gets priority, handles adapt."),
            ),
        ]
        checks += _rear_stop_checks(self.name, design, ov)
        checks += _hook_hand_check(self.name, design, ov["fields"])
        return out, checks


SIM = CarriageStaticsSim()
