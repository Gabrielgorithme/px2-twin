"""SLIDE-CHK: flank pressure of each of the 8 iglidur W300 sliders at every carriage_statics point, on the drawn pins.

Why: carriage_statics gives one uniform pressure per pin (x1.1 uneven) and slider_beam gives per-slider values at one
pose only, on the preset's single 3.0 dowel. CAD-C drew the rear pin as a 5x33 dowel in a 6.2 slot with new W300
sliders (bore 5.0, across flats 6.1, flat 3.0): data/cad_snapshots/2026-12-03_CAD-C_carriage_pin.json. A stiffer pin
spreads the midarm and plate loads over the sliders differently, so the rear sliders are solved on the drawn pin.

Model (z plane, per pin; the method of slider_beam and of Gabriel's bench page docs/reference/
PX2_Slider_and_Lever_Bench.html): the dowel is an Euler-Bernoulli beam along y on a Winkler foundation at each
slider's flank (the flat of the slider bearing on its slot wall, flat length x plate thickness). Foundation modulus
k = E_slider * flat / wall, wall = (across flats - bore) / 2; the line pressure under the flank is p(y) = E_slider *
w(y) / wall. Loads (carriage_statics' sign convention, N = slot normal on the carriage, +z):
  front pin D1: -N1 split over the two carriage plate bands;
  rear pin D2:  fm = -C*u_z over the CAD midarm bands, fp = -N2 - fm over the two carriage plate bands.
The model is linear: two unit solves per pin, combined per point. The foundation is integrated exactly over each
flank (trapezoid weights at the flank edges), so the sum of the slider net loads equals the applied load.

Per slider: load_N = integral |p| * flat dy over its flank; net_N the signed integral (+ = the slider bears on the
upper slot wall); p_mean_MPa = load_N / (flat * flank width); p_peak_MPa = max |p|; pv = p_mean * v.

Inputs: carriage_statics `points`, `hook_points`, `overtravel_points` (C, u, N1, N2: simulated on assumed mu and
string forces), the preset's plates_sliders (front pin, flanks, E), the build's rear-pin override (CAD-C, from CAD)
and the CAD midarm bands (rear_pin.CAD_MIDARM_BANDS). Left out, as in slider_beam and the bench page: slot clearance
and slider rocking (they push load to a flank edge), plate and slot-wall flex, left/right imbalance, dynamic loads.

pv: the cocking speed is not modelled anywhere in the twin (the cycle's draw coordinate is the rear-pin x, not time).
pv is given at an assumed hand speed (ASSUMED_SPEED_MPS) against igus' dry pv limit for W300, which igus states for
continuous running; a cocking stroke is one short stroke per shot.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.linalg import solveh_banded

from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput
from px2_twin.sims.slider_beam.rear_pin import CAD_MIDARM_BANDS, BeamSystem, _grid, band_load
from px2_twin.sims.slider_beam.schema import (
    PerSliderCross,
    PerSliderPath,
    PerSliderResult,
    SliderSeries,
)

# igus, iglidur W300 material data (https://www.igus.eu/info/plain-bearings-w300-material-data; product data sheet
# iglidur_W300_product_data_sheet2013.pdf): max. pv value, dry 0.23 MPa m/s; max. recommended surface pressure
# 60 MPa at +20 degC (the preset's limits.w300_static_limit_MPa); max. surface speed, linear: 4 m/s permanent.
W300_PV_LIMIT_MPA_MPS = 0.23
W300_PV_SOURCE = ("igus iglidur W300 material data: max. pv value, dry, 0.23 MPa m/s (continuous running); "
                  "max. recommended surface pressure 60 MPa at +20 degC; linear surface speed 4 m/s permanent")
# Assumed: the rear pin travels about 147 mm from the catch (B -36.5) to the rear stop (B -183.5) in about 1.5 s of
# hand cocking. Not modelled, not measured.
ASSUMED_SPEED_MPS = 0.1
SPEED_NOTE = ("assumed: no sim models the cocking speed (the cycle's draw coordinate is the rear-pin x, not time); "
              "0.1 m/s = about 147 mm of rear-pin travel, catch to rear stop, in about 1.5 s by hand. pv scales "
              "linearly with the speed")

SOURCE = "slider_beam per_slider (Winkler per pin, drawn pins)"

# (slider key, CAD part) per pin, -y to +y; the flank bands come from the preset (rear_pin.flank_bands order differs)
PARTS = {
    "D1": (("slider_2x2_neg", "2x2 Oblong Slider (-Y), Default, front pin"),
           ("slider_2x1_neg", "2x1 Oblong Slider (-Y), front pin"),
           ("slider_2x1_pos", "2x1 Oblong Slider (+Y), front pin"),
           ("slider_2x2_pos", "2x2 Oblong Slider (+Y), Default, front pin")),
    "D2": (("slider_2x2_neg", "2x2 Oblong Slider (-Y), rear pin"),
           ("slider_4.3x0_neg", "4.3x0 Oblong Slider (-Y), rear pin"),
           ("slider_4.3x0_pos", "4.3x0 Oblong Slider (+Y), rear pin"),
           ("slider_2x2_pos", "2x2 Oblong Slider (+Y), rear pin")),
}
PIN = {"D1": "front_pin", "D2": "rear_pin"}


def flanks(design: DesignSpec) -> list[tuple[float, float]]:
    """Slider flanks along y, -y to +y: 2x2 (OutPlate), mid (MidPlate), mid, 2x2. Same bands as slider_beam."""
    ps = design.plates_sliders
    mid_in = ps.mid_outer_y_mm - ps.t_mid_mm
    out_out = ps.out_inner_y_mm + ps.t_out_mm
    return [(-out_out, -ps.out_inner_y_mm), (-ps.mid_outer_y_mm, -mid_in), (mid_in, ps.mid_outer_y_mm),
            (ps.out_inner_y_mm, out_out)]


class PinFlankModel:
    """One pin: unit solves for the plate load and (rear pin) the midarm load; per-slider values for many points."""

    def __init__(self, design: DesignSpec, midarm_bands: tuple[tuple[float, float], ...] | None):
        ps = design.plates_sliders
        self.design = design
        g = self.g = _grid(design, float(design.solver.beam_dy_mm))
        self.d = ps.dowel_d_mm
        self.flat = ps.slider_flat_mm
        self.wall = (ps.slider_across_flats_mm - ps.slider_bore_mm) / 2.0
        self.k = ps.E_slider_MPa * ps.slider_flat_mm / self.wall
        self.bands = flanks(design)
        y, h = g.y, g.h
        kn = np.zeros(len(y))
        self.cols, self.wts = [], []
        for a, b in self.bands:
            trib = np.clip(np.minimum(y + h / 2, b) - np.maximum(y - h / 2, a), 0.0, None)
            kn += self.k * trib
            c = np.nonzero((y >= a - 1e-9) & (y <= b + 1e-9))[0]
            self.cols.append(c)
            self.wts.append(trib[c])  # trapezoid weights over the flank (dy, dy/2 at the edges)
        sys_ = BeamSystem(g, kn, [], [])
        p0, p1 = ps.plate_y_band
        plate = band_load(y, [(-p1, -p0, 0.5), (p0, p1, 0.5)])
        self.units = [sys_.solve(plate)["w"] * ps.E_slider_MPa / self.wall]  # line pressure per unit total load
        self.midarm_bands = midarm_bands
        if midarm_bands:
            span = sum(b - a for a, b in midarm_bands)
            mid = band_load(y, [(a, b, (b - a) / span) for a, b in midarm_bands])
            self.units.insert(0, sys_.solve(mid)["w"] * ps.E_slider_MPa / self.wall)

    def evaluate(self, coef: np.ndarray) -> dict[str, np.ndarray]:
        """coef (P, n_units): plate load (front) or (midarm fm, plate fp) (rear) per point. Returns per-slider arrays
        (P, 4): load_N, net_N, p_mean_MPa, p_peak_MPa."""
        U = np.stack(self.units)  # (K, n)
        out = {k: [] for k in ("load_N", "net_N", "p_mean_MPa", "p_peak_MPa")}
        for (a, b), c, wt in zip(self.bands, self.cols, self.wts):
            p = coef @ U[:, c]  # (P, nc) signed line pressure under the flank, MPa
            load = np.abs(p) @ wt * self.flat
            out["load_N"].append(load)
            out["net_N"].append(p @ wt * self.flat)
            out["p_mean_MPa"].append(load / (self.flat * (b - a)))
            out["p_peak_MPa"].append(np.max(np.abs(p), axis=1))
        return {k: np.stack(v, axis=1) for k, v in out.items()}


def coefficients(pts: list) -> tuple[np.ndarray, np.ndarray]:
    """carriage_statics points -> (front pin coef (P, 1), rear pin coef (P, 2) = (fm, fp))."""
    C = np.array([p.C_N for p in pts])
    uz = np.array([p.u_coupler[1] for p in pts])
    N1 = np.array([p.N1_N for p in pts])
    N2 = np.array([p.N2_N for p in pts])
    fm = -C * uz
    return (-N1)[:, None], np.column_stack([fm, -N2 - fm])


class PerSliderModel:
    def __init__(self, design: DesignSpec, rear_design: DesignSpec):
        self.front = PinFlankModel(design, None)
        self.rear = PinFlankModel(rear_design, CAD_MIDARM_BANDS)

    def evaluate(self, pts: list) -> dict[str, dict[str, np.ndarray]]:
        a1, a2 = coefficients(pts)
        return {"D1": self.front.evaluate(a1), "D2": self.rear.evaluate(a2)}


def _r(a: np.ndarray, n: int = 4) -> list[float]:
    return [round(float(v), n) for v in a]


def _path(model: PerSliderModel, name: str, pts: list, speed: float) -> PerSliderPath:
    ev = model.evaluate(pts)
    series = []
    for pin, m in (("D1", model.front), ("D2", model.rear)):
        r = ev[pin]
        for j, ((key, part), band) in enumerate(zip(PARTS[pin], m.bands)):
            pk, pm = r["p_peak_MPa"][:, j], r["p_mean_MPa"][:, j]
            i = int(np.argmax(pk))
            series.append(SliderSeries(
                id=f"{pin}_{key}", on_pin=PIN[pin], cad_part=part, y_range_B=band, dowel_d_mm=m.d,
                load_N=_r(r["load_N"][:, j], 3), net_N=_r(r["net_N"][:, j], 3), p_mean_MPa=_r(pm),
                p_peak_MPa=_r(pk), p_peak_max_MPa=float(pk[i]), p_peak_max_draw_mm=float(pts[i].draw_mm),
                pv_max_MPa_mps=float(np.max(pm)) * speed))
    return PerSliderPath(path=name, n_points=len(pts), xR_B=[float(p.xR_B) for p in pts],
                         draw_mm=_r(np.array([p.draw_mm for p in pts])), F_N=_r(np.array([p.F_N for p in pts]), 3),
                         sliders=series)


# ---------------------------------------------------------------------------------------------------------------
# Gabriel's bench page engine, beam(): a line-for-line port (docs/reference/PX2_Slider_and_Lever_Bench.html, the
# script from line ~190) for the cross-check. Its own discretisation: dy 0.1 over the bore span, foundation k*h at every
# flank node (halved at the two ends of the grid only), loads lumped evenly over the nodes of each band, flank load
# by a rectangle rule that skips a flank's first node, peak = max |q| / flat. Checked against the page's JavaScript
# run in a browser: docs/carriage/SLIDE-CHK/bench_js_fulldraw.json (test_per_slider.py).
# ---------------------------------------------------------------------------------------------------------------
def bench_beam(d: float, across: float, flat: float, slider_E: float, dowel_E: float,
               sl: list[dict], loads: list[tuple[float, float, float]], dy: float = 0.1) -> list[dict]:
    """sl: [{'n', 'bore': (a, b), 'fl': (a, b)}]; loads: [(a, b, total)]. Returns [{'n', 'load', 'pMean', 'pPeak'}]."""
    y0 = min(s["bore"][0] for s in sl)
    y1 = max(s["bore"][1] for s in sl)
    n = int(round((y1 - y0) / dy)) + 1
    I = math.pi * d**4 / 64.0
    EI = dowel_E * I
    tw = (across - d) / 2.0
    kf = slider_E * flat / tw
    h = dy
    y = y0 + np.arange(n) * dy
    kn = np.zeros(n)
    for s in sl:
        kn[(y >= s["fl"][0] - 1e-9) & (y <= s["fl"][1] + 1e-9)] += kf * h
    kn[0] *= 0.5
    kn[-1] *= 0.5
    N = 2 * n
    ab = np.zeros((4, N))
    ke = (EI / h**3) * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h],
                                 [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
    e = np.arange(n - 1)
    for r in range(4):
        for c in range(r, 4):
            ab[3 + r - c, 2 * e + c] += ke[r, c]
    ab[3, 0::2] += kn + 1e-9
    fv = np.zeros(N)
    for a, b, tot in loads:
        m = np.nonzero((y >= a - 1e-9) & (y <= b + 1e-9))[0]
        if len(m):
            fv[2 * m] += tot / len(m)
    w = solveh_banded(ab, fv, lower=False)[0::2]
    q = kn / h * w
    out = []
    for s in sl:
        fa, fb = s["fl"]
        load, qpk = 0.0, 0.0
        for i in range(n):
            if fa - 1e-9 <= y[i] <= fb + 1e-9:
                load += abs(q[i]) * (h if (i and y[i - 1] >= fa - 1e-9) else 0.0)
                qpk = max(qpk, abs(q[i]))
        out.append({"n": s["n"], "load": load, "pMean": load / (flat * (fb - fa)), "pPeak": qpk / flat})
    return out


def bench_inputs(design: DesignSpec, rear_design: DesignSpec, p) -> dict:
    """The bench engine's beam inputs for both pins at carriage point p, on the twin's geometry (the same inputs
    as the twin's model): flanks and plate bands of the preset, the rear pin of the build, the CAD midarm bands."""
    out = {}
    for pin, dsg, mids in (("D1", design, None), ("D2", rear_design, CAD_MIDARM_BANDS)):
        ps = dsg.plates_sliders
        bands = flanks(dsg)
        bores = [(-ps.out_bore_outer_y_mm, -ps.out_inner_y_mm), (-ps.mid_outer_y_mm, -ps.mid_bore_inner_y_mm),
                 (ps.mid_bore_inner_y_mm, ps.mid_outer_y_mm), (ps.out_inner_y_mm, ps.out_bore_outer_y_mm)]
        sl = [{"n": f"{pin}_{k}", "bore": list(bo), "fl": list(fl)}
              for (k, _), bo, fl in zip(PARTS[pin], bores, bands)]
        p0, p1 = ps.plate_y_band
        if mids is None:
            loads = [(-p1, -p0, -p.N1_N / 2.0), (p0, p1, -p.N1_N / 2.0)]
        else:
            fm = -p.C_N * p.u_coupler[1]
            fp = -p.N2_N - fm
            loads = [(a, b, fm / 2.0) for a, b in mids] + [(-p1, -p0, fp / 2.0), (p0, p1, fp / 2.0)]
        out[pin] = dict(d=ps.dowel_d_mm, across=ps.slider_across_flats_mm, flat=ps.slider_flat_mm,
                        slider_E=ps.E_slider_MPa, dowel_E=ps.dowel_E_MPa, sl=sl, loads=[list(t) for t in loads])
    return out


def _pct(a: float, b: float) -> float | None:
    return None if abs(b) < 1e-12 else round(100.0 * (a - b) / b, 3)


def cross_check(design: DesignSpec, rear_design: DesignSpec, model: PerSliderModel, cs: CarriageStaticsOutput,
                sb_flanks: dict[str, list], sb_draw: float) -> tuple[str, list[PerSliderCross]]:
    """Twin (drawn pins) vs the bench page's engine on the same inputs vs slider_beam's own D1/D2 (preset 3.0 dowel
    on both pins, preset midarm bands), at the pose slider_beam evaluates. Also the twin's model on slider_beam's
    geometry, which separates the method difference from the geometry difference."""
    p = min(cs.points, key=lambda q: abs(q.draw_mm - sb_draw))
    where = (f"draw {p.draw_mm:.3f} mm (rear pin {p.xR_B:.3f}, F {p.F_N:.1f} N, carriage_statics `points`"
             + (", full draw" if p is cs.points[-1] else "") + "), slider_beam's evaluated pose")
    tw = model.evaluate([p])
    sbm = PerSliderModel(design, design)
    sbm.rear = PinFlankModel(design, _sb_midarm_bands(design))
    tw_sb = sbm.evaluate([p])
    bi = bench_inputs(design, rear_design, p)
    rows = []
    for pin in ("D1", "D2"):
        bench = bench_beam(**bi[pin])
        for j, (key, part) in enumerate(PARTS[pin]):
            t_pk, t_pm = float(tw[pin]["p_peak_MPa"][0, j]), float(tw[pin]["p_mean_MPa"][0, j])
            b = bench[j]
            s = sb_flanks[pin][j]
            rows.append(PerSliderCross(
                id=f"{pin}_{key}", on_pin=PIN[pin], cad_part=part,
                twin_p_peak_MPa=t_pk, twin_p_mean_MPa=t_pm,
                bench_p_peak_MPa=b["pPeak"], bench_p_mean_MPa=b["pMean"],
                bench_diff_peak_pct=_pct(t_pk, b["pPeak"]), bench_diff_mean_pct=_pct(t_pm, b["pMean"]),
                slider_beam_p_peak_MPa=float(s.p_peak_MPa), slider_beam_p_mean_MPa=float(s.p_mean_MPa),
                slider_beam_diff_peak_pct=_pct(t_pk, float(s.p_peak_MPa)),
                slider_beam_diff_mean_pct=_pct(t_pm, float(s.p_mean_MPa)),
                twin_on_slider_beam_geometry_p_peak_MPa=float(tw_sb[pin]["p_peak_MPa"][0, j]),
                twin_on_slider_beam_geometry_p_mean_MPa=float(tw_sb[pin]["p_mean_MPa"][0, j])))
    return where, rows


def _sb_midarm_bands(design: DesignSpec) -> tuple[tuple[float, float], ...]:
    """slider_beam's D2 midarm bands (from the preset: +-(gap half .. gap half + t_midarm))."""
    ps = design.plates_sliders
    a, b = ps.midarm_gap_half_mm, ps.midarm_gap_half_mm + ps.t_midarm_mm
    return ((-b, -a), (a, b))


def per_slider(design: DesignSpec, cad: CadSnapshot, cs: CarriageStaticsOutput, rear_design: DesignSpec,
               sb_flanks: dict[str, list], sb_draw: float, rear_pin: dict | None,
               speed_mps: float = ASSUMED_SPEED_MPS) -> PerSliderResult:
    model = PerSliderModel(design, rear_design)
    paths = [_path(model, name, pts, speed_mps)
             for name, pts in (("points", cs.points), ("hook_points", cs.hook_points),
                               ("overtravel_points", cs.overtravel_points)) if pts]
    where, rows = cross_check(design, rear_design, model, cs, sb_flanks, sb_draw)
    lim = design.limits
    worst = {}
    for pa in paths:
        s = max(pa.sliders, key=lambda x: x.p_peak_max_MPa)
        worst[pa.path] = {"id": s.id, "p_peak_MPa": s.p_peak_max_MPa, "draw_mm": s.p_peak_max_draw_mm,
                          "margin_to_static_limit_MPa": lim.w300_static_limit_MPa - s.p_peak_max_MPa,
                          "margin_to_target_MPa": lim.flank_pressure_target_MPa - s.p_peak_max_MPa,
                          "pv_max_MPa_mps": max(x.pv_max_MPa_mps for x in pa.sliders)}
    rp = model.rear
    return PerSliderResult(
        source=SOURCE,
        rear_pin=({k: float(v) for k, v in rear_pin.items()} if rear_pin else None),
        front_pin_d_mm=model.front.d, rear_pin_d_mm=rp.d, rear_wall_mm=rp.wall, front_wall_mm=model.front.wall,
        flat_mm=model.front.flat, midarm_bands_y=[tuple(b) for b in CAD_MIDARM_BANDS],
        static_limit_MPa=lim.w300_static_limit_MPa, target_MPa=lim.flank_pressure_target_MPa,
        speed_mps=speed_mps, speed_note=SPEED_NOTE, pv_limit_MPa_mps=W300_PV_LIMIT_MPA_MPS, pv_source=W300_PV_SOURCE,
        paths=paths, worst=worst, cross_check_at=where, cross_check=rows,
        note=(__doc__ or "").strip().split("\n\n")[1].replace("\n", " "))
