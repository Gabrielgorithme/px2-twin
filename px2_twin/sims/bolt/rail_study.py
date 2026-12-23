"""BAL-05 study: the bolt on the rail, walls as drawn and walls cut, mu 0.1 / 0.2 / 0.3, the three BAL-08 bolts.

    python -m px2_twin.sims.bolt.rail_study [preset] [out.txt] [--dt-us 1.0]

Chain: draw_force, latch_contact, shot_energy and the bolt plugin on the preset (string at the nock, guide and spring
reads, nock, energy); BAL-03's time-domain shot on the BAL-08 nock for each bolt (force on the bolt, string tension);
`rail.wall_support` along the stroke (string on the wall tops); `rail.pitch_run` (bolt z and pitch on the trough);
BAL-03 rerun with the wall and floor friction as a drag on the nock (bolt speed); `rail.flex` (buckling, frequency,
tang stress) over bolt masses, materials and diameters. Single process, about 3 min on Winder.
Everything `simulated` on `assumed` inputs; the friction coefficients, the spring stiffness and the contact stiffness
are `assumed` (sources in docs/ballistics/bolt_rail.md).
"""
from __future__ import annotations

import math
import sys
import time
from dataclasses import replace

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.bolt.design import (GRAIN_G, STRING_R, STRING_Z_CAD_SKETCH, GuideClearance, bolts_from, length_for_mass,
                                       load_designs, read_guide, string_z_at_nock)
from px2_twin.sims.bolt.rail import (Spring, TautString, Trough, bolt_body, flex, history_from_bal03, pitch_run, string_leg_U,
                                     wall_support)
from px2_twin.sims.bolt.sim import SIM as BOLT
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import EA_NOMINAL_N, simulate
from px2_twin.sims.shot_energy.masses import latest_cad_export
from px2_twin.sims.shot_energy.sim import SIM as SHOT

MUS = (0.1, 0.2, 0.3)
MU_AL_AL_DRY = 1.0  # bare aluminium bolt on the 6061 trough, dry (assumed, handbook order); sensitivity only
K_SPRING = 5.0  # N/mm, BoltSpring stiffness at the hump (assumed; the part's thickness is not read)
K_CONTACT = 1e4  # N/mm per floor contact (penalty; assumed; halved / doubled in the convergence block)
PRELOADS = (0.0, 0.5, 1.0, 2.0, 5.0, 10.0)
MU_NOCK_SWEEP = (0.0, 0.02, 0.05, 0.1, 0.2, 0.3)  # string on the tang face (assumed; audit BAL-05.1 F2)
# BAL-03's power string goes slack (tension 0) for 7-9 mm after the snap; the taut-string law does not hold there and
# the cord's z at the nock is not determined by the massless model. Both bounds are run (audit BAL-05.3 F1):
# hold = the cord stays where it last touched the face; rest = it follows its rest z (rail.pitch_run docstring).
SLACK_BOUNDS = ("hold", "rest")
SLACK_T_N = 1.0  # N, one half: at or below it the string counts as slack (assumed; BAL-03 gives exactly 0 when slack)
RHO_LIN = 7.07e-6 * 970.0 * 0.7  # kg/m, Ø3 Dyneema-class cord: section x UHMWPE 970 kg/m3 x fill 0.7 (assumed)
EA_BAND = (150e3, 300e3, 600e3)  # string EA, N (assumed band, BAL-02 section 1 item 4; audit BAL-05.1 F4)


