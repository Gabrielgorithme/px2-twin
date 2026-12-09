"""Stow kinematics plugin: front arc, closer-rod branch, Shapely plate/string sweep."""

from __future__ import annotations

import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from px2_twin.core.frames import c_to_b
from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.sims.stow_kinematics.schema import StowKinematicsOutput, StowSample


def _lever_joint(pivot: tuple[float, float], r: float, L: float, q: tuple[float, float]) -> tuple[tuple[float, float], float]:
    dx = q[0] - pivot[0]
    dz = q[1] - pivot[1]
    d = math.hypot(dx, dz)
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    ex, ez = dx / d, dz / d
    nx, nz = -ez, ex
    c1 = (pivot[0] + a * ex + h * nx, pivot[1] + a * ez + h * nz)
    c2 = (pivot[0] + a * ex - h * nx, pivot[1] + a * ez - h * nz)
    j = c1 if c1[1] < c2[1] else c2
    return j, L + r - d


def _curvature_min_radius(pts: np.ndarray) -> float | None:
    if len(pts) < 5:
        return None
    d1 = np.gradient(pts, axis=0)
    d2 = np.gradient(d1, axis=0)
    num = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    den = (d1[:, 0] ** 2 + d1[:, 1] ** 2) ** 1.5
    valid = (den > 1e-6) & (num > 1e-6)
    if not np.any(valid):
        return None
    radii = den[valid] / num[valid]
    return float(np.min(radii))


