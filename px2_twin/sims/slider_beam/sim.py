"""Slider beam plugin: Euler-Bernoulli dowel on Winkler springs along Y."""

from __future__ import annotations

import math

import numpy as np
from scipy.linalg import solveh_banded

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput
from px2_twin.sims.slider_beam.schema import DowelBeamResult, FlankResult, SliderBeamOutput


def _build_y_stations(design: DesignSpec, cad: CadSnapshot) -> tuple[dict, float]:
    ps = design.plates_sliders
    if ps.use_legacy_y_stations and cad.legacy_stations_Y:
        st = cad.legacy_stations_Y
        overlap = max(
            0.0,
            float(st["D2"]["midarm"][1]) - float(st["D2"]["slider_2x1_pos"]["bore"][0]),
        )
        return st, overlap

    mid_in = ps.mid_outer_y_mm - ps.t_mid_mm
    mid_bore_in = min(ps.mid_bore_inner_y_mm, mid_in)
    out_in = ps.out_inner_y_mm
    out_out = ps.out_inner_y_mm + ps.t_out_mm
    out_bore_out = max(ps.out_bore_outer_y_mm, out_out)
    p0, p1 = ps.plate_y_band
    ma0 = ps.midarm_gap_half_mm
    ma1 = ps.midarm_gap_half_mm + ps.t_midarm_mm
    overlap = max(0.0, ma1 - mid_bore_in)

    def _pin_dict(is_d2: bool) -> dict:
        d: dict = {
            "plate_M": [-p1, -p0],
            "plate": [p0, p1],
            "slider_2x2_neg": {
                "bore": [-out_bore_out, -out_in],
                "flank": [-out_out, -out_in],
                "part": "2x2 Oblong Slider (-Y)",
            },
            "slider_2x1_neg": {
                "bore": [-ps.mid_outer_y_mm, -mid_bore_in],
                "flank": [-ps.mid_outer_y_mm, -mid_in],
                "part": "2x1 Oblong Slider (-Y)" if is_d2 else "Closer/Front 2x1 (-Y)",
            },
            "slider_2x1_pos": {
                "bore": [mid_bore_in, ps.mid_outer_y_mm],
                "flank": [mid_in, ps.mid_outer_y_mm],
                "part": "2x1 Oblong Slider (+Y)" if is_d2 else "Closer/Front 2x1 (+Y)",
            },
            "slider_2x2_pos": {
                "bore": [out_in, out_bore_out],
                "flank": [out_in, out_out],
                "part": "2x2 Oblong Slider (+Y)",
            },
        }
        if is_d2:
            d["midarm_M"] = [-ma1, -ma0]
            d["midarm"] = [ma0, ma1]
        return d

    return {"D1": _pin_dict(False), "D2": _pin_dict(True)}, overlap


