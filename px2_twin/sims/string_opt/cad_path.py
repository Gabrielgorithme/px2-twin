"""STR-11: the draw curve on the CAD's present primary-string path, against STR-01 / STR-09.

Usage (repo root, one process, about 10 min on Winder):
    python -m px2_twin.sims.string_opt.cad_path [--out docs/strings] [--quick]

Writes <out>/cad_string_path_metrics.json. Read-only on presets and snapshots.

Two strings, same twin convention (straight along y from the centre plane + R 1.5 kink arc + span + cam wrap,
measured at the CAD Load pose of the frozen snapshot, then + delta_Lp 20 per half, handoff 3.1 decision):
- "handoff": the CAD Load string of 2026-11-29, kink arc centre y 5.352 (geom.py PIN_Y), 166.496 per half.
  Every draw-force number before STR-11 is on it. draw_force default (length_kink_y None).
- "cad_today": the CAD Load string of 2026-12-01 (CAD-02 snapshot 2026-12-01_asbuilt.json,
  strings.anchors.primary.kink_arc), kink arc centre y 3.5236, 164.810 per half: length_kink_y = 3.5236.
  Gabriel 2026-12-01: this is the build's string (NutV2 6.8 wide, bend corner at y 4.90).
Each string is solved, whole mechanism at every position, on every holder of STR-09 (positions.holders):
the string length is fixed by the string, the kink y by what holds it. So:
- handoff string on cad_load_kink           = STR-01 `points` (bit-identical, the baseline);
- cad_today string on cad_load_kink (5.352) = the LENGTH alone (-1.686 per half, kink held at 5.352);
- handoff string on nut_asbuilt (3.5236)    = the KINK alone (length held at 166.50 + 20; STR-09's nut row);
- cad_today string on nut_asbuilt           = the CAD's present path on the part that defines it (the nut);
- cad_today string on hook_* (8.1 .. 10.0)  = the build's string on the carriage hooks (draw, full draw, rear stop).
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.draw_force.sim import _build_cam_polylines, _primary_wrap, _secondary_wrap
from px2_twin.sims.string_opt.metrics import CAM_ROTATION_LIMIT_DEG, with_overrides, with_solver
from px2_twin.sims.string_opt.positions import (
    ASBUILT_SNAPSHOT,
    E_RANGE,
    HOOK_NOMINAL_N,
    HOOK_OVERLOAD_N,
    STRAIN_LIMIT_PCT,
    holders,
    interp_list,
    latch_positions,
    point_metrics,
    work_to,
)

STRAIN_LIMIT_GABRIEL_PCT = 0.77  # Gabriel 2026-12-01 (gabriel-answers-2026-12-01.md); listed beside 1.0, not applied
AUDITOR_ESTIMATE_DF_PCT = 2.5  # audit CAD-02.1 / request STR-1796086039: "+2.5 %, about +13 N on 517 N" (assumed)
EA_RANGE_kN = (75.0, 150.0, 300.0, 600.0)  # string stiffness, assumed (request STR-1796104764 / audit BAL-02.1)
STRING_ORDER = ("handoff", "cad_today")
HOLDER_ORDER = ("cad_load_kink", "nut_asbuilt", "nut_frozen_design", "hook_inner", "hook_mid", "hook_outer")


def cad_today_path() -> dict:
    """The CAD's present Load primary string, read from the merged CAD-02 snapshot (keys cited)."""
    snap = json.loads(ASBUILT_SNAPSHOT.read_text(encoding="utf-8"))
    st = snap["strings"]
    prim = st["Load"]["primary"]
    vs = prim["vs_handoff_2026-11-29"]
    sec = st["Load"]["secondary"]["length_mm"]["handoff_convention_per_side"]
    posts = st["anchors"]["secondary"]["cable_posts"]
    return dict(
        kink_arc_c_B=st["anchors"]["primary"]["kink_arc"]["c_B"],
        kink_arc_r=st["anchors"]["primary"]["kink_arc"]["r"],
        on_centreline_at_nut_B=st["anchors"]["primary"]["on_centreline_at_nut_B"],
        meets_cam_at_B=st["anchors"]["primary"]["meets_cam_at_B"],
        parts_today=vs["today"]["parts"], half_today=vs["today"]["half"],
        parts_2026_11_29=vs["handoff_read"]["parts"], half_2026_11_29=vs["handoff_read"]["half"],
        kink_2026_11_29_B=vs["handoff_read"]["kink_arc_centre_B"],
        difference_per_half_mm=vs["difference_per_half_mm"],
        corner_point_B=vs["why"]["corner_point_B"],
        secondary_handoff_convention=dict(value=sec["value"], segments=[s["length"] for s in sec["segments"]],
                                          handoff_model_L=sec["handoff_model"]["L"]),
        cable_posts={k: dict(axis_B_xy=v["axis_B_xy"], r=v["r"], z_range_B=v["z_range_B"]) for k, v in posts.items()},
        string_z=dict(today=prim["sketch"]["Sketch2"]["arcs"][0]["c_B"][2], handoff=vs["handoff_read"]["z"]),
        snapshot="data/cad_snapshots/2026-12-01_asbuilt.json",
        keys=dict(kink="strings.anchors.primary.kink_arc", parts="strings.Load.primary.vs_handoff_2026-11-29",
                  why="strings.Load.primary.vs_handoff_2026-11-29.why",
                  secondary="strings.Load.secondary.length_mm.handoff_convention_per_side",
                  posts="strings.anchors.secondary.cable_posts"),
    )