class Chain:
    """guide: "today" (BOLT-GUIDE-REAL, the default) cuts the BoltGuide from today's CAD export (`guide_real`);
    "2026-11-30" is the old part, for reproducing docs/ballistics/bolt_rail* and bolt_guide_g* only."""

    def __init__(self, preset: str, guide: str = "today"):
        if guide not in ("today", "2026-11-30"):
            raise ValueError(f"guide must be 'today' or '2026-11-30', not {guide!r}")
        t0 = time.time()
        self.design, self.cad = load_preset(preset), load_snapshot()
        df, _ = DRAW.run(self.design, self.cad, {})
        lc = TwinEngine().run(self.design, self.cad, targets=["latch_contact"], preset_name=preset).sims["latch_contact"]
        se, _ = SHOT.run(self.design, self.cad, {"draw_force": df, "latch_contact": lc})
        res, _ = BOLT.run(self.design, self.cad, {"draw_force": df, "latch_contact": lc, "shot_energy": se})
        self.df, self.se, self.res = df, se, res
        self.doc = load_designs()
        self.bolts = bolts_from(self.doc)
        self.exp = latest_cad_export()
        if guide == "today":
            from px2_twin.sims.bolt import guide_real

            real = guide_real.load()
            self.guide, self.gc = real.as_read_guide(), guide_real.RealClearance(real)
        else:
            self.guide, self.gc = read_guide(self.exp), GuideClearance(self.exp)
        nk = res.nock
        self.x_l = float(se.latched_string_x_B)
        self.x_r0 = nk.rear_face_x_B
        self.a = 0.5 * nk.thickness_mm
        self.r_c = nk.plan_end_radius_mm
        self.kink = nk.kink_y_equivalent_B
        self.len_kink = nk.nut_kink_y_B
        self.E_shot = res.rows[0].E_shot_J
        g = self.guide
        self.trough = Trough(g["rear_x"], g["front_x"], g["bottom_z0"], g["bottom_slope"])
        xs = np.array([p.string_x_B for p in df.points]); ty = np.array([p.primary_tangent_xy for p in df.points])
        o = np.argsort(xs)
        self._tx, self._ty = xs[o], ty[o]
        san = res.string_at_nock
        self.st_tr = np.array([q.stroke_mm for q in san])
        self.st_axis = np.array([q.axis_z_B for q in san])
        self.zs_drawn = np.array([q.z_band_B[0] for q in san])
        self.zs_cut = np.array([q.z_band_walls_cut_B[0] for q in san])
        if guide == "today":  # the plugin's axis and walls-drawn z are on the old part
            xr = self.x_l + self.st_tr + STRING_R
            self.st_axis = self.trough.z(xr) + 0.5 * self.bolts[0].od
            self.zs_drawn = np.array([max(z, string_z_at_nock(self.gc, x, self.a, self.tgt(x - STRING_R), self.r_c)[0])
                                      for x, z in zip(xr, self.zs_cut)])
        self.t_setup = time.time() - t0
        t0 = time.time()
        self.family = solve_family(self.design, self.cad, self.kink, self.len_kink)
        self.fields = self.family.fields(EA_NOMINAL_N)
        self.t_family = time.time() - t0
        self._walls()

    def tgt(self, x: float) -> np.ndarray:
        return np.array([np.interp(x, self._tx, self._ty[:, 0]), np.interp(x, self._tx, self._ty[:, 1])])

    def _walls(self):
        rows = []
        for tr in self.st_tr:
            x = self.x_l + tr
            if tr <= 1e-9:  # on the nut
                rows.append(dict(z_nock=self.zs_drawn[0], slope=0.0, n_per_T=0.0, support_xy=None, leg_mm=math.nan))
                continue
            rows.append(wall_support(self.gc, x + STRING_R, self.a, self.tgt(x), self.r_c, STRING_Z_CAD_SKETCH))
        self.walls = rows
        self.n_per_T = np.array([r["n_per_T"] for r in rows])
        # string leg from the nock to the cam tangent point (whole half), and the span to the wall support
        self.U = np.array([string_leg_U(self.x_l + tr + STRING_R, self.a, self.tgt(self.x_l + tr), self.r_c)
                           for tr in self.st_tr])
        self.u_sup = np.array([r["u_support"] if r.get("u_support") else math.nan for r in rows])

    def coupling(self, trT: np.ndarray, T: np.ndarray, case: str, swapped: bool = False) -> dict:
        """String-tang coupling in z (audits BAL-05.1 F1, BAL-05.2 F1): the string at the nock as a massless taut
        cord, `rail.TautString`. Walls cut: 2T/U both ways. Walls as drawn: held below its rest z on the wall tops,
        the cord wraps the wall top at u, 2T/u; lifted above them, the whole leg pulls toward the free z (the walls-cut
        z), 2T(z_free - z_n)/U. swapped=True: the linear law of submission 2 (2T/U below the rest z, 2T/u above it),
        kept only to show what audit BAL-05.2 F1 changed."""
        st, U, us = self.st_tr, self.U, self.u_sup
        D = np.maximum(self.zs_drawn - self.zs_cut, 0.0)

        def two_T(tr: float) -> float:
            return 2.0 * float(np.interp(tr, trT, T))

        def U_of(tr: float) -> float:
            return float(np.interp(tr, st, U))

        def u_of(tr: float) -> float:
            i = min(int(np.searchsorted(st, tr)), len(st) - 1)
            return float(us[i]) if math.isfinite(us[i]) else math.nan

        def D_of(tr: float) -> float:
            return float(np.interp(tr, st, D))

        if case != "drawn":
            return dict(law=TautString(two_T, U_of), slack_T_N=SLACK_T_N)
        if swapped:
            return dict(k_up=lambda tr: two_T(tr) / U_of(tr),
                        k_down=lambda tr: two_T(tr) / max(u_of(tr) if math.isfinite(u_of(tr)) else U_of(tr), 1.0))
        return dict(law=TautString(two_T, U_of, u_of, D_of), slack_T_N=SLACK_T_N)

    def zs(self, case: str):
        arr = self.zs_drawn if case == "drawn" else self.zs_cut
        tr = self.st_tr
        return lambda x: float(np.interp(x, tr, arr))

    def shot(self, m_g: float, drag=None, rail_mu: float | None = None, dt_us: float = 0.5):
        kw = {} if rail_mu is None else {"rail_mu": rail_mu}
        return simulate(self.fields, m_g, self.E_shot, self.x_l, record_every_us=1.0, drag=drag, dt_us=dt_us, **kw)


def tension_of(r) -> tuple[np.ndarray, np.ndarray]:
    h = r.history
    s = np.array(h["s_mm"]); T = np.array(h["Tp_N"])
    tr = s[0] - s
    # before the first brace crossing only (travel rising)
    k = int(np.argmax(tr)) + 1
    return tr[:k], T[:k]


