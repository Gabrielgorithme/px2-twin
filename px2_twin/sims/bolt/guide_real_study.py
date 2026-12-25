"""BOLT-GUIDE-REAL study: does the front of today's BoltGuide hold the bolt while the shot lifts and pitches it?

    python -m px2_twin.sims.bolt.guide_real_study          (about 30 min; writes docs/bolt/guide_real/)
    ... --check                                             (two cases against the written results)

1. Guide: today's CAD export against the 11-30 part the sim used to read (floor, wall, length).
2. Nose lift, pitch and exit angle on `rail.pitch_run` (BAL-05's model, unchanged), at the design case: p2_sized,
   limb E 37, string EA 222.5 kN, shot started from the nut-held state. Bolts 190, 250, 400 gr, and 154 gr as the
   regression row; both slack bounds; friction 0.1 / 0.2 / 0.3. Also the frozen build (SHOT-REGISTRY-REAUDIT's basis).
3. Roll-out: wall left beside the lifted, pitched shaft at every x of the trough and every instant (`guide_real.roll_out`).
4. The higher wall that leaves 0.2 mm over the rule after 0.05 mm of machining error.
The guide here is the one with the 1.78 mm wall (`guide_real.WALL_178_SET`) that the raise was sized on. His CAD has had the
1.98 mm wall since 12-23; its margins are in docs/cad/BOLT-GUIDE-WALL-CAD/margins.json.
Everything simulated on assumed inputs. Single process; --check peaks at 1.2 GB (measured), and each further case keeps about 3 MB.
"""
from __future__ import annotations

import json
import math
import sys
import time
from dataclasses import replace

import numpy as np

from px2_twin import cad_outline
from px2_twin.sims.bolt import guide_real as gr
from px2_twin.sims.bolt.design import (GRAIN_G, STRING_R, STRING_Z_CAD_SKETCH, bolts_from, length_for_mass, load_designs,
                                       read_guide)
from px2_twin.sims.bolt.guide_g import hold_down
from px2_twin.sims.bolt.guide_g_study import two_pass
from px2_twin.sims.bolt.rail import Trough, bolt_body, string_leg_U
from px2_twin.sims.bolt.rail_study import SLACK_BOUNDS, Chain
from px2_twin.sims.shot_energy.masses import latest_cad_export

OUT = cad_outline.REPO / "docs" / "bolt" / "guide_real"
TOL = 0.05  # mm, his machining on the wall and the floor together (assumed, the upper end of 0.03 to 0.05)
SPARE = 0.20  # mm, the margin asked for after TOL (this task's spec)
XS = np.arange(-171.0, -12.5, 0.02)
CRADLE = XS > -26.0


