"""BOLT-G study: the BoltGuide options S and R and the BoltHold arm, on BAL-05's rail model.

    python -m px2_twin.sims.bolt.guide_g_study [preset] [out_prefix]

Default preset frozen_2026_11_29 (BAL-05's basis, so the walls-drawn numbers of docs/ballistics/bolt_rail.md are the
'today' column); out_prefix docs/ballistics/bolt_guide_g -> .txt and .json.

1. String clearance to the guide along the shot (free string z at the nock, plan path from BAL-08), to the string on
   the carriage while cocking (z_C 19.389 -> z_B 25.389), for today's mesh and the two options.
2. Rail re-run (BAL-05 `rail.pitch_run`, taut string, walls cut: neither option puts anything under the string),
   both slack bounds, mu 0.1 / 0.2 / 0.3 (floor, string face, foot), the three bolts, with the BoltHold foot; BAL-03
   rerun with the floor and foot friction as a drag (bolt speed). S and R share the floor line, the string coupling
   and the foot, so one run covers both (the trough radius is outside the x-z model).
3. Sensitivity (B250, mu 0.2, both bounds): no hold-down, preload 0.75 / 3 N, foot 0.15 mm over the tang (dx 17.5),
   foot further forward (dx 21), stop gap 0.05 / 0.30, string-face mu 0.02 / 0.3, string EA 150 / 600 kN.
4. Guide bar: section, stiffness between the tabs, sag under the floor force peak at its place.
Everything simulated on assumed inputs (as BAL-05); single process.
"""
from __future__ import annotations

import json
import math
import sys
import time
import numpy as np

from px2_twin.sims.bolt.guide_g import (D_FRONT, D_REAR, FOOT_DX, FOOT_GAP, FOOT_K_N_PER_MM, FOOT_P0_N, ZONE_B_X,
                                        carriage_string_clearance, hold_down, profile, section_inertia, string_clearance)
from px2_twin.sims.bolt.rail import bolt_body, history_from_bal03, pitch_run
from px2_twin.sims.bolt.rail_study import K_CONTACT, SLACK_BOUNDS, Chain, binned, tension_of

MUS = (0.1, 0.2, 0.3)
TAB_X = (-167.10, -35.67)  # tab centres (CAD mesh: x -168.62..-165.57 and -37.20..-34.14)
E_6061 = 69000.0
Z_CORD_CARRIAGE = 25.3888  # CAR-W: cord centre z_C 19.3888 on the no-sliding seat -> z_B
DRY_FIRE_NOCK_X = -27.137  # DRY-PAST case C, EA 300 kN, nock at the bow's first stop (the farthest of a, b, C)
BRACE_X = -42.65  # string at brace (CAR-W C6, DRY-PAST): the carriage holds the string only behind it


def run_case(C, b, body, sh, cpl, zs, mu, sb, spring, mu_nock=None):
    mu_n = mu if mu_nock is None else mu_nock
    return pitch_run(body, sh, zs, C.x_r0, C.trough, spring, mu, mu_n, k_c=K_CONTACT, dt_us=1.0, record_every=1,
                     slack=sb, **cpl)


def two_pass(C, b, mu, sb, spring_of, mu_nock=None, EA=None):
    """First pass on the frictionless shot, drag from its floor and foot force, BAL-03 rerun, second pass."""
    m = b.mass_g()
    body = bolt_body(b)
    Ck = C if EA is None else _with_EA(C, EA)
    r0 = Ck.shot(m, rail_mu=0.0)
    s0 = r0.history["s_mm"][0]
    sh0 = history_from_bal03(r0, m)
    zs = C.zs("cut")
    sp = spring_of(mu)
    pr1 = run_case(Ck, b, body, sh0, Ck.coupling(*tension_of(r0), "cut"), zs, mu, sb, sp, mu_nock)
    xN, yN = binned(np.array(pr1.hist["travel_mm"]), np.array(pr1.hist["N_floor_N"]) + np.array(pr1.hist["spring_N"]))

    def drag(s_mm, contact):
        return mu * float(np.interp(s0 - s_mm, xN, yN)) if contact else 0.0

    r1 = Ck.shot(m, drag=drag, rail_mu=0.0)
    sh1 = history_from_bal03(r1, m, drag_bolt=lambda x: mu * float(np.interp(x, xN, yN)))
    pr2 = run_case(Ck, b, body, sh1, Ck.coupling(*tension_of(r1), "cut"), zs, mu, sb, sp, mu_nock)
    return r0, r1, pr1, pr2