def binned(x: np.ndarray, y: np.ndarray, width: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    if len(x) == 0:
        return np.array([0.0, 1.0]), np.array([0.0, 0.0])
    edges = np.arange(0.0, x.max() + width, width)
    idx = np.digitize(x, edges)
    xc, yc = [], []
    for i in range(1, len(edges) + 1):
        m = idx == i
        if m.any():
            xc.append(float(x[m].mean())); yc.append(float(y[m].mean()))
    return np.array(xc), np.array(yc)


def main(argv: list[str]) -> None:
    args = [a for a in argv if not a.startswith("--")]
    preset = args[0] if args else "frozen_2026_11_29"
    out = args[1] if len(args) > 1 else f"docs/ballistics/bolt_rail_{preset}.txt"
    dt_pitch = 1.0
    if "--dt-us" in argv:
        dt_pitch = float(argv[argv.index("--dt-us") + 1])
    t_start = time.time()
    C = Chain(preset, guide="2026-11-30")  # this study's record is on the part of that day
    L: list[str] = []
    p = L.append
    p(f"BAL-05 bolt on the rail, preset {preset}. Frame B, mm, N, J, deg. simulated on assumed inputs; mu, spring and "
      "contact stiffness assumed.")
    p(f"Chain: latched string x {C.x_l:.3f}, tang rear apex {C.x_r0:.3f}, nock kink {C.kink:.3f}, string-length kink "
      f"{C.len_kink:.4f}, E_shot {C.E_shot:.3f} J (bolt plugin / STR-11), EA {EA_NOMINAL_N / 1e3:.0f} kN. BAL-03 dt 0.5 us; "
      f"pitch dt {dt_pitch} us; floor contact {K_CONTACT:.0e} N/mm; BoltSpring k {K_SPRING} N/mm (assumed).")
    g = C.guide
    p(f"Trough: x {g['rear_x']:.2f} to {g['front_x']:.2f}, bottom z {g['bottom_z0']:.4f} + {g['bottom_slope']:.6f} x, R "
      f"{g['trough_R']:.3f}; wall tops {g['wall_top_min']:.2f} to {g['wall_top_max']:.2f}. BoltSpring hump "
      f"({C.res.spring_hump_xz_B[0]:.2f}, {C.res.spring_hump_xz_B[1]:.2f}); string plane z {STRING_Z_CAD_SKETCH}.")

    # ---------------------------------------------------------------- 1. string on the wall tops (geometry)
    p("\n## 1. String on the BoltGuide wall tops, walls as drawn (geometry; walls cut: no contact)")
    p("travel  z_nock  plugin_z  slope    2sin(th)  support (x, y)        leg to cam")
    zg_plugin = [q.z_guide_B for q in C.res.string_at_nock]
    dev = 0.0
    for i, (tr, w) in enumerate(zip(C.st_tr, C.walls)):
        zp = zg_plugin[i]
        if zp is not None and w["support_xy"] is not None:
            dev = max(dev, abs(w["z_nock"] - zp))
        if tr in (0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 7.5, 10.0) or i % 40 == 0 or i == len(C.st_tr) - 1:
            sx = "-" if w["support_xy"] is None else f"({w['support_xy'][0]:8.2f}, {w['support_xy'][1]:5.2f})"
            p(f"{tr:7.2f} {w['z_nock']:7.3f} {zp if zp is not None else float('nan'):8.3f} {w['slope']:.5f} {w['n_per_T']:.5f}  "
              f"{sx:22s} {w['leg_mm']:7.1f}")
    p(f"largest |z_nock - plugin z_guide| where lifted: {dev:.4f} mm (same geometry, recomputed)")
    i1 = int(np.argmax(C.n_per_T > 0))
    p(f"first station with wall contact: travel {C.st_tr[i1]:.2f} mm; 2 sin(theta) over the stroke "
      f"{C.n_per_T[C.n_per_T > 0].min():.4f} to {C.n_per_T.max():.4f}")

    # ---------------------------------------------------------------- 2. per bolt
    rows_speed = []
    rows_pitch = []
    detail = []
    for b in C.bolts:
        m = b.mass_g()
        body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0)  # frictionless reference
        rn = C.shot(m)  # BAL-03 as merged (rail mu 0.2 x m g)
        trT, T = tension_of(r0)
        s0 = r0.history["s_mm"][0]
        tr_max = float(C.st_tr[-1])
        T_of = lambda x, trT=trT, T=T: float(np.interp(x, trT, T))  # noqa: E731
        n_of = lambda x: float(np.interp(x, C.st_tr, C.n_per_T))  # noqa: E731
        sh0 = history_from_bal03(r0, m)
        cpl = {cs: C.coupling(trT, T, cs) for cs in ("drawn", "cut")}
        detail.append(f"\n### {b.id} ({b.material}, {b.length:.1f} mm, {m:.3f} g = {m / GRAIN_G:.1f} gr; CoM {body.xi_g:.1f} "
                      f"from the rear face, I_g {body.I_g:.0f} g mm^2)")
        detail.append(f"BAL-03 frictionless: v {r0.v_bolt_mps:.3f} m/s, KE {r0.KE_bolt_J:.3f} J, exit {r0.t_exit_ms:.3f} ms; "
                      f"as merged (rail mu 0.2 x m g): v {rn.v_bolt_mps:.3f}, KE {rn.KE_bolt_J:.3f}; residual "
                      f"{r0.energy_residual_J:.2e} J; peak F on the bolt {sh0.F.max():.0f} N")
        for case in ("drawn", "cut"):
            zs = C.zs(case)
            for mu, sb in [(mu_, sb_) for mu_ in MUS + ((MU_AL_AL_DRY,) if case == "drawn" else ()) for sb_ in SLACK_BOUNDS]:
                mu_w = min(mu, 0.3)  # string on the wall: the 0.1-0.3 band; the Al-Al value is the bolt's only
                spring = Spring(C.res.spring_hump_xz_B[0], C.res.spring_hump_xz_B[1], K_SPRING, mu)
                pr1 = pitch_run(body, sh0, zs, C.x_r0, C.trough, spring, mu, mu_w, k_c=K_CONTACT, dt_us=dt_pitch,
                                record_every=1, slack=sb, **cpl[case])
                xN, yN = binned(np.array(pr1.hist["travel_mm"]), np.array(pr1.hist["N_floor_N"]) +
                                np.array(pr1.hist["spring_N"]))
                wall_on = case == "drawn"

                def drag(s_mm, contact, mu=mu, mu_w=mu_w, xN=xN, yN=yN, wall_on=wall_on, s0=s0):
                    tr = s0 - s_mm
                    d = 0.0
                    if wall_on and 0.0 < tr <= tr_max:
                        d += mu_w * n_of(tr) * T_of(tr)
                    if contact:
                        d += mu * float(np.interp(tr, xN, yN))
                    return d

                r1 = C.shot(m, drag=drag, rail_mu=0.0)
                sh1 = history_from_bal03(r1, m, drag_bolt=lambda x, xN=xN, yN=yN, mu=mu: mu * float(np.interp(x, xN, yN)))
                # the second pass takes the string tension (and so the slack windows) from the same BAL-03 run as F
                pr2 = pitch_run(body, sh1, zs, C.x_r0, C.trough, spring, mu, mu_w, k_c=K_CONTACT, dt_us=dt_pitch,
                                record_every=1, slack=sb, **C.coupling(*tension_of(r1), case))
                # wall friction work, as applied
                h = r1.history
                tt = np.array(h["t_s"]); ss = np.array(h["s_mm"]); vn = np.abs(np.array(h["v_nock_mps"]))
                trr = s0 - ss
                wd = np.array([mu_w * n_of(x) * T_of(x) if (wall_on and 0.0 < x <= tr_max) else 0.0 for x in trr])
                W_wall = float(np.trapezoid(wd * vn, tt)) if hasattr(np, "trapezoid") else float(np.trapz(wd * vn, tt))
                rows_speed.append((b.id, case, mu, sb, r0.v_bolt_mps, r1.v_bolt_mps, r0.KE_bolt_J, r1.KE_bolt_J, W_wall,
                                   pr1.W_floor_J, pr2.W_floor_J, r1.energy_residual_max_J, mu * m * 1e-3 * 9.80665 * tr_max * 1e-3))
                rows_pitch.append((b.id, case, mu, sb, pr2))
                print(b.id, case, mu, sb, f"{r1.v_bolt_mps:.3f}", f"{pr2.max_gap_front_mm:.3f}", f"{pr2.max_gap_rear_mm:.3f}", flush=True)
        # spring preload proposal and the no-spring case, mu 0.2
        for case, sb in [(cs, sb_) for cs in ("drawn", "cut") for sb_ in SLACK_BOUNDS]:
            zs = C.zs(case)
            pr_ns = pitch_run(body, sh0, zs, C.x_r0, C.trough, None, 0.2, 0.2, k_c=K_CONTACT, dt_us=dt_pitch, slack=sb,
                              **cpl[case])
            pr_n0 = pitch_run(body, sh0, zs, C.x_r0, C.trough, None, 0.2, 0.0, k_c=K_CONTACT, dt_us=dt_pitch)
            pr_rg = pitch_run(body, sh0, zs, C.x_r0, C.trough, None, 0.2, 0.2, k_c=K_CONTACT, dt_us=dt_pitch)
            detail.append(f"{case:5s} slack {sb}: rigid-string bound, mu 0.2, no spring: front lift {pr_rg.max_gap_front_mm:.3f}, rear "
                          f"{pr_rg.max_gap_rear_mm:.3f}, pitch at exit {pr_rg.theta_exit_deg:+.3f} deg")
            detail.append(f"{case:5s} slack {sb}: compliant string, mu 0.2, no spring: front lift {pr_ns.max_gap_front_mm:.3f}, rear lift "
                          f"{pr_ns.max_gap_rear_mm:.3f}, pitch at exit {pr_ns.theta_exit_deg:+.3f} deg "
                          f"({pr_ns.theta_dot_exit_dps:+.0f} deg/s), at guide exit {pr_ns.theta_guide_deg:+.3f}; "
                          f"string-tang friction 0: front {pr_n0.max_gap_front_mm:.3f}, rear {pr_n0.max_gap_rear_mm:.3f}, "
                          f"exit {pr_n0.theta_exit_deg:+.3f} deg")
            # preload: spring lowered so it bears on the tang at rest with P0
            xh, zh = C.res.spring_hump_xz_B
            xi_h = xh - C.x_r0
            top0 = (C.trough.z(xh) + 0.5 * b.od + 0.5 * b.h) if xi_h < b.lt else math.nan
            pre = []
            for P0 in PRELOADS:
                sp = Spring(xh, top0 - P0 / K_SPRING, K_SPRING, 0.2) if P0 > 0 else Spring(xh, zh, K_SPRING, 0.2)
                pr = pitch_run(body, sh0, zs, C.x_r0, C.trough, sp, 0.2, 0.2, k_c=K_CONTACT, dt_us=dt_pitch, slack=sb,
                               **cpl[case])
                pre.append(f"P0 {P0:4.1f} N: gap max front {pr.max_gap_front_mm:.3f} rear {pr.max_gap_rear_mm:.3f}, first "
                           f"lift at {pr.lift_travel_mm if pr.lift_travel_mm is not None else float('nan'):.2f} mm, spring "
                           f"peak {pr.spring_peak_N:.1f} N, floor friction {pr.W_floor_J * 1e3:.1f} mJ")
            detail.append(f"{case:5s} slack {sb}: spring lowered onto the tang (hump x {xh:.2f}, tang top at rest {top0:.3f}; drawn "
                          f"{zh:.3f}), k {K_SPRING} N/mm, mu 0.2, compliant string:")
            detail.extend("    " + s for s in pre)

    p("\n## 2. Bolt speed with the friction (BAL-03 rerun with the drag on the nock; second pass of the coupling)")
    p("slack: the bound on the string's z while BAL-03's string is slack (hold / rest; section 3e).")
    p("bolt  walls  mu  slack  v_frictionless  v      dv     KE0     KE     dKE    W_wall  W_floor(1st/2nd pass)  "
      "residual   (m g mu over the stroke)")
    for (bid, case, mu, sb, v0, v1, k0, k1, ww, wf1, wf2, res, mg) in rows_speed:
        p(f"{bid}  {case:5s} {mu:.1f}  {sb:4s}  {v0:7.3f}       {v1:7.3f} {v1 - v0:+.3f}  {k0:6.3f}  {k1:6.3f} {k1 - k0:+.3f}  "
          f"{ww:6.3f}  {wf1:6.3f} / {wf2:6.3f}         {res:+.1e}   ({mg:.4f})")

    p("\n## 3. Bolt on the trough (pitch model, second pass, taut string at the nock (rail.TautString: 2T/U where "
      "nothing carries it; walls as drawn: 2T/u held below the wall tops, the leg toward the free z above them), capped "
      "at mu_nock F, contact point with slip memory); BoltSpring as drawn (k assumed); string-tang "
      "friction mu_nock = mu (1.0 row: string 0.3). slack: hold / rest, the two bounds on the string's z while "
      "BAL-03's string is slack (section 3e). Walls as drawn: the string is taken to climb the square rear step "
      "freely (geometric clearance, no step load; see section 5).")
    p("bolt  walls  mu  slack  lift front  lift rear  first lift at  theta exit (rate)     theta guide exit  rear z at guide exit  "
      "N_floor peak  M up / down max   face margin  spring  f_z face max (at travel)  moment sign (travel ranges)")
    for bid, case, mu, sb, pr in rows_pitch:
        runs = "; ".join(f"{a:.1f}-{b_:.1f} {s}" for a, b_, s in pr.sign_runs[:6]) + (" ..." if len(pr.sign_runs) > 6 else "")
        lt = f"{pr.lift_travel_mm:.2f}" if pr.lift_travel_mm is not None else "none"
        p(f"{bid}  {case:5s} {mu:.1f}  {sb:4s}  {pr.max_gap_front_mm:9.3f}  {pr.max_gap_rear_mm:9.3f}  {lt:>12s}  "
          f"{pr.theta_exit_deg:+7.3f} ({pr.theta_dot_exit_dps:+6.0f}/s)  {pr.theta_guide_deg:+7.3f}  {pr.z_rear_guide_mm:+8.3f}  "
          f"{pr.N_floor_peak_N:9.1f}  {pr.M_nose_up_max_Nmm:5.0f} / {pr.M_nose_down_max_Nmm:5.0f}  {pr.face_margin_min_mm:8.3f}  "
          f"{pr.spring_peak_N:5.1f}  {pr.fz_face_max_N:5.2f} ({pr.fz_face_travel_mm:6.2f})  {runs}")
    L.extend(detail)

    p("\n## 3a. The string-tang coupling in z decides the pitch answer (audits BAL-05.1 F1-F3, BAL-05.2 F1). No spring, floor mu 0.2, "
      "BAL-03 frictionless force.")
    p("rigid: the string's z prescribed, infinitely stiff; face friction mu_nock F drags the tang (upper bound). compliant: "
      "massless taut string (rail.TautString: 2T/U where nothing carries it; walls as drawn: 2T/u held below the wall tops, "
      "2T (z_free - z_n)/U lifted off them), capped at mu_nock F, arm at the contact point, with the slack string either "
      "held where it last touched the face (hold) or at its rest z (rest), the two bounds of section 3e. sub3: the law "
      "applied through the slack window as in submission 3 (T = 0 gives f = 0, the contact sticks unless F = 0). "
      "swapped#2: walls as drawn with submission 2's linear law (2T/U below the rest z, 2T/u above it; wrong, audit "
      "BAL-05.2 F1), shown only to trace the change. arm@rest: hold, but F's arm at the string's rest z (the audit's variant, reproduced). sat: largest "
      "trial |f| / (mu_nock F) (> 1: the face slipped). Tang root: F/A + |F e + f_z l_t| c / I, static, at the worst "
      "instant; x2: the bending part doubled / the whole stress doubled (step factor).")
    p("bolt  walls  mu_nock  model      front    rear   theta exit  f_z max N (travel, F)    sat    tang root MPa static / x2 bend / x2 whole  "
      "yield")
    for b in C.bolts:
        m = b.mass_g(); body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0)
        trT, T = tension_of(r0)
        sh0 = history_from_bal03(r0, m)
        At = b.t * b.h
        for case in ("cut", "drawn"):
            zs = C.zs(case); cp = C.coupling(trT, T, case)
            for mun in MU_NOCK_SWEEP:
                runs_ = [("rigid", {}), ("hold", dict(cp, slack="hold")), ("rest", dict(cp, slack="rest"))]
                if mun == 0.2:
                    runs_.append(("sub3", dict(cp, slack="none")))
                    runs_.append(("arm@rest", dict(cp, arm_at_rest=True, slack="hold")))
                    if case == "drawn":
                        runs_.append(("swapped#2", C.coupling(trT, T, case, swapped=True)))
                for lab, kw in runs_:
                    if mun == 0.0 and lab != "rigid":
                        continue  # mu_nock 0: no vertical force, all models coincide
                    pr = pitch_run(body, sh0, zs, C.x_r0, C.trough, None, 0.2, mun, k_c=K_CONTACT, dt_us=dt_pitch, **kw)
                    sb = pr.tang_root_stress_MPa - pr.tang_root_F_N / At
                    p(f"{b.id}  {case:5s}  {mun:5.2f}   {lab:9s}  {pr.max_gap_front_mm:6.3f}  {pr.max_gap_rear_mm:6.3f}  "
                      f"{pr.theta_exit_deg:+7.3f}    {pr.fz_face_max_N:6.2f} ({pr.fz_face_travel_mm:6.2f}, {pr.fz_face_F_N:4.0f})  "
                      f"{pr.sat_ratio_max:6.2f}  {pr.tang_root_stress_MPa:6.0f} / {pr.tang_root_stress_MPa + sb:4.0f} / {2 * pr.tang_root_stress_MPa:4.0f}  "
                      f"{b.yield_MPa:4.0f}")
        print("coupling", b.id, flush=True)

    # ---------------------------------------------------------------- 3d. walls as drawn: the thrown tail and the BoltSpring
    p("\n## 3d. Walls as drawn: the tail and the BoltSpring as drawn (audit BAL-05.2 F1), under both slack bounds. Taut string, "
      "floor mu 0.2, BAL-03 frictionless force. Spring: the hump as drawn (0.68 mm over the tang at rest), stiffness k "
      "assumed (5 N/mm the study's value; 50 N/mm a stiffer sensitivity), linear and with no travel stop (the real "
      "spring's travel is not read). Tail at max: the shaft's rear-end lift above the floor line at its largest, and the "
      "travel there; hump over: what the hump bears on at that instant.")
    p("bolt  mu_nock  slack  spring       lift front  lift rear (at travel)  theta exit  spring peak N (deflection mm)  f_z max N  "
      "tang root MPa static")
    xh, zh = C.res.spring_hump_xz_B
    for b in C.bolts:
        m = b.mass_g(); body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0)
        trT, T = tension_of(r0)
        sh0 = history_from_bal03(r0, m)
        cp = C.coupling(trT, T, "drawn")
        for mun, sb in [(m_, s_) for m_ in (0.02, 0.1, 0.2, 0.3) for s_ in SLACK_BOUNDS]:
            for lab, sp in (("none", None), ("k 5", Spring(xh, zh, K_SPRING, 0.2)), ("k 50", Spring(xh, zh, 10 * K_SPRING, 0.2))):
                pr = pitch_run(body, sh0, C.zs("drawn"), C.x_r0, C.trough, sp, 0.2, mun, k_c=K_CONTACT, dt_us=dt_pitch,
                               record_every=1, slack=sb, **cp)
                gr = np.array(pr.hist["gap_rear_mm"]); trh = np.array(pr.hist["travel_mm"])
                gr = np.where(np.isfinite(gr), gr, -np.inf)
                i = int(np.argmax(gr))
                kk = sp.k_N_per_mm if sp is not None else math.nan
                p(f"{b.id}  {mun:5.2f}  {sb:4s}  {lab:5s}  {pr.max_gap_front_mm:9.3f}  {pr.max_gap_rear_mm:9.3f} ({trh[i]:6.2f})  "
                  f"{pr.theta_exit_deg:+7.3f}   {pr.spring_peak_N:7.1f} ({pr.spring_peak_N / kk if sp is not None else 0.0:5.2f})  "
                  f"{pr.fz_face_max_N:7.1f}  {pr.tang_root_stress_MPa:6.0f}")
        print("spring", b.id, flush=True)
    p(f"  hump x {xh:.2f}, tang rear face at rest x {C.x_r0:.2f}: the hump is over the tang for the first {xh - C.x_r0:.2f} mm "
      "of travel only; after that the bolt's rear face has passed it and nothing of the spring is over the bolt.")

    # ---------------------------------------------------------------- the string's rise at release
    p("\n## 3c. What lifts the bolt: the string's own z at the nock (no spring, mu floor 0.2; nock = string-tang friction)")
    p("rise: how the string goes from its latch z (latch_contact) to its free plane after release. 'plugin' = as the bolt "
      "plugin's stations (over the first 0.1 mm of travel); '2 mm' = spread over 2 mm; 'none' = the nut holds the string at "
      "its free plane (no rise).")
    for b in C.bolts:
        m = b.mass_g(); body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0)
        sh0 = history_from_bal03(r0, m)
        trT, T = tension_of(r0)
        z_l, z_p = float(C.zs_cut[0]), STRING_Z_CAD_SKETCH
        for case in ("cut", "drawn"):
            base = C.zs(case)
            variants = {
                "plugin": base,
                "2 mm": (lambda x, base=base: min(base(x), z_l + (z_p - z_l) * max(x, 0.0) / 2.0)
                         if (x < 2.0 and base(x) <= z_p + 1e-6) else base(x)),  # walls drawn: the wall lift wins
                "none": (lambda x, base=base: max(base(x), z_p)),
            }
            cp = C.coupling(trT, T, case)
            for vn, zf in variants.items():
                for mun, lab, kw in ((0.0, "", {}), (0.2, "rigid", {}), (0.2, "hold", dict(cp, slack="hold")),
                                     (0.2, "rest", dict(cp, slack="rest"))):
                    pr = pitch_run(body, sh0, zf, C.x_r0, C.trough, None, 0.2, mun, k_c=K_CONTACT, dt_us=dt_pitch, **kw)
                    p(f"  {b.id} {case:5s} rise {vn:6s} nock mu {mun:.1f} {lab:5s}: lift front {pr.max_gap_front_mm:6.3f} rear "
                      f"{pr.max_gap_rear_mm:6.3f}, pitch at exit {pr.theta_exit_deg:+6.3f} deg ({pr.theta_dot_exit_dps:+5.0f}/s), "
                      f"guide exit {pr.theta_guide_deg:+6.3f}, rear z there {pr.z_rear_guide_mm:+6.3f}, floor friction "
                      f"{pr.W_floor_J * 1e3:5.1f} mJ")
        print("rise", b.id, flush=True)

    # ---------------------------------------------------------------- 3e. the slack string (audit BAL-05.3 F1)
    p("\n## 3e. The slack string (audit BAL-05.3 F1). BAL-03 frictionless, EA 300 kN. Slack: one half's tension <= "
      f"{SLACK_T_N:g} N while the nock is still on the tang. The taut-string law gives no z for the cord there; two bounds: "
      "hold (the cord stays where it last touched the face, then is pulled back to its rest z at re-tension) and rest (it "
      "follows its rest z, so it re-tensions on its taut shape). Rest z rise: the string's rest z at the nock (walls as "
      "drawn) from the start to the end of the window; walls cut it does not move. Re-tension: tension from 0 to 90 % of "
      "its next peak. Wave: transverse wave speed sqrt(T/rho) at that peak, rho "
      f"{RHO_LIN * 1e3:.2f} g/m (assumed); u/c and U/c: transit over the nock-to-wall-top span and the whole leg.")
    p("bolt  window (travel mm)  duration us  bolt v m/s  rest z drawn: start -> end (rise)  re-tension us (mm)  T peak N  "
      "u mm  c m/s  u/c us  U/c us")
    for b in C.bolts:
        m = b.mass_g()
        h = C.shot(m, rail_mu=0.0).history
        t_ = np.array(h["t_s"]); s_ = np.array(h["s_mm"]); tr_ = s_[0] - s_; T_ = np.array(h["Tp_N"])
        v_ = np.abs(np.array(h["v_bolt_mps"])); con = np.array(h["contact"]) > 0.5
        k = int(np.argmax(tr_)); t_, tr_, T_, v_, con = t_[:k], tr_[:k], T_[:k], v_[:k], con[:k]
        sl = (T_ <= SLACK_T_N) & (tr_ > 0.0) & con
        zd = C.zs("drawn")
        i = 0
        while i < len(sl):
            if not sl[i]:
                i += 1
                continue
            j = i + int(np.argmax(~sl[i:])) if (~sl[i:]).any() else len(sl) - 1
            nxt = T_[j:j + int(np.argmax(T_[j:] <= SLACK_T_N)) if (T_[j:] <= SLACK_T_N).any() else len(T_)]
            Tpk = float(nxt.max()) if len(nxt) else 0.0
            j90 = j + int(np.argmax(nxt >= 0.9 * Tpk)) if Tpk > 0 else j
            us_ = float(np.interp(tr_[j], C.st_tr, np.where(np.isfinite(C.u_sup), C.u_sup, np.nan)))
            U_ = float(np.interp(tr_[j], C.st_tr, C.U))
            c_ = math.sqrt(Tpk / RHO_LIN) if Tpk > 0 else math.nan
            p(f"{b.id}  {tr_[i]:6.2f} - {tr_[j]:6.2f}   {1e6 * (t_[j] - t_[i]):6.0f}   {v_[i]:5.2f}-{v_[j]:5.2f}   "
              f"{zd(tr_[i]):.3f} -> {zd(tr_[j]):.3f} ({zd(tr_[j]) - zd(tr_[i]):+.3f})   {1e6 * (t_[j90] - t_[j]):5.0f} "
              f"({tr_[j90] - tr_[j]:4.2f})   {Tpk:6.0f}  {us_:5.1f}  {c_:5.0f}  {1e6 * us_ * 1e-3 / c_:5.0f}  {1e6 * U_ * 1e-3 / c_:5.0f}")
            i = j + 1
    p("  Re-tension z_rest - z_n (mm) under hold, no spring, floor and nock mu 0.2 (rest gives 0 by construction):")
    for b in C.bolts:
        m = b.mass_g(); body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0); trT, T = tension_of(r0); sh0 = history_from_bal03(r0, m)
        for case in ("drawn", "cut"):
            pr = pitch_run(body, sh0, C.zs(case), C.x_r0, C.trough, None, 0.2, 0.2, k_c=K_CONTACT, dt_us=dt_pitch,
                           slack="hold", **C.coupling(trT, T, case))
            tr_ex = float(np.interp(sh0.t_exit, sh0.t, sh0.travel))
            p(f"  {b.id} {case:5s}: " + "; ".join(f"at {a:.2f} mm {d:+.3f}" for a, d in pr.retension_dz_mm if a < tr_ex))
    print("slack", flush=True)

    # ---------------------------------------------------------------- convergence of the pitch model
    p("\n## 3b. Convergence: pitch step halved twice, floor contact stiffness halved and doubled (compliant string, mu 0.2, "
      "spring as drawn, BAL-03 frictionless force; walls as drawn and cut)")
    for b in C.bolts:
        m = b.mass_g(); body = bolt_body(b)
        r0 = C.shot(m, rail_mu=0.0)
        sh0 = history_from_bal03(r0, m)
        trT, T = tension_of(r0)
        sp = Spring(C.res.spring_hump_xz_B[0], C.res.spring_hump_xz_B[1], K_SPRING, 0.2)
        for case, sb, lab, kw in [(cs, sb_, lb, kw_) for cs in ("drawn", "cut") for sb_ in SLACK_BOUNDS
                                  for lb, kw_ in (("dt 1.0", dict(dt_us=1.0)), ("dt 0.5", dict(dt_us=0.5)), ("dt 0.25", dict(dt_us=0.25)),
                                                  ("k/2", dict(dt_us=1.0, k_c=K_CONTACT / 2)), ("k*2", dict(dt_us=0.5, k_c=K_CONTACT * 2)))]:
            kw = dict(kw); kw.setdefault("k_c", K_CONTACT)
            pr = pitch_run(body, sh0, C.zs(case), C.x_r0, C.trough, sp, 0.2, 0.2, slack=sb, **kw, **C.coupling(trT, T, case))
            p(f"  {b.id} {case:5s} {sb:4s} {lab:8s}: lift front {pr.max_gap_front_mm:.4f} rear {pr.max_gap_rear_mm:.4f}, theta exit "
              f"{pr.theta_exit_deg:+.4f} deg ({pr.theta_dot_exit_dps:+.1f}/s), guide exit {pr.theta_guide_deg:+.4f}, floor "
              f"friction {pr.W_floor_J * 1e3:.2f} mJ, N peak {pr.N_floor_peak_N:.1f}")
        for dt in (0.5, 0.25, 0.125):
            r = simulate(C.fields, m, C.E_shot, C.x_l, record_every_us=10.0, dt_us=dt, rail_mu=0.0)
            p(f"  {b.id} BAL-03 dt {dt} us: v {r.v_bolt_mps:.4f} m/s")
        print("convergence", b.id, flush=True)

    # ---------------------------------------------------------------- 4. flex over masses, materials, diameters
    p("\n## 4. Flex and stability under the launch force (beam model; pinned at the nock and the shaft front end)")
    p("F: BAL-03 peak on the bolt for that mass (frictionless), and the 600 N design load. e: largest string offset "
      "from the axis over the stroke (walls as drawn / cut), Ø-adjusted.")
    p("bolt / material / OD   L      mass gr  EI shaft   spine150  f1 Hz   F N   lam pitch  lam yaw  tang MPa drawn/cut  "
      "shaft MPa  yield  | at 600 N: lam pitch, yaw, tang drawn")
    peakF = {}
    for b in C.bolts:
        sh = history_from_bal03(C.shot(b.mass_g(), rail_mu=0.0), b.mass_g())
        peakF[round(b.mass_g() / GRAIN_G)] = sh.F.max()
        i_pk = int(np.argmax(sh.F)); F10, F90 = 0.1 * sh.F[i_pk], 0.9 * sh.F[i_pk]
        t10 = sh.t[np.argmax(sh.F >= F10)]; t90 = sh.t[np.argmax(sh.F >= F90)]
        f1 = flex(bolt_body(b), sh.F[i_pk], 0.0)["f1_Hz"]
        p(f"  {b.id}: rise of the first force peak 10-90 % {1e6 * (t90 - t10):.0f} us; first bending period {1e6 / f1:.0f} us "
          f"(f1 {f1:.0f} Hz): ratio {(t90 - t10) * f1:.2f} periods")
    off_d = np.max(np.abs(C.zs_drawn - C.st_axis)); off_c = np.max(np.abs(C.zs_cut - C.st_axis))
    mats = C.doc["materials"]
    base = C.bolts[0]
    for target in (154.0, 250.0, 400.0):
        F = peakF.get(round(target), max(peakF.values()))
        for mat in ("7075-T6", "Ti-6Al-4V", "carbon steel"):
            for od in (5.0, 6.0):
                mm_ = mats[mat]
                b = replace(base, id=f"{int(target)}", material=mat, rho=mm_["density_g_cm3"], E_GPa=mm_["E_GPa"],
                            yield_MPa=mm_["yield_MPa"], od=od)
                b = replace(b, length=length_for_mass(b, target * GRAIN_G))
                if b.shaft_len < 20.0:
                    p(f"  {int(target)} gr {mat:12s} Ø{od:g}: shaft under 20 mm, not a bolt"); continue
                body = bolt_body(b)
                ed = abs(off_d - 0.5 * (od - 5.0)) if od > 5 else off_d
                ec = off_c + 0.5 * (od - 5.0)
                fd = flex(body, F, ed); fc = flex(body, F, ec); f6 = flex(body, 600.0, ed)
                p(f"  {int(target)} gr {mat:12s} Ø{od:g}  {b.length:6.1f}  {body.mass_g / GRAIN_G:6.1f}  {fd['EI_shaft_Nmm2']:9.3g}  "
                  f"{fd['spine_150_mm']:6.3f}  {fd['f1_Hz']:6.0f}  {F:4.0f}  {fd['lambda_pitch']:7.2f}  {fd['lambda_yaw']:7.2f}  "
                  f"{fd['tang_stress_MPa']:6.0f} / {fc['tang_stress_MPa']:4.0f}  {fd['shaft_root_stress_MPa']:6.0f}  "
                  f"{b.yield_MPa:4.0f}  | {f6['lambda_pitch']:5.2f} {f6['lambda_yaw']:5.2f} {f6['tang_stress_MPa']:5.0f}")
    p(f"  e drawn {off_d:.3f} (Ø5), e cut {off_c:.3f} (Ø5). spine150: mid-span deflection (mm) under 8.63 N (880 gf) on a 150 mm "
      "span (a short-bolt version of the ASTM F2031 load; convention of this study).")

    p("\n## 4b. The three BAL-08 bolts across the string EA band (assumed 150 / 300 / 600 kN; audit BAL-05.1 F4). e = the "
      "largest offset, walls as drawn. Tang: static; x2 on the bending part only; x2 on the whole stress (the convention of "
      "the first submission, kept as the headline).")
    p("bolt  EA kN  F peak N  lam pitch  lam yaw  tang static  x2 bending  x2 whole  yield   x2 whole / yield")
    for b in C.bolts:
        body = bolt_body(b)
        for ea in EA_BAND:
            r = simulate(C.family.fields(ea), b.mass_g(), C.E_shot, C.x_l, record_every_us=1.0, dt_us=0.5, rail_mu=0.0)
            Fp = float(history_from_bal03(r, b.mass_g()).F.max())
            f = flex(body, Fp, off_d)
            s2 = f["tang_axial_MPa"] + 2.0 * f["tang_bending_MPa"]
            p(f"{b.id}  {ea / 1e3:5.0f}  {Fp:7.0f}  {f['lambda_pitch']:8.2f}  {f['lambda_yaw']:7.2f}  {f['tang_stress_MPa']:10.0f}  "
              f"{s2:10.0f}  {2 * f['tang_stress_MPa']:8.0f}  {b.yield_MPa:5.0f}   {2 * f['tang_stress_MPa'] / b.yield_MPa:5.2f}")
        print("EA", b.id, flush=True)

    # ---------------------------------------------------------------- 5. walls kept: lead-in ramp at the rear step
    p("\n## 5. Walls kept: the square rear step (x %.2f) and a lead-in ramp" % C.trough.x_rear)
    early = [(tr, w) for tr, w in zip(C.st_tr, C.walls) if 0.0 < tr <= 5.0 + 1e-9]
    for tr, w in early:
        sx = "-" if w["support_xy"] is None else f"({w['support_xy'][0]:.2f}, {w['support_xy'][1]:.2f})"
        p(f"  travel {tr:5.2f}: string centre {w['z_nock']:.3f} (underside {w['z_nock'] - STRING_R:.3f}); bears at {sx}; "
          f"2 sin(theta) {w['n_per_T']:.4f}")
    # step height seen by the string at the latch
    from px2_twin.sims.bolt.design import _part_B, _section_x  # noqa: E402
    tri = _part_B(C.exp, "/BoltGuide-1")
    tops = []
    for x in (C.trough.x_rear + 0.05, C.trough.x_rear + 0.25, C.trough.x_rear + 1.0):
        q = _section_x(tri, x)
        sel = np.abs(q[:, 0]) > 3.0
        tops.append((x, float(q[sel, 1].max())))
    z_under_latch = C.zs_drawn[0] - STRING_R
    z_under_free = STRING_Z_CAD_SKETCH - STRING_R
    for x, zt in tops:
        p(f"  wall top at x {x:.2f}: z {zt:.3f}; above the string underside by {zt - z_under_latch:.3f} (latch) / "
          f"{zt - z_under_free:.3f} (string plane)")
    h = max(zt for _, zt in tops) - (z_under_latch - 0.1)
    T_early = {}
    for b in C.bolts:
        trT, T = tension_of(C.shot(b.mass_g(), rail_mu=0.0))
        T_early[b.id] = float(np.max(T[(trT > 0.0) & (trT <= 5.0)]))
    nmax = max(w["n_per_T"] for _, w in early) if early else 0.0
    p(f"  ramp height to cover: {h:.3f} mm (highest wall top near the step to 0.1 below the string underside at the latch)")
    p("  phi deg  ramp length  drag while climbing at mu 0.2 (N, both walls; B154 / B250 / B400: string tension peak in the "
      "first 5 mm x 2 sin(theta) x tan(phi + atan mu))")
    for phi in (15.0, 20.0, 30.0, 45.0, 90.0):
        Lr = h / math.tan(math.radians(phi)) if phi < 90 else 0.0
        fac = math.tan(math.radians(phi) + math.atan(0.2)) if phi + math.degrees(math.atan(0.2)) < 90 else math.inf
        dr = " / ".join(f"{T_early[b.id] * nmax * fac:6.1f}" for b in C.bolts)
        p(f"  {phi:5.0f}   {Lr:6.2f}       {dr}")

    # ---------------------------------------------------------------- 6. spring to string window (BAL-08 plugin)
    p("\n## 6. BoltSpring-to-string window (bolt plugin, BAL-08)")
    ssd, ssc = C.res.spring_string_clearance_mm
    p(f"  spring hump to the bolt top (Ø5 tang) at the latch: {C.res.spring_gap_mm:.3f} mm. Spring underside to the cord top "
      f"as the string passes: walls as drawn {ssd:.3f}, walls cut {ssc:.3f}.")
    p(f"  walls cut below z 23.4 (proposal, |y| >= 1.9): string underside at the latch {z_under_latch:.3f} (clear "
      f"{z_under_latch - 23.4:.3f}), after release {z_under_free:.3f} (clear {z_under_free - 23.4:.3f}); Ø5 shaft bottom at the "
      f"rear of the trough {C.trough.z(C.trough.x_rear):.3f}, so the trough holds it {23.4 - C.trough.z(C.trough.x_rear):.3f} "
      f"to {23.4 - C.trough.z(C.trough.x_front):.3f} deep (rear / front, the floor rises forward).")
    p(f"\nrun time {time.time() - t_start:.0f} s (setup {C.t_setup:.0f}, family {C.t_family:.0f})")
    text = "\n".join(L) + "\n"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