def twin_path(design: DesignSpec, cad: CadSnapshot, kink_y: float) -> dict:
    """Closed-form half length of the twin's string model at the CAD Load pose with the kink at kink_y."""
    (p1, s1, t1), (p2, s2, t2) = _build_cam_polylines(cad.cam, step=design.solver.cam_polyline_step_mm)
    ax = np.array(cad.load_pose.axle_B, dtype=float)
    r = _primary_wrap(p1, s1, t1, kink_y, cad.hook_pin_r_mm, ax, cad.load_pose.phi_deg, cad.load_pose.pin_x_B)
    beta = math.acos(float(np.clip(-r["u"][1], -1.0, 1.0)))
    arc = cad.hook_pin_r_mm * beta
    sc = _secondary_wrap(p2, s2, t2, np.array(cad.secondary_post_B, dtype=float), ax, cad.load_pose.phi_deg)
    return dict(kink_y=kink_y, half=r["L"], straight=kink_y, pin_arc=arc, arc_sweep_deg=math.degrees(beta),
                span=r["span"], cam_wrap=r["L"] - kink_y - arc - r["span"], meets_cam_at_B=[float(v) for v in r["t"]],
                secondary_L=sc["L"], secondary_span=sc["span"], secondary_wrap=sc["L"] - sc["span"])


def curve_summary(out: DrawForceOutput) -> dict:
    """Whole-draw metrics of one run (the run's own holder), to full draw and, if solved, to the over-travel end."""
    full = out.points[-1]
    du_full = full.U_J - out.brace.U_J
    res = dict(
        Lp0_mm=out.Lp0_mm, Lp_mm=out.Lp_mm, Ls_mm=out.Ls_mm, string_length_kink_y_B=out.string_length_kink_y_B,
        kink_y_B=out.kink_y_B, overtravel_kink_y_B=out.overtravel_kink_y_B,
        brace=dict(x_B=out.brace.x_B, Tp_N=out.brace.Tp_N, Ts_N=out.brace.Ts_N, U_J=out.brace.U_J,
                   phi_deg=out.brace.phi_deg, strain_pct=out.brace.strain_pct),
        full_draw_string_x_B=full.string_x_B, stroke_mm=full.draw_mm, peak_to_full_draw_N=out.peak_hook_N,
        dU_to_full_draw_J=du_full, fill_factor_full_draw=1000.0 * du_full / (out.peak_hook_N * full.draw_mm),  # J / (N mm) x 1000
        cam_rotation_full_draw_deg=out.cam_rotation_deg, work_energy_diff_full_draw_J=out.work_energy_diff_J,
        n_points=len(out.points), n_overtravel=len(out.overtravel_points), overtravel_note=out.overtravel_note,
    )
    return res


