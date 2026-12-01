"""STOW-01: stow_kinematics against the CAD as built, independent re-derivation, convergence, CAD items.

Run from the repository root:
    python -m docs.stow.stow_check            (writes docs/stow/stow_check.json, prints a summary)

Everything here is `simulated` on CAD geometry (or `assumed` where said). Nothing is measured.
The sim itself is run unchanged; only its solver.stow_steps is changed in memory for the convergence study.
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.draw_force.sim import SIM as DRAW  # noqa: E402
from px2_twin.sims.stow_kinematics import independent as I  # noqa: E402

PRESETS = ["frozen_2026_11_29", "asbuilt_2026_12_01"]
OUT = ROOT / "docs" / "stow" / "stow_check.json"
CHECK_IDS = ["stow_top_height", "stow_return_clearance", "stow_crank_margin", "stow_lever_floor"]


def r4(x):
    if isinstance(x, (list, tuple, np.ndarray)):
        return [r4(v) for v in x]
    return None if x is None else round(float(x), 4)


def run_sim(design, cad, df, steps=None):
    from px2_twin.sims.stow_kinematics.sim import SIM as STOW  # the sim under test, only here

    if steps is not None:
        design = design.model_copy(update={"solver": design.solver.model_copy(update={"stow_steps": steps})})
    return STOW.run(design, cad, {"draw_force": df})


def asbuilt_inputs() -> dict:
    a1 = json.loads(I.SNAP_ASBUILT.read_text(encoding="utf-8"))
    lk, pp = a1["linkage"], a1["pin_paths"]
    return {
        "lever_pivot_B": lk["lever_pivot_B"]["value"],
        "crank_R": lk["crank_R_mm"]["value"],
        "midarm_L": lk["midarm_L_mm"]["value"],
        "pins_at_stow": {k: v["value"] for k, v in lk["pins_at_stow_B"].items()},
        "tilt_stow_deg": lk["carriage_tilt_stow_deg"]["value"],
        "pitch": lk["pin_pitch_mm"]["value"],
        "front_pin_C": lk["front_pin_C"]["value"],
        "closer_rod_C": lk["closer_rod_C"]["value"],
        "rear_path": [pp["rear"]["x_from"], pp["rear"]["x_to"], pp["rear"]["z"]],
        "front_straight": [pp["front"]["straight"]["x_from"], pp["front"]["straight"]["x_to"], pp["front"]["straight"]["z"]],
        "arc_c": pp["front"]["arc"]["c"],
        "arc_r": pp["front"]["arc"]["r"],
        "arc_sweep": pp["front"]["arc"]["sweep_deg"],
        "arc_end": pp["front"]["arc"]["end_B"],
        "pinpathslocal_rear_x_to": pp["as_drawn"]["sketches"]["PinPathsLocal"]["lines"][1]["p1_B"][0],
        "travel_limit": pp["rear_pin_travel_limit"],
        "slot_width": a1["slots"]["slot_width_mm"],
        "front_curve_walls": a1["slots"]["front_curve_walls"],
        "end_caps": a1["slots"]["end_caps_B"],
        "lever_grip_B": a1["lever_grip"]["proposed_grip_point_B"],
        "string_z": a1["cam_and_string_z"],
    }


def input_table(design, brace_x: float, A: dict, S: dict) -> list[dict]:
    cg, sw, lv, ps = design.carriage, design.stow, design.lever, design.plates_sliders
    xt = brace_x - cg.hx + cg.dx
    rows = [
        ("brace x (string centre at brace), sets the catch", brace_x, S["preload_brace_x"], "draw_force (simulated) vs CAD Preload string Line10 x"),
        ("catch rear pin x = brace - hx", brace_x - cg.hx, None, "derived in the sim; no CAD value (the CAD has no catch pose)"),
        ("front arc centre x = catch + dx", xt, A["arc_c"][0], "sim rule vs CAD R14.9 wall centre / PinPaths arc"),
        ("front arc centre z = zF - Rc", cg.zF - sw.Rc_mm, A["arc_c"][1], "preset vs CAD"),
        ("front arc radius Rc", sw.Rc_mm, A["arc_r"], "preset vs CAD PinPaths arc r"),
        ("front arc sweep (deg)", sw.arc_deg, A["arc_sweep"], "preset vs CAD"),
        ("rear path z zR", cg.zR, A["rear_path"][2], "preset vs CAD"),
        ("front straight z zF", cg.zF, A["front_straight"][2], "preset vs CAD"),
        ("pin pitch |(dx, zF-zR)|", math.hypot(cg.dx, cg.zF - cg.zR), A["pitch"], "preset vs CAD"),
        ("front pin C x (dx)", cg.dx, A["front_pin_C"][0], "preset vs CAD"),
        ("closer rod C x", cg.closer_rod_C[0], A["closer_rod_C"][0], "preset vs CAD"),
        ("closer rod C z", cg.closer_rod_C[1], A["closer_rod_C"][1], "preset vs CAD"),
        ("string seat C x (hx)", cg.hx, -2.7851, "preset vs CAD-09 no-sliding seat (mu > 0.18); low-friction seat -2.6559"),
        ("string seat C z (zs - zR)", cg.zs - cg.zR, 19.3888, "preset vs CAD-09 no-sliding seat; low-friction seat 18.6693"),
        ("string centre z at brace zs", cg.zs, 25.5, "preset vs CAD Preload band 24.0..27.0 centre (Load band centre 25.389)"),
        ("string radius", 1.5, 1.5, "baseline snapshot hook_pin_r vs CAD string band width 3.0 / 2"),
        ("lever pivot x", lv.pivot_B[0], A["lever_pivot_B"][0], "preset vs CAD"),
        ("lever pivot z", lv.pivot_B[1], A["lever_pivot_B"][1], "preset vs CAD"),
        ("crank radius", lv.crank_radius_mm, A["crank_R"], "preset vs CAD D6@Sketch1@PlateArm"),
        ("midarm length", lv.midarm_length_mm, A["midarm_L"], "preset vs CAD D14@Sketch1@PlateMidarmV2"),
        ("slot width", ps.slot_width_mm, A["slot_width"], "preset vs CAD"),
        ("stow zone top zmax (rule)", sw.zmax_mm, 23.0, "rule; CAD plates top z 23.0 (AGENT_GUIDE)"),
        ("lever tip x for the floor check", sw.lever_tip_x_B, sw.cad_lever_tip_x_B, "preset rule value vs the preset's own CAD note"),
        ("lever top z for the floor check", sw.lever_top_z_B, sw.cad_lever_top_z_B, "preset rule value vs the preset's own CAD note"),
        ("stowed rear pin x (sim output)", None, A["pins_at_stow"]["rear_pin"][0], "CAD stow pose; sim value in the pose table"),
        ("rear path end (stop) x", None, A["rear_path"][1], "CAD: rear slot front end cap - 1.45; the sim has no rear stop, the arc end sets the stow"),
    ]
    out = []
    for name, sim_v, cad_v, src in rows:
        diff = None if (sim_v is None or cad_v is None) else float(sim_v) - float(cad_v)
        out.append({"input": name, "sim": r4(sim_v), "cad": r4(cad_v), "sim_minus_cad": r4(diff), "source": src})
    return out


def pose_rows(out, inp, rings_sim, string_xz) -> list[dict]:
    """Sim vs independent at catch, mid-stow, stowed (and the sim's own min-clearance sample)."""
    n = len(out.samples) - 1
    i_min = int(round(out.min_return_clearance_at * n))
    rows = []
    for label, i in (("catch", 0), ("mid-stow", n // 2), ("stowed", n), ("sim min-clearance sample", i_min)):
        s = out.samples[i]
        ps = I.pose(inp, s.progress)
        clr, _ = I.signed_clearance(I.place_rings(rings_sim, ps), np.asarray(string_xz), inp.string_r)
        closer = ps.to_B([inp.closer_C])[0]
        rows.append({
            "pose": label, "progress": r4(s.progress),
            "rear_x": [r4(s.rear_pin_x_B), r4(ps.rear[0])],
            "tilt_deg": [r4(s.tilt_deg), r4(ps.tilt_deg)],
            "front": [r4([s.front_pin_x_B, s.front_pin_z_B]), r4(ps.front)],
            "closer": [r4([s.closer_rod_x_B, s.closer_rod_z_B]), r4(closer)],
            "clearance": [r4(s.plate_to_string_clr_mm), r4(clr)],
            "max_abs_diff_pose_mm": r4(max(abs(s.rear_pin_x_B - ps.rear[0]), abs(s.front_pin_x_B - ps.front[0]), abs(s.front_pin_z_B - ps.front[1]),
                                            abs(s.closer_rod_x_B - closer[0]), abs(s.closer_rod_z_B - closer[1]))),
            "tilt_diff_deg": r4(s.tilt_deg - ps.tilt_deg),
            "clearance_diff_mm": r4(s.plate_to_string_clr_mm - clr),
        })
    return rows


def checks_independent(inp, rings_sim) -> dict:
    ps1 = I.pose(inp, 1.0)
    minc, p_at, p_excl = I.min_clearance_continuous(inp, rings_sim, (inp.brace_x, inp.zs))
    floor, phi = I.lever_floor_exact(inp)
    return {
        "stow_top_height": r4(I.stowed_top(inp, rings_sim, ps1)),
        "stow_return_clearance": r4(minc),
        "stow_return_clearance_at_progress": r4(p_at),
        "tilt_exclusion_boundary_progress": r4(p_excl),
        "stow_crank_margin": r4(I.crank_margin(inp, ps1)),
        "stow_lever_floor": r4(floor),
        "stow_lever_floor_at_phi_deg": r4(phi),
    }


def convergence(design, cad, df) -> list[dict]:
    rows = []
    for steps in (360, 720, 1440):
        out, ch = run_sim(design, cad, df, steps)
        row = {"stow_steps": steps, "step_deg": r4(design.stow.arc_deg / steps)}
        for c in ch:
            row[c.id] = [float(c.value), float(c.margin)]
        row["min_return_clearance_at"] = r4(out.min_return_clearance_at)
        row["closer_branch_min_radius_mm"] = r4(out.closer_branch_min_radius_mm)
        row["closer_branch_max_widening_mm"] = r4(out.closer_branch_max_widening_mm)
        row["stowed_rear_pin_x_B"] = r4(out.stowed_rear_pin_x_B)
        row["stowed_tilt_deg"] = r4(out.stowed_tilt_deg)
        rows.append(row)
    flagged = []
    for cid in CHECK_IDS:
        vals = [r[cid][0] for r in rows]
        margin = min(abs(r[cid][1]) for r in rows)
        spread = max(vals) - min(vals)
        flagged.append({"check": cid, "values": vals, "spread": r4(spread), "min_abs_margin": r4(margin), "moves_more_than_margin": spread > margin})
    return rows, flagged


def strings_study(inp, rings, S) -> dict:
    """Plate-to-string clearance over the stow for each string the plate can meet."""
    out = {}
    cases = {
        "brace_sim (draw_force x, z 25.5)": (inp.brace_x, inp.zs),
        "brace_CAD_Preload (x -38.983, z 25.5)": (S["preload_brace_x"], 0.5 * sum(S["preload_z_band"])),
        "brace_CAD_Load_z (draw_force x, z 25.389)": (inp.brace_x, 0.5 * sum(S["load_z_band"])),
    }
    for name, sxz in cases.items():
        minc, p_at, p_excl = I.min_clearance_continuous(inp, rings, sxz)
        c0, q0, _ = I.clearance_at(inp, rings, 0.0, sxz)
        ns0, nsq = I.non_seat_clearance(inp, rings[0], 0.0, sxz)
        # non-seat minimum over the full stow (scan, it is monotonic in practice)
        grid = np.linspace(0, 1, 401)
        ns = [I.non_seat_clearance(inp, rings[0], float(p), sxz)[0] for p in grid]
        k = int(np.argmin(ns))
        out[name] = {
            "string_xz": r4(sxz),
            "check_definition_min_tilt_gt_2deg": r4(minc), "at_progress": r4(p_at), "exclusion_boundary_progress": r4(p_excl),
            "at_catch_all_outline": r4(c0), "at_catch_nearest_C": r4(np.linalg.solve(I.rot(0.0), q0 - I.pose(inp, 0.0).rear)),
            "non_seat_min": r4(ns[k]), "non_seat_min_at_progress": r4(grid[k]), "non_seat_at_catch": r4(ns0), "non_seat_nearest_C_at_catch": r4(nsq),
        }
    # the Load (drawn) string, held by the nut during stow.tilt: XZ position at the plate's y band
    ld = {}
    for yb in (8.1, 10.0):
        sx, sz = I.load_string_xz_at_y(yb, S)
        cmin = min(I.clearance_at(inp, rings, float(p), (sx, sz))[0] for p in np.linspace(0, 1, 101))
        ld[f"y{yb}"] = {"string_xz": r4((sx, sz)), "min_clearance_over_stow": r4(cmin)}
    out["load_string_drawn_at_nut (stow.tilt)"] = ld
    return out


def slot_play(inp, rings, sxz) -> dict:
    """Pins offset by +-0.05 normal to their paths (4.1 slider across flats in a 4.2 slot): assumed play."""
    res = []
    for er in (-0.05, 0.0, 0.05):
        for ef in (-0.05, 0.0, 0.05):
            j = replace(inp, rear_offset_z=er, front_offset_r=ef)
            minc, p_at, _ = I.min_clearance_continuous(j, rings, sxz, n_coarse=801)
            ps1 = I.pose(j, 1.0)
            ns = I.non_seat_clearance(j, rings[0], 0.0, sxz)[0]
            res.append({"rear_dz": er, "front_dr": ef, "check_min": r4(minc), "non_seat_at_catch": r4(ns), "stowed_top": r4(I.stowed_top(j, rings, ps1)),
                        "crank_margin": r4(I.crank_margin(j, ps1)), "stowed_tilt": r4(ps1.tilt_deg),
                        "midarm_zone_top_z": r4(_midarm_zone_top(j, ps1, anchor=inp))})
    keys = ["check_min", "non_seat_at_catch", "stowed_top", "crank_margin", "stowed_tilt", "midarm_zone_top_z"]
    rng = {k: [min(r[k] for r in res), max(r[k] for r in res)] for k in keys}
    return {"cases": res, "range": rng}


def travel_limit_study(inp, rings, A) -> dict:
    """Rear pin pushed to the RearPin_TravelLimit end (PinPathsLocal x -18.1797) with the front pin continuing its arc."""
    x_lim = A["pinpathslocal_rear_x_to"]
    phi = I.phi_for_rear_x(inp, x_lim)
    ps = I.pose_at_phi(inp, phi, phi / inp.arc_deg)
    xc, zc = inp.arc_c
    arc_len_past = math.radians(phi - inp.arc_deg) * inp.Rc
    ps_end = I.pose(inp, 1.0)
    return {
        "rear_pin_x": r4(ps.rear[0]), "front_pin": r4(ps.front), "phi_deg": r4(phi), "phi_past_arc_end_deg": r4(phi - inp.arc_deg),
        "front_pin_past_arc_end_mm": r4(arc_len_past), "tilt_deg": r4(ps.tilt_deg), "tilt_change_deg": r4(ps.tilt_deg - ps_end.tilt_deg),
        "crank_margin": r4(I.crank_margin(inp, ps)), "stowed_top": r4(I.stowed_top(inp, rings, ps)),
        "dead_centre_rear_x": r4(inp.lever_pivot[0] + inp.crank_r + inp.midarm_L),
        "front_curve_end_cap": A["end_caps"]["front_curve_end_cap"],
        "midarm_zone_top_z": r4(_midarm_zone_top(inp, ps)),
    }


def _midarm_zone_top(inp, ps, anchor=None) -> float:
    """Top z of the CAD-09.1 clash zone (z 2.11 at the nominal stow) carried rigidly with the midarm to pose ps."""
    anchor = inp if anchor is None else anchor
    q1, a1 = I.midarm_frame(anchor, I.pose(anchor, 1.0))
    corners = np.array([[-134.28, 2.11], [-106.62, 2.11]])
    loc = (I.rot(-a1) @ (corners - q1).T).T
    q, a = I.midarm_frame(inp, ps)
    return float(((I.rot(a) @ loc.T).T + q)[:, 1].max())


def closer_radius_independent(inp, n: int = 20001) -> dict:
    """Closer-rod path curvature from the closed-form pose, central differences in phi with a relative
    threshold (the sim uses absolute thresholds 1e-6 on np.gradient of its samples)."""
    phis = np.linspace(0.0, inp.arc_deg, n)
    pts = np.array([I.pose_at_phi(inp, float(a)).to_B([inp.closer_C])[0] for a in phis])
    d1 = np.gradient(pts, axis=0)
    d2 = np.gradient(d1, axis=0)
    num = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    den = (d1[:, 0] ** 2 + d1[:, 1] ** 2) ** 1.5
    sl = slice(2, -2)
    rad = den[sl] / np.maximum(num[sl], 1e-300)
    k = int(np.argmin(rad))
    return {"min_radius_mm": r4(rad[k]), "at_phi_deg": r4(phis[sl][k]), "n": n}


def midarm_study(inp, A) -> dict:
    """Rigid motion of the midarm clash zone (CAD-09.1: x -134.28..-106.62, z 0..2.11 at stow) through the stow.

    The zone is attached to the midarm at stow; at each pose its highest point is re-placed with the midarm.
    The body MidPlate bottom edge is z 0 (CAD-09 'where'). Depth = max z of the zone corner points."""
    ps1 = I.pose(inp, 1.0)
    q1, a1 = I.midarm_frame(inp, ps1)
    corners = np.array([[-134.28, 0.0], [-134.28, 2.11], [-106.62, 0.0], [-106.62, 2.11]])
    # the 2.11 top is the clash top at stow; z 0 is the plate edge
    loc = (I.rot(-a1) @ (corners - q1).T).T
    rows = []
    for p in np.linspace(0, 1, 11):
        ps = I.pose(inp, float(p))
        q, a = I.midarm_frame(inp, ps)
        w = (I.rot(a) @ loc.T).T + q
        rows.append({"progress": r4(p), "rear_x": r4(ps.rear[0]), "midarm_deg": r4(math.degrees(a)), "zone_top_z_max": r4(w[[1, 3], 1].max()), "zone_x": r4([w[:, 0].min(), w[:, 0].max()])})
    return {"rows": rows, "max_depth_mm": max(r["zone_top_z_max"] for r in rows), "at_stow_mm": rows[-1]["zone_top_z_max"]}


def main() -> dict:
    cad = load_snapshot()
    A = asbuilt_inputs()
    S = I.cad_strings()
    rings_ab, meta_ab = I.asbuilt_plate_rings_C()
    res = {"provenance": "simulated on CAD geometry (stow_kinematics + independent route); slot play and midarm zone motion assumed as stated; nothing measured",
           "asbuilt_plate": meta_ab, "cad_strings": S, "presets": {}}
    for pn in PRESETS:
        design = load_preset(pn)
        df, _ = DRAW.run(design, cad, {})
        out, ch = run_sim(design, cad, df)
        inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
        cg = design.carriage
        rings_sim = I.sim_plate_rings_C(cg.dx, cg.zF - cg.zR)
        inp_cad = replace(inp, arc_centre_x=A["arc_c"][0])
        conv, flagged = convergence(design, cad, df)
        R = {
            "brace_x": r4(df.brace.x_B),
            "sim_checks": {c.id: {"value": c.value, "limit": c.limit, "margin": c.margin, "status": c.status} for c in ch},
            "sim_outputs": {k: (r4(v) if not isinstance(v, (list, tuple)) else r4(list(v))) for k, v in out.model_dump().items() if k not in ("samples", "plate_local_with_bridge_C")},
            "inputs_vs_cad": input_table(design, df.brace.x_B, A, S),
            "poses_sim_vs_independent": pose_rows(out, inp, rings_sim, (inp.brace_x, inp.zs)),
            "checks_independent_sim_plate": checks_independent(inp, rings_sim),
            "checks_independent_asbuilt_plate": checks_independent(inp, rings_ab),
            "checks_independent_asbuilt_plate_cad_arc_centre": checks_independent(inp_cad, rings_ab),
            "stowed_pose_cad_arc_centre": {"rear_x": r4(I.pose(inp_cad, 1.0).rear[0]), "front": r4(I.pose(inp_cad, 1.0).front), "tilt": r4(I.pose(inp_cad, 1.0).tilt_deg),
                                            "cad_rear": A["pins_at_stow"]["rear_pin"], "cad_front": A["pins_at_stow"]["front_pin"], "cad_tilt": A["tilt_stow_deg"]},
            "convergence": conv, "convergence_flags": flagged,
            "strings_sim_plate": strings_study(inp, rings_sim, S),
            "strings_asbuilt_plate": strings_study(inp, rings_ab, S),
            "slot_play_asbuilt_plate": slot_play(inp, rings_ab, (inp.brace_x, inp.zs)),
            "travel_limit": travel_limit_study(inp, rings_ab, A),
            "midarm_zone": midarm_study(inp, A),
            "closer_branch_radius_independent": closer_radius_independent(inp),
        }
        res["presets"][pn] = R
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    for pn, R in r["presets"].items():
        print("==", pn, "brace", R["brace_x"])
        print(" sim checks", {k: (v["value"], v["margin"]) for k, v in R["sim_checks"].items()})
        print(" indep sim plate", R["checks_independent_sim_plate"])
        print(" indep asbuilt", R["checks_independent_asbuilt_plate"])
        print(" indep asbuilt cad arc", R["checks_independent_asbuilt_plate_cad_arc_centre"])
        print(" stowed cad arc", R["stowed_pose_cad_arc_centre"])
        for p in R["poses_sim_vs_independent"]:
            print("  pose", p["pose"], p["max_abs_diff_pose_mm"], p["tilt_diff_deg"], p["clearance_diff_mm"], p["clearance"])
        for f in R["convergence_flags"]:
            print("  conv", f)
        print(" strings asbuilt", json.dumps(R["strings_asbuilt_plate"], indent=0)[:1500])
        print(" slot play", R["slot_play_asbuilt_plate"]["range"])
        print(" travel", R["travel_limit"])
        print(" midarm", R["midarm_zone"]["max_depth_mm"], R["midarm_zone"]["at_stow_mm"], R["midarm_zone"]["rows"][0])