def _solve_beam_on_springs(
    dowel_name: str,
    total_normal: float,
    st_pin: dict,
    load_regions: list[tuple[float, float, float]],
    design: DesignSpec,
    dy: float = 0.1,
) -> DowelBeamResult:
    ps = design.plates_sliders
    d = ps.dowel_d_mm
    i_pin = math.pi * d**4 / 64.0
    ei = ps.dowel_E_MPa * i_pin
    t_wall = (ps.slider_across_flats_mm - ps.slider_bore_mm) / 2.0
    k_found = ps.E_slider_MPa * ps.slider_flat_mm / t_wall

    sliders = {k: v for k, v in st_pin.items() if k.startswith("slider")}
    y0 = min(v["bore"][0] for v in sliders.values())
    y1 = max(v["bore"][1] for v in sliders.values())
    y = np.arange(y0, y1 + 1e-9, dy)
    n = len(y)
    ne = n - 1
    h = dy

    ab = np.zeros((4, 2 * n), dtype=float)
    fv = np.zeros(2 * n, dtype=float)
    ke = (ei / h**3) * np.array(
        [
            [12.0, 6.0 * h, -12.0, 6.0 * h],
            [6.0 * h, 4.0 * h * h, -6.0 * h, 2.0 * h * h],
            [-12.0, -6.0 * h, 12.0, -6.0 * h],
            [6.0 * h, 2.0 * h * h, -6.0 * h, 4.0 * h * h],
        ],
        dtype=float,
    )
    e_idx = np.arange(ne)
    for r in range(4):
        for c in range(r, 4):
            ab[3 + r - c, 2 * e_idx + c] += ke[r, c]

    kn = np.zeros(n, dtype=float)
    for v in sliders.values():
        a, b = v["flank"]
        m = (y >= a - 1e-9) & (y <= b + 1e-9)
        kn[m] += k_found * h
    kn[0] *= 0.5
    kn[-1] *= 0.5
    ab[3, 0::2] += kn + 1e-12
    ab[3, 1::2] += 1e-12

    for a, b, ftot in load_regions:
        m = (y >= a - 1e-9) & (y <= b + 1e-9)
        cnt = int(m.sum())
        if cnt == 0:
            continue
        fv[2 * np.where(m)[0]] += ftot / cnt

    w = solveh_banded(ab, fv, lower=False)[0::2]
    q = (kn / h) * w
    curv = np.gradient(np.gradient(w, h), h)
    m_arr = ei * curv
    m_max = float(np.max(np.abs(m_arr)))
    sigma_bend = m_max * (d / 2.0) / i_pin

    flanks: list[FlankResult] = []
    for name, v in sliders.items():
        a, b = float(v["flank"][0]), float(v["flank"][1])
        m = (y >= a - 1e-9) & (y <= b + 1e-9)
        load = float(np.trapezoid(np.abs(q[m]), y[m]))
        qpk = float(np.max(np.abs(q[m])))
        width_y = max(1e-6, b - a)
        flanks.append(
            FlankResult(
                name=name,
                part=str(v["part"]),
                flank_y_range=(a, b),
                load_N=load,
                p_mean_MPa=load / (ps.slider_flat_mm * width_y),
                p_peak_MPa=qpk / ps.slider_flat_mm,
                p_bore_peak_MPa=qpk / d,
            )
        )

    # Downsample profiles slightly for JSON compactness (~240 points)
    step_s = max(1, len(y) // 240)
    return DowelBeamResult(
        dowel=dowel_name,
        total_normal_N=float(total_normal),
        k_found_Nmm2=float(k_found),
        M_max_Nmm=m_max,
        sigma_bend_MPa=float(sigma_bend),
        flanks=flanks,
        y_mm=[round(float(v), 3) for v in y[::step_s]],
        w_mm=[round(float(v), 6) for v in w[::step_s]],
        q_Nmm=[round(float(v), 3) for v in q[::step_s]],
        M_Nmm=[round(float(v), 2) for v in m_arr[::step_s]],
    )


class SliderBeamSim(SimModule):
    name = "slider_beam"
    label = "Dowel & Flank Beam-on-Springs (Y)"
    plane = "Y"
    # TRIG-22 1.2.0: path maxima and the rear pin in both planes (rows after the original three).
    # TWIN-1B 1.3.0: optional run(..., rear_pin=) geometry for the rear pin rows only; default output unchanged.
    # SLIDE-CHK 1.4.0: added field per_slider (8 sliders at every carriage_statics point, drawn pins); nothing changed.
    version = "1.4.0"
    requires = ["carriage_statics"]
    design_sections = ("carriage", "plates_sliders", "lever", "limits", "solver")
    OutputModel = SliderBeamOutput

    def design_cache_slice(self, design_dict: dict) -> dict:
        sv = design_dict.get("solver", {})
        return {
            "carriage": design_dict["carriage"],
            "plates_sliders": design_dict["plates_sliders"],
            "lever": design_dict["lever"],
            "limits": design_dict["limits"],
            "solver": {"beam_dy_mm": sv.get("beam_dy_mm", 0.025)},
        }

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict,
        rear_pin: dict | None = None,
    ) -> tuple[SliderBeamOutput, list[CheckResult]]:
        """rear_pin (TWIN-1B): plates_sliders overrides for the rear pin alone (e.g. CAD-C's Ø5: dowel_d_mm 5.0,
        slider_bore_mm 5.0, slider_across_flats_mm 6.1, slot_width_mm 6.2), used only by the rear-pin model of
        trig22.extend (rows rear_pin_bending_*). The front pin and the original rows keep the preset's single
        dowel. None = the preset's dowel for both pins (default, unchanged)."""
        cs: CarriageStaticsOutput = upstream["carriage_statics"]
        worst_pt = max(cs.points, key=lambda p: max(abs(p.N1_N), abs(p.N2_N)))

        stations, overlap = _build_y_stations(design, cad)
        st_d1 = stations["D1"]
        st_d2 = stations["D2"]
        dy = float(design.solver.beam_dy_mm)

        d1_res = _solve_beam_on_springs(
            "D1",
            worst_pt.N1_N,
            st_d1,
            [
                (st_d1["plate_M"][0], st_d1["plate_M"][1], -worst_pt.N1_N / 2.0),
                (st_d1["plate"][0], st_d1["plate"][1], -worst_pt.N1_N / 2.0),
            ],
            design,
            dy=dy,
        )

        fm = -worst_pt.C_N * worst_pt.u_coupler[1]
        fp = -worst_pt.N2_N - fm
        d2_res = _solve_beam_on_springs(
            "D2",
            worst_pt.N2_N,
            st_d2,
            [
                (st_d2["midarm_M"][0], st_d2["midarm_M"][1], fm / 2.0),
                (st_d2["midarm"][0], st_d2["midarm"][1], fm / 2.0),
                (st_d2["plate_M"][0], st_d2["plate_M"][1], fp / 2.0),
                (st_d2["plate"][0], st_d2["plate"][1], fp / 2.0),
            ],
            design,
            dy=dy,
        )

        all_flanks = d1_res.flanks + d2_res.flanks
        worst_flank = max(f.p_peak_MPa for f in all_flanks)
        worst_bore = max(f.p_bore_peak_MPa for f in all_flanks)
        worst_bend = max(d1_res.sigma_bend_MPa, d2_res.sigma_bend_MPa)

        out = SliderBeamOutput(
            evaluated_draw_mm=worst_pt.draw_mm,
            evaluated_F_N=worst_pt.F_N,
            evaluated_C_N=worst_pt.C_N,
            evaluated_N1_N=worst_pt.N1_N,
            evaluated_N2_N=worst_pt.N2_N,
            D1=d1_res,
            D2=d2_res,
            worst_flank_peak_MPa=float(worst_flank),
            worst_bore_peak_MPa=float(worst_bore),
            worst_bend_MPa=float(worst_bend),
            midarm_slider_overlap_mm=float(overlap),
        )

        lim = design.limits
        flank_status = (
            "FAIL"
            if worst_flank > lim.w300_static_limit_MPa
            else ("WARN" if worst_flank > lim.flank_pressure_target_MPa else "PASS")
        )
        checks = [
            CheckResult(
                id="beam_flank_peak",
                sim=self.name,
                name="Peak Winkler flank pressure (D1/D2)",
                value=round(worst_flank, 2),
                limit=lim.w300_static_limit_MPa,
                unit="MPa",
                margin=round(lim.w300_static_limit_MPa - worst_flank, 2),
                status=flank_status,
                validation_level="simulated",
                fix_id="#1",
            ),
            CheckResult(
                id="beam_dowel_bending",
                sim=self.name,
                name="Peak dowel bending stress (Winkler)",
                value=round(worst_bend, 1),
                limit=lim.pin_bending_limit_MPa,
                unit="MPa",
                margin=round(lim.pin_bending_limit_MPa - worst_bend, 1),
                status="PASS" if worst_bend <= lim.pin_bending_limit_MPa else "FAIL",
                validation_level="simulated",
                fix_id="#12",
            ),
            CheckResult(
                id="beam_midarm_clash",
                sim=self.name,
                name="D2 midarm vs 2x1 slider Y overlap",
                value=round(overlap, 2),
                limit=0.0,
                unit="mm",
                margin=round(-overlap, 2),
                status="PASS" if overlap <= 1e-6 else "FAIL",
                validation_level="simulated",
                fix_id="#9",
            ),
        ]
        # TRIG-22: added fields and rows; the three rows above are computed as before and not changed. The new rows
        # (path maxima, rear pin stiff/loose) join the scorecard after them (run2/DESIGN_LOCK.md section 5).
        from px2_twin.sims.slider_beam.trig22 import extend

        extra, rows = extend(self.name, design, cad, cs, rear_pin=rear_pin)
        # SLIDE-CHK: per-slider flank pressure along the whole stroke on the drawn pins (added field, no row)
        from px2_twin.sims.slider_beam.per_slider import per_slider
        from px2_twin.sims.slider_beam.trig22 import rear_pin_design

        extra["per_slider"] = per_slider(design, cad, cs, rear_pin_design(design, rear_pin),
                                         {"D1": d1_res.flanks, "D2": d2_res.flanks}, worst_pt.draw_mm, rear_pin)
        out = out.model_copy(update=extra)
        checks += rows
        return out, checks


SIM = SliderBeamSim()