class BuildChain(Chain):
    """`Chain` for a twin build at a given limb E (`Chain` itself runs a preset, on that preset's own string and cam):
    the build's draw_force, nock family and nut-held energy exactly as px2_twin.twin.build runs them."""

    def __init__(self, build: str, E_GPa: float, guide: gr.RealGuide):
        from px2_twin.core.cad_import import load_snapshot
        from px2_twin.sims.draw_force.sim import SIM as DRAW
        from px2_twin.sims.draw_force.stretch import stored_J
        from px2_twin.sims.shot_dynamics.sim import family_setup
        from px2_twin.twin import build as B

        d = B.load_definition(build)
        cad, design = load_snapshot(B._v(d, "cad_snapshot")), B.build_design(d)
        design.limbs_strings.E_GPa = E_GPa
        polys, lky = B.cam_polylines(d, design), float(B._v(d, "length_kink_y"))
        self.x_l = float(B._v(d, "latched_x_B"))
        nut = B.string_seats(d)["nut"]
        df, probes = DRAW.solve_at_string_x(design, cad, [self.x_l], kink_y=nut.kink_y_B, length_kink_y=lky,
                                            cam_polylines=polys, kink_r=nut.kink_r_mm)
        self.E_shot = stored_J(df, probes[0]) - stored_J(df, df.brace)  # limbs, and strings when they stretch
        nky, nkr = B.nock_kink(d)
        self.family = family_setup(design, cad, nky, lky, B.cam_mass_overrides(d, design, cad), polys, nock_kink_r=nkr)
        self.ea = float(B._v(d, "ea_kN")) * 1e3
        self.fields = self.family.fields(self.ea)
        doc = load_designs()
        self.bolts = bolts_from(doc)
        self.a, self.r_c = 0.5 * doc["tang"]["thickness_mm"], doc["tang"]["plan_end_radius_mm"]
        self.x_r0 = self.x_l + STRING_R
        self.guide, self.gc = guide.as_read_guide(), gr.RealClearance(guide)
        self.trough = Trough(guide.x_rear, guide.x_front, guide.z0, guide.slope)
        pts = sorted(df.points, key=lambda p: p.string_x_B)
        self._tx = np.array([p.string_x_B for p in pts])
        self._ty = np.array([p.primary_tangent_xy for p in pts])
        # string height at the nock: latch_contact's latched height at the latch, the string plane from 0.1 mm on
        z_l = float(B.run_build(build).sims["bolt"]["nock"]["string_z_band_B"][0])
        self.st_tr = np.unique(np.r_[0.0, 0.1, 0.5, np.arange(1.0, self._tx[-1] - self.x_l, 0.5), self._tx[-1] - self.x_l])
        self.zs_cut = np.where(self.st_tr == 0.0, z_l, STRING_Z_CAD_SKETCH)
        self.zs_drawn = self.zs_cut
        self.U = np.array([string_leg_U(self.x_l + t + STRING_R, self.a, self.tgt(self.x_l + t), self.r_c)
                           for t in self.st_tr])
        self.u_sup = np.full(len(self.st_tr), math.nan)


def design_bolts(C: Chain) -> list:
    """The three designs plus 190 gr. No 190 gr bolt is drawn, so two are assumed: B154's 7075 rod made longer, and
    B154's own length with the extra mass spread along it (a heavier rod)."""
    b = {x.id: x for x in C.bolts}
    m = 190.0 * GRAIN_G
    long = replace(b["B154"], id="B190", length=round(length_for_mass(b["B154"], m), 1))
    short = replace(b["B154"], id="B190-short", rho=b["B154"].rho * (m - b["B154"].vane_mass_g()) / b["B154"].rod_mass_g())
    return [long, short, b["B250"], b["B400"], b["B154"]]


def poses(C: Chain, b, mu: float, slack: str, mu_nock: float | None = None):
    """One shot: (summary, gap (t, x), covered (t, x), travel (t))."""
    _, r1, _, pr = two_pass(C, b, mu, slack, lambda m: hold_down(C.trough, C.x_r0, b.od, b.h, m), mu_nock)
    h = {k: np.array(pr.hist[k]) for k in ("travel_mm", "z_mm", "theta_deg", "gap_front_mm")}
    s = np.unique(np.r_[np.arange(0, len(h["z_mm"]), 5), np.nanargmax(h["gap_front_mm"])])  # every 5 us, and the peak
    body = bolt_body(b)
    gap, cov = gr.shaft_gap(XS, C.x_r0 + h["travel_mm"][s], h["z_mm"][s],
                            np.radians(h["theta_deg"][s]) + math.atan(C.trough.slope), body.xi_g, 0.5 * b.od,
                            body.shaft_xi, gr.load(gr.WALL_178_SET))
    row = {"bolt": b.id, "length_mm": b.length, "mu": mu, "slack": slack, "v_mps": r1.v_bolt_mps, "KE_J": r1.KE_bolt_J,
           "nose_lift_mm": pr.max_gap_front_mm, "tail_lift_mm": pr.max_gap_rear_mm, "exit_angle_deg": pr.theta_exit_deg,
           "floor_force_peak_N": pr.N_floor_peak_N}
    return row, gap, cov, h["travel_mm"][s]


def judged(row: dict, walls: dict[str, np.ndarray], gap, cov, travel, x_held: float, R: float) -> dict:
    for k, w in walls.items():
        r = gr.roll_out(w, XS, gap, cov, x_held)
        r["travel"] = float(travel[r.pop("instant")])
        r["side_force_ratio"] = float(gr.hold_ratio(r["wall"], r["lift"], R))
        row[k] = r
    return row