def solve_case(design: DesignSpec, cad: CadSnapshot, xs: dict[str, float], length_kink_y: float | None,
               kink_y: float | None) -> tuple[DrawForceOutput, dict, dict]:
    names = list(xs)
    out, probes = DRAW_SIM.solve_at_string_x(design, cad, [xs[n] for n in names], kink_y=kink_y,
                                             length_kink_y=length_kink_y)
    clamp = np.array(cad.limb.clamp_B, dtype=float)
    pos = {}
    for n, p in zip(names, probes):
        if p is None:
            pos[n] = None
            continue
        m = point_metrics(p, out.brace, clamp, cad)
        m["work_from_brace"] = work_to(out, p)
        m["fill_factor_here"] = 1000.0 * m["U_above_brace_J"] / (m["hook_N"] * m["draw_mm"])
        pos[n] = m
    return out, pos, curve_summary(out)


def _limit_rows(e: float, string: str, holder: str, pos_name: str, m: dict) -> list[dict]:
    rows = []
    for key, lim, name in (("hook_N", HOOK_NOMINAL_N, "517 N nominal"),
                           ("hook_N", HOOK_OVERLOAD_N, "600 N overload"),
                           ("strain_bending_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending)"),
                           ("strain_with_membrane_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending + membrane)"),
                           ("strain_bending_pct", STRAIN_LIMIT_GABRIEL_PCT, "0.77 % strain (Gabriel 2026-12-01, bending)"),
                           ("strain_with_membrane_pct", STRAIN_LIMIT_GABRIEL_PCT,
                            "0.77 % strain (Gabriel 2026-12-01, bending + membrane)"),
                           ("cam_rotation_deg", CAM_ROTATION_LIMIT_DEG, "120 deg cam rotation (assumed)")):
        rows.append(dict(E_GPa=e, string=string, holder=holder, position=pos_name, quantity=key, limit_name=name,
                         limit=lim, value=m[key], over=bool(m[key] > lim), excess=m[key] - lim))
    return rows


