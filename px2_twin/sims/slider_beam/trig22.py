"""TRIG-22 additions to slider_beam: path maxima at every point and the rear pin in both planes.

Called at the end of SliderBeamSim.run. It adds output fields and check rows; it changes nothing that existed
(D1, D2, worst_*, beam_flank_peak, beam_dowel_bending, beam_midarm_clash are computed before it and not read here
except for nothing). See docs/carriage/slider_beam.md.
"""

from __future__ import annotations

from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput
from px2_twin.sims.slider_beam.path import ExistingBeamPath
from px2_twin.sims.slider_beam.rear_pin import BOUNDS, RearPinModel
from px2_twin.sims.slider_beam.schema import BeamPathMax, PathPoint, RearPinBound, RearPinResult

REAR_PIN_NOTE = (
    "Rear pin (3x33 Dowel-2, d = plates_sliders.dowel_d_mm) as an Euler-Bernoulli beam along y, both planes. x: "
    "midarm -C*u_x uniform over the CAD midarm bands (2026-12-01_asbuilt.json y_extents), slot friction mu*|N2| on "
    "the slider flanks (shape of the z flank load), reacted only by the carriage plates (the sliders slide in x); "
    "stiff = clamped at the plate inner faces, loose = pinned at the plate outer faces. z: slider_beam's Winkler "
    "model with the CAD midarm bands. sigma = sqrt(Mx^2+Mz^2) c/I. Simulated; E, mu, the fixity bounds and the "
    "pin material are assumed (no dowel material in the CAD). The slider end caps carry x only when the hand "
    "pushes past the stop: rear_pin.sigma_cap_* use the hand at limits.hand_force_limit_N (assumed overshoot)."
)


def _pp(value: float, lst: str, p) -> PathPoint:
    return PathPoint(value=float(value), list=lst, xR_B=p.xR_B, string_x_B=p.string_x_B, draw_mm=p.draw_mm,
                     F_N=p.F_N)


def path_lists(cs: CarriageStaticsOutput) -> dict[str, list[tuple[str, object]]]:
    """The paths, each a list of (carriage_statics list name, point). Empty paths are left out."""
    out = {"points": [("points", p) for p in cs.points],
           "hook_points": [("hook_points", p) for p in cs.hook_points],
           "overtravel_points": [("overtravel_points", p) for p in cs.overtravel_points]}
    if cs.hook_points and cs.overtravel_points:
        out["hooks_to_rear_stop"] = out["hook_points"] + out["overtravel_points"]
    return {k: v for k, v in out.items() if v}


def beam_path_max(design: DesignSpec, cad: CadSnapshot, lists: dict) -> list[BeamPathMax]:
    ev = ExistingBeamPath(design, cad)
    res = []
    for name, pts in lists.items():
        best: dict = {}
        for lst, p in pts:
            r = ev.point(p.C_N, p.u_coupler, p.N1_N, p.N2_N)
            for q in ("worst_flank_peak_MPa", "worst_bend_MPa"):
                if q not in best or r[q] > best[q].value:
                    best[q] = _pp(r[q], lst, p)
        res.append(BeamPathMax(path=name, n_points=len(pts), flank=best["worst_flank_peak_MPa"],
                               bend=best["worst_bend_MPa"]))
    return res


def rear_pin_on_path(design: DesignSpec, model: RearPinModel, pts: list, path: str,
                     cs: CarriageStaticsOutput | None = None) -> RearPinResult:
    """Rear pin D2, both planes, both support bounds, at every point of `pts` [(list name, CarriagePoint)]."""
    mu = design.plates_sliders.mu
    best: dict = {}
    sz = 0.0
    per_pt = []
    for lst, p in pts:
        r = model.point(p.C_N, p.u_coupler, p.N2_N, mu)
        per_pt.append(r)
        sz = max(sz, r["sigma_z_MPa"])
        for b in BOUNDS:
            if b not in best or r[b]["sigma_MPa"] > best[b][0][b]["sigma_MPa"]:
                best[b] = (r, lst, p)
    fd = rs = None
    if path == "hooks_to_rear_stop" and cs is not None and cs.overtravel_points:
        i_fd = next(i for i, (lst, _) in enumerate(pts) if lst == "overtravel_points")
        fd, rs = per_pt[i_fd], per_pt[-1]
    elif path == "points":
        fd = per_pt[-1]
    bounds = []
    for b in BOUNDS:
        r, lst, p = best[b]
        bounds.append(RearPinBound(support=b, sigma_MPa=r[b]["sigma_MPa"], y_mm=r[b]["y"],
                                   at=_pp(r[b]["sigma_MPa"], lst, p), sigma_x_MPa=r[b]["sigma_x_MPa"],
                                   sigma_full_draw_MPa=None if fd is None else fd[b]["sigma_MPa"],
                                   sigma_rear_stop_MPa=None if rs is None else rs[b]["sigma_MPa"]))
    res = RearPinResult(path=path, n_points=len(pts), bounds=bounds, sigma_z_max_MPa=sz,
                        midarm_bands_y=list(model.midarm_bands),
                        plate_band_y=tuple(design.plates_sliders.plate_y_band), note=REAR_PIN_NOTE)
    if rs is not None:
        p = cs.overtravel_points[-1]
        hand_lim = design.limits.hand_force_limit_N
        if p.hand_N > 1e-9 and hand_lim > p.hand_N:
            # the hand torque is linear in C at a fixed pose: the extra pull past the stop, its x part on the caps
            R = (hand_lim - p.hand_N) * p.C_N / p.hand_N * p.u_coupler[0]
            sm, so = {}, {}
            for where, dst in (("mid", sm), ("out", so)):
                r = model.point(p.C_N, p.u_coupler, p.N2_N, mu, extra_x=model.cap_load(R, where))
                for b in BOUNDS:
                    dst[b] = r[b]["sigma_MPa"]
            res = res.model_copy(update=dict(rear_stop_hand_N=p.hand_N, cap_reaction_at_hand_limit_N=R,
                                             sigma_cap_mid_MPa=sm, sigma_cap_out_MPa=so))
    return res