def main() -> None:
    t0 = time.time()
    G = gr.load(gr.WALL_178_SET)
    wall = np.maximum(G.wall(XS), 0.0)
    full = XS[wall > wall.max() - 0.01]
    x_held = float(full[0])
    over = XS[wall >= gr.WALL_NEED]
    old = read_guide(latest_cad_export())
    res: dict = {"label": "simulated on assumed inputs (BAL-05 rail model, BAL-03 shot); guide cut from the CAD export",
                 "guide": {"mesh_set": gr.WALL_178_SET, "need_exact_mm": gr.need_wall(G.R), "need_used_mm": gr.WALL_NEED,
                           "today": {**G.as_read_guide(), "wall_top_mm": float(wall.max()),
                                     "full_wall_x": [float(full[0]), float(full[-1])],
                                     "wall_over_need_x": [float(over[0]), float(over[-1])]},
                           "2026-11-30": {k: old[k] for k in ("rear_x", "front_x", "bottom_z0", "bottom_slope", "trough_R")}
                           | {"wall_top_mm": old["wall_top_max"] - old["bottom_z0"] - old["bottom_slope"] * -25.0}}}
    print(json.dumps(res["guide"], indent=1), flush=True)
    rows, lifts = [], []

    def run(C, tag, b, mu, sb, mu_nock=None):
        row, gap, cov, tr = poses(C, b, mu, sb, mu_nock)
        row = {"case": tag, **judged(row, {"now": wall}, gap, cov, tr, x_held, G.R)}
        k = tr <= tr[cov[:, int(np.argmin(np.abs(XS - x_held)))]].max()
        env = np.where(cov[k], np.maximum(gap[k], 0.0), 0.0).max(0)  # greatest lift at each x while the cradle holds
        rows.append(row)
        # only the cradle is needed again (the rear part's 0.3 mm strip never decides): 2 MB a case, not 60
        lifts.append((row, gap[:, CRADLE].astype(np.float32), cov[:, CRADLE], tr, env))
        del gap, cov
        n = row["now"]
        print(f"{tag:22s} {b.id:10s} L {b.length:5.1f} mu {mu} {sb:4s} v {row['v_mps']:5.2f} KE {row['KE_J']:5.2f} nose {row['nose_lift_mm']:.3f} "
              f"tail {row['tail_lift_mm']:.3f} exit {row['exit_angle_deg']:+.2f} | left {n['left']:.3f} at x {n['x']:.2f} "
              f"(wall {n['wall']:.3f} lift {n['lift']:.3f}, travel {n['travel']:.1f}) margin {n['margin']:+.3f} "
              f"F/W {n['side_force_ratio']:.2f} len {n['length_over_need']:.2f}  {time.time() - t0:.0f}s", flush=True)

    C = BuildChain("p2_sized", 37.0, G)
    res["design_case"] = {"E_shot_J": C.E_shot, "ea_N": C.ea, "string_z_latch": float(C.zs_cut[0]),
                          "string_over_guide_min_mm": min(
                              float(z) - C.gc.z_needed(float(x), float(y)) for t, z in zip(C.st_tr[1:], C.zs_cut[1:])
                              for x, y in _string(C, t))}
    print(res["design_case"], round(time.time() - t0), flush=True)
    bolts = {b.id: b for b in design_bolts(C)}
    if "--check" in sys.argv:  # two cases against the written results, nothing written
        old_rows = json.loads((OUT / "results.json").read_text(encoding="utf-8"))["rows"]
        for i in ("B190-short", "B400"):
            run(C, "design", bolts[i], 0.1, "hold")
            o = next(r for r in old_rows if (r["case"], r["bolt"], r["mu"], r["slack"]) == ("design", i, 0.1, "hold"))
            w2 = gr.raised(G, 0.2, XS[CRADLE])
            print(i, "margin written", o["now"]["margin"], "now", rows[-1]["now"]["margin"], "from the kept arrays",
                  gr.roll_out(wall[CRADLE], XS[CRADLE], lifts[-1][1], lifts[-1][2], x_held)["margin"], "raised 0.2",
                  gr.roll_out(w2, XS[CRADLE], lifts[-1][1], lifts[-1][2], x_held)["margin"], flush=True)
        return
    for i, b in bolts.items():
        for mu in (0.1, 0.2, 0.3):
            for sb in SLACK_BOUNDS:
                run(C, "regression" if i == "B154" else "design", b, mu, sb)
    # one input at a time on the design bolt that leaves the least wall
    w = min((r for r in rows if r["case"] == "design"), key=lambda r: r["now"]["left"])
    b, mu, sb = bolts[w["bolt"]], w["mu"], w["slack"]
    z0, f0 = C.zs_cut, C.fields
    ax0 = C.trough.z(C.x_r0) + 0.5 * b.od
    for tag, z in (("string 24.93 at latch", 24.93), ("string on groove axis", ax0 - 0.45)):
        C.zs_cut = np.where(C.st_tr == 0.0, z, z0)
        run(C, "sens: " + tag, b, mu, sb)
    run(C, "sens: groove grips", b, mu, sb, 1.0)  # the string can't slide on the tang; started on the groove's axis
    C.zs_cut = z0
    for ea in (158.9e3, 270.2e3):
        C.fields = C.family.fields(ea)
        run(C, f"sens: string EA {ea / 1e3:.0f}", b, mu, sb)
    C.fields = f0
    F = Chain("frozen_2026_11_29")
    for b in F.bolts:
        for sb in SLACK_BOUNDS:
            run(F, "frozen 11-29 build", b, 0.2, sb)

    # ---- the higher wall: smallest raise (0.05 steps) that keeps SPARE after TOL, per set of cases
    for name, pick in (("design", ("design", "sens")), ("all", ("design", "sens", "regr", "frozen"))):
        sel = [i for i, r in enumerate(rows) if r["case"].startswith(pick)]
        worst, dz, w2 = min(rows[i]["now"]["margin"] for i in sel), 0.0, wall
        while worst - TOL < SPARE and dz < 0.6:
            dz = round(dz + 0.05, 2)
            w2 = np.where(CRADLE, gr.raised(G, dz, XS), wall)
            worst = min(gr.roll_out(w2[CRADLE], XS[CRADLE], lifts[i][1], lifts[i][2], x_held)["margin"] for i in sel)
        f2 = XS[w2 > w2.max() - 0.01]
        res["raise_" + name] = {"by_mm": dz, "wall_top_mm": float(w2.max()), "full_wall_x": [float(f2[0]), float(f2[-1])],
                                "worst": min((rows[i] for i in sel), key=lambda r: r["now"]["margin"]),
                                "worst_margin_mm": worst, "worst_margin_after_tolerance_mm": worst - TOL}
        print(name, {k: v for k, v in res["raise_" + name].items() if k != "worst"}, flush=True)
    res["rows"] = rows
    k = min((i for i, r in enumerate(rows) if r["case"] == "design"), key=lambda i: rows[i]["now"]["margin"])
    env = lifts[k][4]
    at = (-171.0, -140.0, -100.0, -60.0, -30.0, -24.0, -22.0, x_held, -19.2, float(full[-1]), -17.0, -16.0, -15.0, -14.0, -13.0)
    res["along_trough_worst_case"] = [
        {"x": x, "wall": float(np.interp(x, XS, wall)), "greatest_lift": float(np.interp(x, XS, env)),
         "left": float(np.interp(x, XS, wall - env)),
         "side_force_ratio_seated": float(gr.hold_ratio(np.interp(x, XS, wall), 0.0, G.R)),
         "side_force_ratio_lifted": float(gr.hold_ratio(np.interp(x, XS, wall), np.interp(x, XS, env), G.R))} for x in at]
    for r in res["along_trough_worst_case"]:
        print({a: round(v, 3) for a, v in r.items()}, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("done", round(time.time() - t0), flush=True)


def _string(C: Chain, tr: float) -> np.ndarray:
    from px2_twin.sims.bolt.design import string_samples

    return string_samples(C.x_l + tr + STRING_R, C.a, C.tgt(C.x_l + tr), C.r_c)[::5]


if __name__ == "__main__":
    main()