class _with_EA:
    """The chain with another string EA (sensitivity only; BAL-05 section 4b band)."""

    def __init__(self, C, EA):
        self._C, self.fields = C, C.family.fields(EA)

    def __getattr__(self, k):
        return getattr(self._C, k)

    def shot(self, m_g, drag=None, rail_mu=None, dt_us=0.5):
        from px2_twin.sims.shot_dynamics.model import simulate
        kw = {} if rail_mu is None else {"rail_mu": rail_mu}
        return simulate(self.fields, m_g, self._C.E_shot, self._C.x_l, record_every_us=1.0, drag=drag, dt_us=dt_us, **kw)


def pr_row(pr) -> dict:
    return {"front_lift_mm": pr.max_gap_front_mm, "rear_lift_mm": pr.max_gap_rear_mm, "theta_exit_deg": pr.theta_exit_deg,
            "theta_guide_deg": pr.theta_guide_deg, "theta_dot_guide_dps": pr.theta_dot_guide_dps,
            "W_floor_J": pr.W_floor_J, "N_floor_peak_N": pr.N_floor_peak_N, "foot_peak_N": pr.spring_peak_N,
            "tang_root_MPa": pr.tang_root_stress_MPa, "face_margin_mm": pr.face_margin_min_mm,
            "N_peak_travel_mm": _peak_travel(pr)}


def _peak_travel(pr) -> float:
    n = np.array(pr.hist["N_floor_N"])
    return float(np.array(pr.hist["travel_mm"])[int(np.argmax(n))]) if len(n) else math.nan