class StowKinematicsSim(SimModule):
    name = "stow_kinematics"
    label = "Stow Arc, Closer Branch & Plate Sweep (XZ)"
    plane = "XZ"
    # TWIN-1B 1.1.0: optional run(..., lever_top_profile=) for stow_lever_floor; default output unchanged.
    version = "1.1.0"
    requires = ["draw_force"]
    design_sections = ("carriage", "plates_sliders", "lever", "stow", "limits", "solver")
    OutputModel = StowKinematicsOutput

    def design_cache_slice(self, design_dict: dict) -> dict:
        sliced = {sec: dict(design_dict[sec]) for sec in ("carriage", "plates_sliders", "lever", "stow", "limits")}
        sliced["plates_sliders"].pop("mu", None)
        if sliced["stow"].get("arc_centre_x_B") is None:
            sliced["stow"].pop("arc_centre_x_B", None)  # TWIN-COCK: unset = the rule, same cache key as before
        sv = design_dict.get("solver", {})
        sliced["solver"] = {"stow_steps": sv.get("stow_steps", 360)}
        return sliced

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict,
        lever_top_profile: dict | None = None,
    ) -> tuple[StowKinematicsOutput, list[CheckResult]]:
        """lever_top_profile (TWIN-1B): the stowed lever as drawn, {"points_B": [[x, z_top], ...] with x rising,
        "source": text}: the lever's top z at each x, from its tip (last x) rearward. stow_lever_floor then
        compares the front slot bottom at each sample with the lever top at that sample's x, instead of the
        lever-space rule's flat top (stow.lever_top_z_B up to stow.lever_tip_x_B). Same slot-bottom model, same
        rule (slot bottom >= lever top). None = the rule's box (default, unchanged)."""
        df: DrawForceOutput = upstream["draw_force"]
        cg = design.carriage
        ps = design.plates_sliders
        lv = design.lever
        sw = design.stow

        brace_x = df.brace.x_B
        x_catch = brace_x - cg.hx
        dz = cg.zF - cg.zR
        pitch = math.hypot(cg.dx, dz)
        xt = x_catch + cg.dx if sw.arc_centre_x_B is None else float(sw.arc_centre_x_B)
        arc_c = (xt, cg.zF - sw.Rc_mm)
        # TWIN-COCK: with the curve centre as machined (stow.arc_centre_x_B) ahead of the rule's, the carriage first
        # runs upright along the straight slots from the catch (rear pin x_catch) to the top of the curve (rear pin
        # xt - dx): n_lin samples at the arc's front-pin step, tilt 0, before the arc. Progress = sample / last sample.
        run_mm = (xt - cg.dx) - x_catch if sw.arc_centre_x_B is not None else 0.0
        if run_mm < 0.0:
            raise ValueError(f"stow.arc_centre_x_B {xt:.4f}: the top of the curve is {-run_mm:.4f} mm behind the catch "
                             f"(rear pin {x_catch:.4f}); the hooks could not reach the string upright")

        p0 = Polygon(cad.plate_outer_C).buffer(0)
        if math.hypot(cg.dx - 5.32, dz - 11.0) > 0.3:
            q_poly = unary_union([p0, LineString([(5.32, 11.0), (cg.dx, dz)]).buffer(4.5)])
        else:
            q_poly = p0

        if hasattr(q_poly, "geoms"):
            q_poly = max(q_poly.geoms, key=lambda g: g.area)
        plate_bridge_c = [[round(float(x), 3), round(float(y), 3)] for x, y in q_poly.exterior.coords]

        str_circle = Point(brace_x, cg.zs).buffer(cad.hook_pin_r_mm)
        n_steps = max(30, int(design.solver.stow_steps))
        samples: list[StowSample] = []

        step_mm = sw.Rc_mm * math.radians(sw.arc_deg) / n_steps
        n_lin = int(math.ceil(run_mm / step_mm - 1e-9)) if run_mm > 0.0 else 0
        n_all = n_lin + n_steps
        for k in range(n_all + 1):
            if k < n_lin:  # straight run, upright
                d2x = x_catch + run_mm * k / n_lin
                d1x, d1z = d2x + cg.dx, cg.zF
                th_rad = 0.0
            else:
                i = k - n_lin
                ph = math.radians(sw.arc_deg * i / n_steps)
                d1x = arc_c[0] + sw.Rc_mm * math.sin(ph)
                d1z = arc_c[1] + sw.Rc_mm * math.cos(ph)
                h = d1z - cg.zR
                if abs(h) > pitch:
                    break
                d2x = d1x - math.sqrt(pitch * pitch - h * h)
                th_rad = math.atan2(h, d1x - d2x) - math.atan2(dz, cg.dx)
            closer_b = c_to_b(cg.closer_rod_C, d2x, cg.zR, th_rad)
            seat_b = c_to_b((cg.hx, cg.zs - cg.zR), d2x, cg.zR, th_rad)
            q_pt = c_to_b((cg.qx, cg.qz), d2x, cg.zR, th_rad)
            j_pt, _ = _lever_joint(lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, (float(q_pt[0]), float(q_pt[1])))

            placed = affinity.translate(affinity.rotate(q_poly, math.degrees(th_rad), origin=(0.0, 0.0)), d2x, cg.zR)
            if placed.intersects(str_circle):
                # penetration depth approx from intersection
                clr = -float(placed.intersection(str_circle).area ** 0.5)
            else:
                clr = float(placed.distance(str_circle))

            samples.append(
                StowSample(
                    progress=k / n_all,
                    rear_pin_x_B=float(d2x),
                    rear_pin_z_B=float(cg.zR),
                    tilt_deg=math.degrees(th_rad),
                    front_pin_x_B=float(d1x),
                    front_pin_z_B=float(d1z),
                    closer_rod_x_B=float(closer_b[0]),
                    closer_rod_z_B=float(closer_b[1]),
                    string_seat_x_B=float(seat_b[0]),
                    string_seat_z_B=float(seat_b[1]),
                    lever_joint_B=(float(j_pt[0]), float(j_pt[1])),
                    plate_to_string_clr_mm=clr,
                )
            )

        if not samples:
            raise RuntimeError("stow_kinematics: no valid stow samples")

        last = samples[-1]
        stowed_poly = affinity.translate(
            affinity.rotate(q_poly, last.tilt_deg, origin=(0.0, 0.0)),
            last.rear_pin_x_B,
            cg.zR,
        )
        zone = Polygon([(-400.0, sw.zmax_mm), (brace_x + sw.overshoot_zone_mm, sw.zmax_mm), (brace_x + sw.overshoot_zone_mm, 60.0), (-400.0, 60.0)])
        # Top z within x <= brace_x + overshoot_zone
        x_lim = brace_x + sw.overshoot_zone_mm
        pts_stowed = np.asarray(stowed_poly.exterior.coords, dtype=float)
        in_zone = pts_stowed[pts_stowed[:, 0] <= x_lim]
        stowed_top = float(in_zone[:, 1].max()) if len(in_zone) > 0 else float(stowed_poly.bounds[3])
        stow_zone_clear = not stowed_poly.intersects(zone)

        # Min plate-to-string clearance when |tilt| > 2 deg
        return_cands = [s for s in samples if abs(s.tilt_deg) > 2.0]
        if return_cands:
            min_clr_s = min(return_cands, key=lambda s: s.plate_to_string_clr_mm)
            min_clr = min_clr_s.plate_to_string_clr_mm
            min_clr_at = min_clr_s.progress
        else:
            min_clr = 0.0
            min_clr_at = 0.0

        q_stowed = c_to_b((cg.qx, cg.qz), last.rear_pin_x_B, cg.zR, math.radians(last.tilt_deg))
        _, reach_margin = _lever_joint(
            lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, (float(q_stowed[0]), float(q_stowed[1]))
        )

        # Exact stadium slot widening (CAD agent's rule)
        half_flat = ps.slider_flat_mm / 2.0
        half_across = ps.slider_across_flats_mm / 2.0
        wall_clr = ps.slot_wall_clearance_mm
        exact_r_outer = math.hypot(sw.Rc_mm, half_flat) + half_across + wall_clr
        exact_widening = exact_r_outer - (sw.Rc_mm + ps.slot_width_mm / 2.0)
        sl_overall = ps.slider_flat_mm + ps.slider_across_flats_mm
        legacy_widening = sl_overall * sl_overall / (8.0 * sw.Rc_mm)

        # Closer-rod branch min radius & exact widening
        closer_min_r = None
        closer_max_widen = None
        if cg.has_closer_rod:
            closer_pts = np.array([[s.closer_rod_x_B, s.closer_rod_z_B] for s in samples], dtype=float)
            closer_min_r = _curvature_min_radius(closer_pts)
            if closer_min_r is not None:
                closer_max_widen = math.hypot(closer_min_r, half_flat) - closer_min_r

        # Slot bottom check under stowed lever
        front_min_z = min(s.front_pin_z_B for s in samples)
        under_lever = [s for s in samples if s.front_pin_x_B <= sw.lever_tip_x_B]
        slot_bottom_min_under_lever = (
            min(s.front_pin_z_B - ps.slot_width_mm / 2.0 - 1.5 for s in under_lever)
            if under_lever
            else 999.0
        )

        out = StowKinematicsOutput(
            catch_rear_pin_x_B=float(x_catch),
            front_arc_center_B=(float(arc_c[0]), float(arc_c[1])),
            front_arc_radius_mm=float(sw.Rc_mm),
            front_arc_deg=float(sw.arc_deg),
            stowed_tilt_deg=float(last.tilt_deg),
            stowed_rear_pin_x_B=float(last.rear_pin_x_B),
            rear_pin_travel_past_catch_mm=float(last.rear_pin_x_B - x_catch),
            stowed_front_pin_B=(float(last.front_pin_x_B), float(last.front_pin_z_B)),
            stowed_closer_rod_B=(float(last.closer_rod_x_B), float(last.closer_rod_z_B)),
            stowed_top_z_B=stowed_top,
            min_return_clearance_mm=float(min_clr),
            min_return_clearance_at=float(min_clr_at),
            crank_reach_margin_mm=float(reach_margin),
            front_slot_min_z_B=float(front_min_z),
            slot_bottom_min_z_under_lever_B=float(slot_bottom_min_under_lever),
            exact_front_outer_wall_radius_mm=float(exact_r_outer),
            exact_front_arc_widening_mm=float(exact_widening),
            legacy_sagitta_widening_mm=float(legacy_widening),
            closer_branch_min_radius_mm=closer_min_r,
            closer_branch_max_widening_mm=closer_max_widen,
            plate_local_with_bridge_C=plate_bridge_c,
            samples=samples,
        )

        floor_raw = slot_bottom_min_under_lever  # unrounded, as the margin and status always used it
        floor_limit = sw.lever_top_z_B
        floor_note = (f"CAD note: actual stowed lever reaches x={sw.cad_lever_tip_x_B}, top z={sw.cad_lever_top_z_B}; "
                      f"reshaped in CAD Step 7.")
        if lever_top_profile is not None:
            lp = np.asarray(lever_top_profile["points_B"], dtype=float)
            if lp.ndim != 2 or lp.shape[1] != 2 or len(lp) < 2 or np.any(np.diff(lp[:, 0]) <= 0.0):
                raise ValueError("lever_top_profile points_B: [[x, z], ...] with x strictly rising, >= 2 points")
            best = None
            for s_ in samples:
                if s_.front_pin_x_B > lp[-1, 0]:
                    continue  # ahead of the lever tip
                top = float(np.interp(s_.front_pin_x_B, lp[:, 0], lp[:, 1]))
                bot = s_.front_pin_z_B - ps.slot_width_mm / 2.0 - 1.5
                if best is None or bot - top < best[0]:
                    best = (bot - top, bot, top, s_)
            if best is None:
                floor_raw, floor_limit = 999.0, float(lp[-1, 1])
                floor_note = (f"Lever as drawn (TWIN-1B, {lever_top_profile.get('source', '')}): no front-pin "
                              f"position behind its tip x {lp[-1, 0]:.3f}.")
            else:
                _, bot, top, s_ = best
                floor_raw, floor_limit = bot, round(top, 3)
                floor_note = (f"Lever as drawn (TWIN-1B, {lever_top_profile.get('source', '')}): least slot-bottom "
                              f"to lever-top gap at front pin ({s_.front_pin_x_B:.3f}, {s_.front_pin_z_B:.3f}), "
                              f"progress {s_.progress:.3f}: slot bottom {bot:.3f} vs lever top {top:.3f} at that x. "
                              f"Rule box (lever top {sw.lever_top_z_B} up to x {sw.lever_tip_x_B}): slot bottom "
                              f"{slot_bottom_min_under_lever:.2f}. Slot bottom = pin z - slot/2 - 1.5 mm wall.")
        lim = design.limits
        checks = [
            CheckResult(
                id="stow_top_height",
                sim=self.name,
                name="Stowed carriage top z (strict <= 23.0)",
                value=round(stowed_top, 2),
                limit=sw.zmax_mm,
                unit="mm",
                margin=round(sw.zmax_mm - stowed_top, 2),
                status="PASS" if stow_zone_clear and stowed_top <= sw.zmax_mm else "FAIL",
                validation_level="simulated",
                fix_id="#1",
            ),
            CheckResult(
                id="stow_return_clearance",
                sim=self.name,
                name="Min plate-to-string clearance on return",
                value=round(min_clr, 2),
                limit=0.0,
                unit="mm",
                margin=round(min_clr, 2),
                status="PASS" if min_clr > 0.0 else "FAIL",
                validation_level="simulated",
                fix_id="#1",
            ),
            CheckResult(
                id="stow_crank_margin",
                sim=self.name,
                name="Lever crank margin to dead centre",
                value=round(reach_margin, 2),
                limit=lim.crank_min_reach_margin_mm,
                unit="mm",
                margin=round(reach_margin - lim.crank_min_reach_margin_mm, 2),
                status="PASS" if reach_margin >= lim.crank_min_reach_margin_mm else "FAIL",
                validation_level="simulated",
                fix_id="#1",
            ),
            CheckResult(
                id="stow_lever_floor",
                sim=self.name,
                name="Front slot bottom vs stowed lever tip",
                value=round(floor_raw, 2),
                limit=floor_limit,
                unit="mm",
                margin=round(floor_raw - floor_limit, 2),
                status="PASS" if floor_raw >= floor_limit else "FAIL",
                validation_level="simulated",
                fix_id="#1",
                note=floor_note,
            ),
        ]
        return out, checks


SIM = StowKinematicsSim()