def asymmetry(base: DesignSpec, cad: CadSnapshot, ky_len: float, cases: dict[str, tuple[float, float]],
              posts: dict) -> dict:
    """Left (+Y, CableKnob-1) against right (-Y, CableKnob-2) cable post, E 35.

    The CAD's -Y cable is the mirror (Mirror2) of the +Y one, so it has the same length, but its post is at
    |y| 27.7769 against 27.6769. Each cam is solved alone with its own post (the twin's cam is the +Y one; the -Y
    side is solved as its mirror with |y| 27.7769), same Lp and Ls. Then the two primary halves are joined: one
    string, free to slide across the holder (frictionless), so Tp is equal on both halves and the length moves
    from one half to the other. Linearised with dTp/dLp of each side from a +-0.05 mm run.
    """
    p1 = posts["CableKnob-1"]["axis_B_xy"]
    p2 = posts["CableKnob-2"]["axis_B_xy"]
    sides = {"+Y (CableKnob-1)": (float(p1[0]), abs(float(p1[1]))), "-Y (CableKnob-2, mirrored)": (float(p2[0]), abs(float(p2[1])))}
    res = {"post_plus_y_B": p1, "post_minus_y_B": p2, "asymmetry_y_mm": abs(p2[1]) - abs(p1[1]),
           "twin_secondary_post_B": list(base.limbs_strings.secondary_post_B), "cases": {}}
    dlp0 = base.limbs_strings.delta_Lp_mm
    for cname, (x, ky) in cases.items():
        row = {}
        for sname, post in sides.items():
            vals = {}
            for dl in (-0.05, 0.0, 0.05):
                d = with_overrides(base, secondary_post_B=post, delta_Lp_mm=dlp0 + dl)
                _, pr = DRAW_SIM.solve_at_string_x(d, cad, [x], kink_y=ky, length_kink_y=ky_len)
                p = pr[0]
                vals[dl] = p
            p = vals[0.0]
            k = (vals[-0.05].Tp_N - vals[0.05].Tp_N) / 0.1  # N per mm of half length (positive)
            row[sname] = dict(Tp_N=p.Tp_N, Ts_N=p.Ts_N, holder_x_force_half_N=p.Tp_N * (-p.u_primary[0]),
                              strain_pct=p.strain_pct, phi_deg=p.phi_deg, dTp_dLp_N_per_mm=-k,
                              u_primary_x=p.u_primary[0], Ts_over_Tp=p.Ts_N / p.Tp_N)
        a, b = row["+Y (CableKnob-1)"], row["-Y (CableKnob-2, mirrored)"]
        ka, kb = -a["dTp_dLp_N_per_mm"], -b["dTp_dLp_N_per_mm"]
        # equal tension: Tp_a + ka*s = Tp_b - kb*s, s = length moved from +Y to -Y half (shortens +Y)
        s = (b["Tp_N"] - a["Tp_N"]) / (ka + kb)
        tp_eq = a["Tp_N"] + ka * s
        row["fixed_split"] = dict(dTp_N=b["Tp_N"] - a["Tp_N"], dTs_N=b["Ts_N"] - a["Ts_N"],
                                  dTs_pct=100.0 * (b["Ts_N"] - a["Ts_N"]) / a["Ts_N"])
        row["equal_tension"] = dict(length_moved_to_minus_y_half_mm=s, Tp_N=tp_eq,
                                    Ts_plus_y_N=tp_eq * a["Ts_over_Tp"], Ts_minus_y_N=tp_eq * b["Ts_over_Tp"],
                                    dTs_N=tp_eq * (b["Ts_over_Tp"] - a["Ts_over_Tp"]),
                                    dTs_pct=100.0 * (b["Ts_over_Tp"] / a["Ts_over_Tp"] - 1.0),
                                    note="linearised; frictionless slide of the primary across its holder (assumed)")
        res["cases"][cname] = row
    return res