def _where(pp: PathPoint) -> str:
    return (f"at rear pin {pp.xR_B:.3f} (string x {pp.string_x_B:.3f}, draw {pp.draw_mm:.2f} mm, F {pp.F_N:.1f} N, "
            f"{pp.list})")


def _r(v: float | None, n: int = 1):
    return None if v is None else round(v, n)


def extend(sim: str, design: DesignSpec, cad: CadSnapshot, cs: CarriageStaticsOutput) -> tuple[dict, list]:
    """Added output fields and rows (beam_*_path, beam_*_hooks, rear_pin_bending_stiff / _loose)."""
    lim = design.limits
    lists = path_lists(cs)
    pm = beam_path_max(design, cad, lists)
    model = RearPinModel(design)
    rp = (rear_pin_on_path(design, model, lists["hooks_to_rear_stop"], "hooks_to_rear_stop", cs)
          if "hooks_to_rear_stop" in lists else None)
    rpp = rear_pin_on_path(design, model, lists["points"], "points", cs) if "points" in lists else None
    rows: list[CheckResult] = []
    by = {m.path: m for m in pm}
    for path, tag, label in (("points", "path", "every point of carriage_statics `points` (CAD Load kink curve)"),
                             ("hooks_to_rear_stop", "hooks",
                              "every point of the cocking path on the hooks to the rear stop (hook_points + "
                              "overtravel_points)")):
        m = by.get(path)
        if m is None:
            continue
        f, b = m.flank.value, m.bend.value
        rows += [
            CheckResult(
                id=f"beam_flank_peak_{tag}", sim=sim,
                name=f"Peak Winkler flank pressure (D1/D2), max over {path}",
                value=round(f, 2), limit=lim.w300_static_limit_MPa, unit="MPa",
                margin=round(lim.w300_static_limit_MPa - f, 2),
                status=("FAIL" if f > lim.w300_static_limit_MPa
                        else ("WARN" if f > lim.flank_pressure_target_MPa else "PASS")),
                validation_level="simulated", fix_id="#1",
                note=(f"Same model, limit and rule as beam_flank_peak (which evaluates one point, the largest |N| "
                      f"of `points`), evaluated at {label}; max {_where(m.flank)}. Target "
                      f"{lim.flank_pressure_target_MPa} MPa. mu {design.plates_sliders.mu} assumed."),
            ),
            CheckResult(
                id=f"beam_dowel_bending_{tag}", sim=sim,
                name=f"Peak dowel bending stress (Winkler), max over {path}",
                value=round(b, 1), limit=lim.pin_bending_limit_MPa, unit="MPa",
                margin=round(lim.pin_bending_limit_MPa - b, 1),
                status="PASS" if b <= lim.pin_bending_limit_MPa else "FAIL",
                validation_level="simulated", fix_id="#12",
                note=(f"Same model, limit and rule as beam_dowel_bending (z plane only, slot normals), evaluated "
                      f"at {label}; max {_where(m.bend)}. The rear pin's bending from the midarm pull along x is "
                      f"in rear_pin_bending_stiff / _loose."),
            ),
        ]
    if rp is not None:
        p0, p1 = design.plates_sliders.plate_y_band
        for bd in rp.bounds:
            v = bd.sigma_MPa
            txt = (f"clamped at the plate inner faces |y| {p0} (rigid plate, line-to-line bore): lower bound"
                   if bd.support == "stiff" else
                   f"pinned at the plate outer faces |y| {p1}, where the string bears (plate free to yaw): "
                   f"upper bound")
            rows.append(CheckResult(
                id=f"rear_pin_bending_{bd.support}", sim=sim,
                name=f"Rear pin bending, x and z planes, {bd.support} plate support, brace to rear stop",
                value=round(v, 1), limit=lim.pin_bending_limit_MPa, unit="MPa",
                margin=round(lim.pin_bending_limit_MPa - v, 1),
                status="PASS" if v <= lim.pin_bending_limit_MPa else "FAIL",
                validation_level="simulated", fix_id="#12",
                note=(f"Plates {txt}. Max over the cocking path on the hooks {_where(bd.at)}, at y {bd.y_mm:.3f}; "
                      f"x plane alone {bd.sigma_x_MPa:.1f} MPa; full draw {_r(bd.sigma_full_draw_MPa)} MPa, rear "
                      f"stop {_r(bd.sigma_rear_stop_MPa)} MPa. Same limit and rule as beam_dowel_bending; the "
                      f"limit is the twin's and the dowel material is not in the CAD (assumed). " + REAR_PIN_NOTE),
            ))
    return dict(path_max=pm, rear_pin=rp, rear_pin_points=rpp), rows