def main(argv: list[str]) -> None:
    args = [a for a in argv if not a.startswith("--")]
    preset = args[0] if args else "frozen_2026_11_29"
    out = args[1] if len(args) > 1 else "docs/ballistics/bolt_guide_g"
    quick = "--quick" in argv
    t_start = time.time()
    C = Chain(preset, guide="2026-11-30")  # BOLT-G's record: the part it redesigned
    g = C.guide
    res: dict = {"preset": preset, "provenance": "simulated on assumed inputs (BAL-05 rail model); geometry from CAD "
                 "(2026-11-30_v1 BoltGuide mesh) and BOLT-G design values (assumed)",
                 "chain": {"x_latched": C.x_l, "x_rear_face": C.x_r0, "E_shot_J": C.E_shot,
                           "trough": [g["rear_x"], g["front_x"], g["bottom_z0"], g["bottom_slope"]]},
                 "design": {"zone_B_x": ZONE_B_X, "lid_rear": D_REAR, "lid_front": D_FRONT, "foot_dx": FOOT_DX,
                            "foot_gap": FOOT_GAP, "foot_P0_N": FOOT_P0_N, "foot_k_N_per_mm": FOOT_K_N_PER_MM}}
    L: list[str] = []
    p = L.append
    p(f"BOLT-G guide study, preset {preset}. Frame B, mm, N, J, deg. simulated on assumed inputs.")
    p(f"Chain: latched string x {C.x_l:.3f}, tang rear face {C.x_r0:.3f}, E_shot {C.E_shot:.3f} J; floor z "
      f"{g['bottom_z0']:.4f} + {g['bottom_slope']:.6f} x, guide x {g['rear_x']:.2f}..{g['front_x']:.2f}.")

    # ---------------------------------------------------------------- 1. clearances
    profs = {"today": C.gc, "S": profile("S", g), "R": profile("R", g)}
    p("\n## 1. String clearance to the guide (string centre z minus the lowest centre z that clears; Ø3 CAD string)")
    cl = {}
    xs = np.arange(g["rear_x"] + 0.05, g["front_x"], 0.5)
    for k, pf in profs.items():
        shot = string_clearance(pf, C.x_l, C.st_tr, C.zs_cut, C.a, C.r_c, C.tgt)
        cocking = carriage_string_clearance(pf, Z_CORD_CARRIAGE, xs[xs <= BRACE_X + 1.5])
        zoneA = carriage_string_clearance(pf, 25.389, xs[xs < ZONE_B_X - 1.5])
        cl[k] = {"shot": shot, "cocking": cocking, "past_brace_zone_A": zoneA}
        p(f"{k:5s} shot (free string at the nock, walls not lifting it): {shot['min_clearance_mm']:+.3f} at travel "
          f"{shot['at_travel_mm']}, {shot['at_xy_B']}; cocking and brace (cord z {Z_CORD_CARRIAGE}, x <= {BRACE_X + 1.5}): "
          f"{cocking['min_clearance_mm']:+.3f} at {cocking['at_xy_B']}; string at the plane over zone A: "
          f"{zoneA['min_clearance_mm']:+.3f} at {zoneA['at_xy_B']}")
    cl["zone_B_to_dry_fire_string_front_mm"] = ZONE_B_X - (DRY_FIRE_NOCK_X + 1.5)
    p(f"zone B start x {ZONE_B_X} vs the dry-fire string front at the nock (x {DRY_FIRE_NOCK_X} + 1.5): "
      f"{cl['zone_B_to_dry_fire_string_front_mm']:.2f} mm")
    res["clearance"] = cl

    # ---------------------------------------------------------------- 4. guide bar
    p("\n## 4. Guide bar between the tabs (6061-T6 E 69 GPa; tabs at x -167.10 / -35.67, simply supported)")
    bar = {}
    for k in ("today", "S", "R"):
        pf = profile(k, g)
        secA = section_inertia(pf, -100.0)
        bar[k] = {"zone_A_x-100": secA}
        p(f"{k:5s} section at x -100: A {secA['A_mm2']:.2f} mm2, I {secA['I_mm4']:.2f} mm4")
    res["bar"] = bar

    # ---------------------------------------------------------------- 2. rail re-run
    p("\n## 2. Rail re-run, options S and R (same floor line, no wall under the string, BoltHold foot "
      f"P0 {FOOT_P0_N} N, {FOOT_K_N_PER_MM} N/mm, {FOOT_DX} mm ahead of the rear face, stop {FOOT_GAP} over the tang)")
    p("bolt  mu  slack  v0 (frictionless)  v  dv  | front lift  rear lift  theta exit  theta guide (rate)  "
      "W floor+foot  N floor peak (travel)  foot peak  tang root")
    rows = []
    bolts = C.bolts if not quick else [b for b in C.bolts if b.id == "B250"]
    for b in bolts:
        spring_of = lambda mu, b=b: hold_down(C.trough, C.x_r0, b.od, b.h, mu)  # noqa: E731
        for mu in (MUS if not quick else (0.2,)):
            for sb in SLACK_BOUNDS:
                r0, r1, pr1, pr2 = two_pass(C, b, mu, sb, spring_of)
                row = {"bolt": b.id, "mu": mu, "slack": sb, "v0": r0.v_bolt_mps, "v": r1.v_bolt_mps,
                       "dv": r1.v_bolt_mps - r0.v_bolt_mps, "KE0": r0.KE_bolt_J, "KE": r1.KE_bolt_J,
                       "residual_J": r1.energy_residual_max_J, **pr_row(pr2)}
                rows.append(row)
                p(f"{b.id}  {mu:.1f}  {sb:4s}  {row['v0']:7.3f}  {row['v']:7.3f}  {row['dv']:+.3f}  | "
                  f"{row['front_lift_mm']:6.3f}  {row['rear_lift_mm']:6.3f}  {row['theta_exit_deg']:+.3f}  "
                  f"{row['theta_guide_deg']:+.3f} ({row['theta_dot_guide_dps']:+.0f}/s)  {row['W_floor_J'] * 1e3:6.1f} mJ  "
                  f"{row['N_floor_peak_N']:5.2f} ({row['N_peak_travel_mm']:.1f})  {row['foot_peak_N']:.2f}  "
                  f"{row['tang_root_MPa']:.0f}", )
                print(b.id, mu, sb, round(row["dv"], 3), round(row["front_lift_mm"], 3), round(row["rear_lift_mm"], 3),
                      flush=True)
    res["rail"] = rows

    # sag under the floor force peak (static, at its place), worst row: between the tabs simply supported, beyond
    # them a cantilever from the nearer tab (zone A section throughout: the lower bound on stiffness)
    w = max(rows, key=lambda r: r["N_floor_peak_N"])
    x_pk = min(C.x_r0 + w["N_peak_travel_mm"] + 18.0, g["front_x"])  # the shaft's rear floor contact (assumed)
    Lb = TAB_X[1] - TAB_X[0]
    for k in ("today", "S", "R"):
        I = bar[k]["zone_A_x-100"]["I_mm4"]
        P = w["N_floor_peak_N"]
        if TAB_X[0] <= x_pk <= TAB_X[1]:
            a1, b1 = x_pk - TAB_X[0], TAB_X[1] - x_pk
            sag, M = P * a1 ** 2 * b1 ** 2 / (3.0 * E_6061 * I * Lb), P * a1 * b1 / Lb
        else:
            a1 = x_pk - TAB_X[1] if x_pk > TAB_X[1] else TAB_X[0] - x_pk
            sag, M = P * a1 ** 3 / (3.0 * E_6061 * I), P * a1
        bar[k]["sag_at_peak_mm"] = sag
        bar[k]["sag_mid_per_N_mm"] = Lb ** 3 / (48.0 * E_6061 * I)
        bar[k]["stress_at_peak_MPa"] = M * bar[k]["zone_A_x-100"]["c_bottom_mm"] / I
    bar["peak"] = {"N": w["N_floor_peak_N"], "x_B": x_pk, "row": f"{w['bolt']} mu {w['mu']} {w['slack']}"}
    p(f"floor force peak {w['N_floor_peak_N']:.2f} N at x {x_pk:.1f} ({w['bolt']} mu {w['mu']} {w['slack']}): sag today "
      f"{bar['today']['sag_at_peak_mm'] * 1e3:.2f} um, S {bar['S']['sag_at_peak_mm'] * 1e3:.2f} um, R "
      f"{bar['R']['sag_at_peak_mm'] * 1e3:.2f} um; mid-span sag per N: today {bar['today']['sag_mid_per_N_mm'] * 1e3:.1f}, "
      f"S {bar['S']['sag_mid_per_N_mm'] * 1e3:.1f}, R {bar['R']['sag_mid_per_N_mm'] * 1e3:.1f} um/N")

    # ---------------------------------------------------------------- 3. sensitivity
    p("\n## 3. Sensitivity, B250, mu 0.2 (both bounds): front lift / rear lift / theta exit / dv")
    b = [x for x in C.bolts if x.id == "B250"][0]
    base = lambda mu, **kw: hold_down(C.trough, C.x_r0, b.od, b.h, mu, **kw)  # noqa: E731
    cases = [("base", lambda mu: base(mu), {}),
             ("no hold-down", lambda mu: None, {}),
             ("P0 0.75 N", lambda mu: base(mu, p0=0.75), {}),
             ("P0 3.0 N", lambda mu: base(mu, p0=3.0), {}),
             ("foot over the tang (dx 17.5, stop 0.15 under the tang top: bears 0.15)", lambda mu: base(mu, dx=17.5, gap=-0.15), {}),
             ("foot dx 21", lambda mu: base(mu, dx=21.0), {}),
             ("stop gap 0.05", lambda mu: base(mu, gap=0.05), {}),
             ("stop gap 0.30", lambda mu: base(mu, gap=0.30), {}),
             ("string-face mu 0.02", lambda mu: base(mu), {"mu_nock": 0.02}),
             ("string-face mu 0.3", lambda mu: base(mu), {"mu_nock": 0.3}),
             ("string EA 150 kN", lambda mu: base(mu), {"EA": 150e3}),
             ("string EA 600 kN", lambda mu: base(mu), {"EA": 600e3})]
    if quick:
        cases = cases[:2]
    sens = []
    for name, sp, kw in cases:
        for sb in SLACK_BOUNDS:
            r0, r1, pr1, pr2 = two_pass(C, b, 0.2, sb, sp, **kw)
            row = {"case": name, "slack": sb, "dv": r1.v_bolt_mps - r0.v_bolt_mps, "v": r1.v_bolt_mps, **pr_row(pr2)}
            sens.append(row)
            p(f"{name:62s} {sb:4s} {row['front_lift_mm']:6.3f} / {row['rear_lift_mm']:6.3f} / {row['theta_exit_deg']:+.3f} / "
              f"{row['dv']:+.3f} (v {row['v']:.3f}, foot peak {row['foot_peak_N']:.2f} N)")
            print(name, sb, round(row["front_lift_mm"], 3), flush=True)
    res["sensitivity"] = sens
    res["run_time_s"] = time.time() - t_start
    p(f"\nrun time {res['run_time_s']:.0f} s")
    with open(out + ".txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    with open(out + ".json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else str(o))
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