def stretch(base: DesignSpec, cad: CadSnapshot, x_lat: float, ky_len: float | None, ky: float | None,
            ea_kN: float, n_iter: int = 6) -> dict:
    """The latched state if Lp and Ls are UNSTRETCHED lengths of a string of axial stiffness EA (assumed).

    Loaded length per half = L (1 + T / EA): fixed point on delta_Lp / delta_Ls, separately for the latched state
    and for the brace (each state stretches under its own tension). L for the stretch is the twin's convention
    length (primary half from y = 0 to the cam fixed point; cable from the post centre), assumed. Energy: limb
    U(latched) - U(brace) and the strain energy of the 2 primary halves + 2 cables, T^2 L / (2 EA) each.
    """
    ea = ea_kN * 1000.0
    dlp0, dls0 = base.limbs_strings.delta_Lp_mm, base.limbs_strings.delta_Ls_mm

    def fixed_point(at_brace: bool):
        dlp, dls = 0.0, 0.0
        hist = []
        for _ in range(n_iter):
            d = with_overrides(base, delta_Lp_mm=dlp0 + dlp, delta_Ls_mm=dls0 + dls)
            out, pr = DRAW_SIM.solve_at_string_x(d, cad, [x_lat], kink_y=ky, length_kink_y=ky_len)
            lp_u, ls_u = out.Lp_mm - dlp, out.Ls_mm - dls  # unstretched lengths
            if at_brace:
                tp, ts, u, f = out.brace.Tp_N, out.brace.Ts_N, out.brace.U_J, 0.0
            else:
                tp, ts, u, f = pr[0].Tp_N, pr[0].Ts_N, pr[0].U_J, pr[0].hook_N
            new_lp, new_ls = tp * lp_u / ea, ts * ls_u / ea
            hist.append(dict(stretch_Lp_mm=new_lp, stretch_Ls_mm=new_ls))
            if abs(new_lp - dlp) < 1e-7 and abs(new_ls - dls) < 1e-7:
                dlp, dls = new_lp, new_ls
                break
            dlp, dls = new_lp, new_ls
        d = with_overrides(base, delta_Lp_mm=dlp0 + dlp, delta_Ls_mm=dls0 + dls)
        out, pr = DRAW_SIM.solve_at_string_x(d, cad, [x_lat], kink_y=ky, length_kink_y=ky_len)
        lp_u, ls_u = out.Lp_mm - dlp, out.Ls_mm - dls
        if at_brace:
            tp, ts, u, f = out.brace.Tp_N, out.brace.Ts_N, out.brace.U_J, 0.0
        else:
            tp, ts, u, f = pr[0].Tp_N, pr[0].Ts_N, pr[0].U_J, pr[0].hook_N
        e_str = (tp**2 * lp_u + ts**2 * ls_u) / ea / 1000.0  # J, 2 halves + 2 cables: 2 * T^2 L / (2 EA)
        return dict(stretch_Lp_mm=dlp, stretch_Ls_mm=dls, Tp_N=tp, Ts_N=ts, U_limb_J=u, holder_N=f,
                    string_energy_J=e_str, iterations=len(hist), last_change_mm=abs(hist[-1]["stretch_Lp_mm"] - dlp))

    lat = fixed_point(False)
    br = fixed_point(True)
    return dict(EA_kN=ea_kN, latched=lat, brace=br, dU_limb_J=lat["U_limb_J"] - br["U_limb_J"],
                dE_strings_J=lat["string_energy_J"] - br["string_energy_J"],
                dU_total_J=lat["U_limb_J"] - br["U_limb_J"] + lat["string_energy_J"] - br["string_energy_J"])


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    ap.add_argument("--quick", action="store_true", help="E 35 only, no convergence (for development)")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()

    cad = load_snapshot()
    base = load_preset("frozen_2026_11_29")
    cp = cad_today_path()
    ky_today = float(cp["kink_arc_c_B"][1])
    hd = holders(base, cad)
    strings = {"handoff": None, "cad_today": ky_today}
    res: dict = {
        "task": "STR-11", "preset": "frozen_2026_11_29", "snapshot": "2026-11-29_baseline",
        "path_snapshot": cp["snapshot"], "provenance": "simulated", "E_provenance": "assumed",
        "path_provenance": "geometry read from the CAD (CAD-02 merged snapshot); nothing measured",
        "hook_kink_y_provenance": "assumed (plate band 8.1..10.0; CAD-11, unaudited, reads 10.000 R1.5 sharp edge)",
        "limits": {"hook_nominal_N": HOOK_NOMINAL_N, "hook_overload_N": HOOK_OVERLOAD_N,
                   "strain_pct": STRAIN_LIMIT_PCT, "strain_pct_gabriel_2026_12_01": STRAIN_LIMIT_GABRIEL_PCT,
                   "cam_rotation_deg": CAM_ROTATION_LIMIT_DEG},
        "cad_path": cp, "holders": hd,
    }
    # 1. The path: the twin's closed form at the CAD Load pose, both kinks, against the CAD sums
    tw_h = twin_path(base, cad, float(cad.hook_pin_y_B))
    tw_t = twin_path(base, cad, ky_today)
    res["twin_path"] = dict(handoff=tw_h, cad_today=tw_t, difference_per_half_mm=tw_t["half"] - tw_h["half"],
                            vs_cad=dict(today_minus_cad=tw_t["half"] - cp["half_today"],
                                        handoff_minus_read=tw_h["half"] - cp["half_2026_11_29"],
                                        secondary_minus_cad=tw_h["secondary_L"] - cp["secondary_handoff_convention"]["value"]))

    # 2. Positions (live latch_contact; same definitions as STR-09)
    df35, _ = DRAW_SIM.run(base, cad, {})
    lp = latch_positions(base, cad, df35)
    xs = {"full_draw": float(df35.points[-1].string_x_B), "latched": lp["latched_string_x_B"],
          "rear_stop": lp["rear_stop_string_x_B"], "rear_stop_hx_seat": lp["rear_stop_hx_string_x_B"]}
    try:
        xs["latched_nut_pivot_z16"] = latch_positions(load_preset("frozen_cad_nut_z16"), cad)["latched_string_x_B"]
    except Exception as exc:  # not this task's preset; report, do not hide
        res["latched_nut_pivot_z16_error"] = repr(exc)
    res["positions_string_x_B"] = xs
    res["latch_contact_positions"] = lp

    # 3. E sweep: both strings on every holder at every position
    e_list = (35.0,) if a.quick else E_RANGE
    res["E_sweep"] = {}
    for e in e_list:
        ek = f"{e:.0f}"
        res["E_sweep"][ek] = {}
        for sname, ky_len in strings.items():
            res["E_sweep"][ek][sname] = {}
            for h in HOLDER_ORDER:
                ky_h = hd[h]["kink_y"]
                kink_arg = None if (sname == "handoff" and h == "cad_load_kink") else ky_h
                _, pos, summ = solve_case(with_overrides(base, E_GPa=e), cad, xs, ky_len, kink_arg)
                res["E_sweep"][ek][sname][h] = dict(kink_y_B=ky_h, positions=pos, curve=summ)
        print(f"E {ek}: {time.perf_counter() - t0:.0f} s", flush=True)

    S = res["E_sweep"]["35"]
    # 4. Separation at E 35: length alone, kink alone, both (on the nut), and the build's holders
    def fp(s, h, p, k="hook_N"):
        return S[s][h]["positions"][p][k]
    sep = {}
    for p in xs:
        base_v = fp("handoff", "cad_load_kink", p)
        sep[p] = dict(
            baseline_handoff_on_5352_N=base_v,
            length_alone_N=fp("cad_today", "cad_load_kink", p) - base_v,
            kink_alone_N=fp("handoff", "nut_asbuilt", p) - base_v,
            both_cad_path_on_its_nut_N=fp("cad_today", "nut_asbuilt", p) - base_v,
            interaction_N=(fp("cad_today", "nut_asbuilt", p) - fp("cad_today", "cad_load_kink", p)
                           - fp("handoff", "nut_asbuilt", p) + base_v),
            length_alone_pct=100.0 * (fp("cad_today", "cad_load_kink", p) / base_v - 1.0),
            both_pct=100.0 * (fp("cad_today", "nut_asbuilt", p) / base_v - 1.0),
            length_alone_dU_J=fp("cad_today", "cad_load_kink", p, "U_above_brace_J") - fp("handoff", "cad_load_kink", p, "U_above_brace_J"),
            kink_alone_dU_J=fp("handoff", "nut_asbuilt", p, "U_above_brace_J") - fp("handoff", "cad_load_kink", p, "U_above_brace_J"),
            both_dU_J=fp("cad_today", "nut_asbuilt", p, "U_above_brace_J") - fp("handoff", "cad_load_kink", p, "U_above_brace_J"),
            per_holder_today_minus_handoff_N={h: fp("cad_today", h, p) - fp("handoff", h, p) for h in HOLDER_ORDER},
            per_holder_today_minus_handoff_pct={h: 100.0 * (fp("cad_today", h, p) / fp("handoff", h, p) - 1.0)
                                                for h in HOLDER_ORDER},
        )
    res["separation_E35"] = sep
    res["auditor_estimate"] = dict(
        value_pct=AUDITOR_ESTIMATE_DF_PCT, value_N_on_517=0.025 * 517.0, provenance="assumed (audit CAD-02.1)",
        simulated_length_alone_pct=sep["full_draw"]["length_alone_pct"],
        simulated_cad_path_on_its_nut_pct=sep["full_draw"]["both_pct"],
        simulated_on_hooks_outer_pct=100.0 * (fp("cad_today", "hook_outer", "full_draw") / fp("handoff", "cad_load_kink", "full_draw") - 1.0))

    # 5. Limits (no limit changed): the build = cad_today string; hooks at full draw and rear stop, nut latched.
    rows = []
    for e in e_list:
        E = res["E_sweep"][f"{e:.0f}"]
        for sname in STRING_ORDER:
            for h in ("hook_inner", "hook_mid", "hook_outer"):
                for p in ("full_draw", "rear_stop", "rear_stop_hx_seat"):
                    rows += _limit_rows(e, sname, h, p, E[sname][h]["positions"][p])
            for h in ("nut_asbuilt", "nut_frozen_design"):
                for p in ("latched",) + (("latched_nut_pivot_z16",) if "latched_nut_pivot_z16" in xs else ()):
                    rows += _limit_rows(e, sname, h, p, E[sname][h]["positions"][p])
            rows += _limit_rows(e, sname, "cad_load_kink", "full_draw", E[sname]["cad_load_kink"]["positions"]["full_draw"])
    res["limit_table"] = rows
    res["E_at_limit_GPa"] = {
        s: {h: {p: {f"{lim:.0f}_N": lim / S[s][h]["positions"][p]["hook_N"] * 35.0 for lim in (HOOK_NOMINAL_N, HOOK_OVERLOAD_N)}
                for p in xs if S[s][h]["positions"][p] is not None}
            for h in HOLDER_ORDER} for s in STRING_ORDER}
    if not a.quick:
        res["E_scaling_cad_today_hook_outer_rear_stop"] = {
            f"{e:.0f}": dict(
                hook_ratio_err=res["E_sweep"][f"{e:.0f}"]["cad_today"]["hook_outer"]["positions"]["rear_stop"]["hook_N"]
                / S["cad_today"]["hook_outer"]["positions"]["rear_stop"]["hook_N"] - e / 35.0,
                strain_diff=res["E_sweep"][f"{e:.0f}"]["cad_today"]["hook_outer"]["positions"]["rear_stop"]["strain_with_membrane_pct"]
                - S["cad_today"]["hook_outer"]["positions"]["rear_stop"]["strain_with_membrane_pct"]) for e in E_RANGE}

    # 6. Auditor's reproduction (audit STR-09.2 O1): delta_Lp 20 - 1.685, kink 5.352 for the length
    aud = {}
    d_aud = with_overrides(base, delta_Lp_mm=base.limbs_strings.delta_Lp_mm - 1.685)
    for h, x in (("nut_asbuilt", "latched"), ("hook_inner", "rear_stop"), ("hook_outer", "rear_stop"),
                 ("hook_inner", "rear_stop_hx_seat"), ("hook_outer", "rear_stop_hx_seat")):
        _, pos, _ = solve_case(d_aud, cad, {x: xs[x]}, None, hd[h]["kink_y"])
        aud[f"{h}@{x}"] = dict(hook_N=pos[x]["hook_N"], U_above_brace_J=pos[x]["U_above_brace_J"])
    res["auditor_reproduction_dLp_minus_1.685"] = aud

    # 7. Cable posts: +Y against -Y (0.100 mm), E 35, the build's string
    res["cable_post_asymmetry_E35"] = asymmetry(
        base, cad, ky_today,
        {"latched_on_nut": (xs["latched"], hd["nut_asbuilt"]["kink_y"]),
         "rear_stop_on_hooks_outer": (xs["rear_stop"], hd["hook_outer"]["kink_y"])},
        cp["cable_posts"])

    # 8. Loaded or unstretched lengths: latched state with an elastic string, EA assumed
    st = {"rigid": dict(
        handoff_on_5352=dict(dU_limb_J=fp("handoff", "cad_load_kink", "latched", "U_above_brace_J")),
        cad_today_on_nut=dict(dU_limb_J=fp("cad_today", "nut_asbuilt", "latched", "U_above_brace_J")))}
    for ea in EA_RANGE_kN:
        st[f"EA_{ea:.0f}kN"] = dict(
            handoff_on_5352=stretch(base, cad, xs["latched"], None, None, ea),
            cad_today_on_nut=stretch(base, cad, xs["latched"], ky_today, hd["nut_asbuilt"]["kink_y"], ea))
    res["stretch_latched_E35"] = st

    # 9. Convergence on the variant (E 35): each step halved twice, then all together; nut and hooks outer
    if not a.quick:
        variants = {
            "nominal": {}, "draw_step_0.25": {"draw_step_mm": 0.25}, "draw_step_0.125": {"draw_step_mm": 0.125},
            "rk4_120": {"elastica_rk4_steps": 120}, "rk4_240": {"elastica_rk4_steps": 240},
            "cam_poly_0.0125": {"cam_polyline_step_mm": 0.0125}, "cam_poly_0.00625": {"cam_polyline_step_mm": 0.00625},
            "all_half": {"draw_step_mm": 0.25, "elastica_rk4_steps": 120, "cam_polyline_step_mm": 0.0125},
            "all_quarter": {"draw_step_mm": 0.125, "elastica_rk4_steps": 240, "cam_polyline_step_mm": 0.00625},
        }
        keys = ("hook_N", "U_above_brace_J", "strain_bending_pct", "strain_with_membrane_pct", "Tp_N", "Ts_N",
                "cam_rotation_deg")
        conv = {}
        for name, sv in variants.items():
            row = {}
            for h in ("nut_asbuilt", "hook_outer"):
                out, pos, summ = solve_case(with_solver(base, **sv), cad, xs, ky_today, hd[h]["kink_y"])
                row[h] = {p: dict({k: pos[p][k] for k in keys}, work_minus_dU_J=pos[p]["work_from_brace"]["diff_J"],
                                  list_interp_N=interp_list(out, xs[p])["hook_N"]) for p in xs}
                row[h]["curve"] = {k: summ[k] for k in ("stroke_mm", "dU_to_full_draw_J", "fill_factor_full_draw",
                                                        "cam_rotation_full_draw_deg", "work_energy_diff_full_draw_J")}
                row[h]["curve"]["brace_Tp_N"] = summ["brace"]["Tp_N"]
                row[h]["curve"]["brace_Ts_N"] = summ["brace"]["Ts_N"]
            conv[name] = row
            print(f"conv {name}: {time.perf_counter() - t0:.0f} s", flush=True)
        res["convergence_cad_today_E35"] = conv

    print(f"cad_path: {time.perf_counter() - t0:.0f} s (not written to the JSON)")
    if not a.quick:
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / "cad_string_path_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    S = r["E_sweep"]["35"]
    for s in STRING_ORDER:
        for h in HOLDER_ORDER:
            v = S[s][h]
            print(f"{s:9s} {h:18s} y {v['kink_y_B']:.4f}: " + "; ".join(
                f"{k} {m['hook_N']:.1f} N {m['U_above_brace_J']:.3f} J {m['strain_bending_pct']:.4f}/{m['strain_with_membrane_pct']:.4f}%"
                for k, m in v["positions"].items() if m is not None))
