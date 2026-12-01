"""BAL-08 study: the tables of docs/ballistics/bolt.md.

    python -m px2_twin.sims.bolt.study [preset] [out.txt]

Runs draw_force, then the bolt plugin, then the alternatives (nock width and end shape, shaft diameter,
materials) and the string EA band. About 20 s on Winder. Provenance as in the plugin: dimensions assumed,
CAD reads, launch simulated on assumed inputs, hand formulas assumed.
"""

from __future__ import annotations

import io
import math
import sys
from contextlib import redirect_stdout

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.bolt.design import (
    GRAIN_G,
    STRING_R,
    Bolt,
    euler_pinned,
    floor_z_at,
    load_designs,
    read_guide,
    read_nut,
    read_spring,
    slack_at_release,
    equivalent_kink_y,
    string_shaft_clearance,
)
from px2_twin.sims.bolt.sim import CAD_POSE_CAM_POINT, SIM, _nut_kink_y
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import ShotPath, launch
from px2_twin.sims.shot_energy.masses import latest_cad_export, load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.sim import SIM as SHOT

# BAL-03 as submitted (task/BAL-03 63c71c9, rework 3, ops/reports/BAL-03.md, build case: STR-11 string,
# E 19.567 J, nock half width 1.25 sharp, EA 300 kN). NOT merged, NOT audited: quoted for comparison, not computed here.
BAL03_SUBMITTED = {154: (58.388, 17.010, 0.869), 250: (47.451, 18.237, 0.932), 400: (38.084, 18.797, 0.961)}


def main(preset: str = "frozen_2026_11_29") -> str:
    design = load_preset(preset)
    cad = load_snapshot()
    df, _ = DRAW.run(design, cad, {})
    lc = TwinEngine().run(design, cad, targets=["latch_contact"], preset_name=preset).sims["latch_contact"]
    se, _ = SHOT.run(design, cad, {"draw_force": df, "latch_contact": lc})
    res, checks = SIM.run(design, cad, {"draw_force": df, "latch_contact": lc, "shot_energy": se})
    doc = load_designs()
    tang = doc["tang"]
    nut = read_nut()
    exp = latest_cad_export()
    guide = read_guide(exp)
    spring = read_spring(exp, x_from=res.nock.rear_face_x_B)
    n = res.nock
    x_r = n.rear_face_x_B
    x_l = x_r - STRING_R
    nut_k, _ = _nut_kink_y()
    xs = np.array([p.string_x_B for p in df.points])
    ty = np.array([p.primary_tangent_xy for p in df.points])
    o = np.argsort(xs)
    T = np.array([np.interp(x_l, xs[o], ty[o, 0]), np.interp(x_l, xs[o], ty[o, 1])])
    T_cad = np.array(CAD_POSE_CAM_POINT)

    print(f"BAL-08 bolt study, preset {preset}. Frame B, mm, N, J, g. Provenance: dimensions assumed; CAD reads; launch "
          "simulated (BAL-02 energy balance) on assumed masses, EA, zeta, limb E; hand formulas assumed.")
    print(f"energy for the shot: {res.E_shot_basis}")
    print()
    print("## 1. Interfaces")
    for i in res.interfaces:
        print(f"  {i.name:52s} {i.value:10.3f} {i.unit:4s} {i.provenance:9s} {i.source[:110]}")
    print(f"  string leaves for the cam tangent point (draw_force, latched x {x_l:.3f}): ({T[0]:.2f}, {T[1]:.2f}); "
          f"CAD drawn Load pose: ({T_cad[0]:.2f}, {T_cad[1]:.2f})")
    print()
    print("## 2. Checks")
    for c in checks:
        print(f"  {c.status:4s} {c.id:32s} value {c.value} {c.unit} (limit {c.limit}) [{c.validation_level}] {c.note[:150]}")
    print()
    print("## 3. The three bolts side by side (EA 300 kN, zeta 0.05)")
    print("  id    material      L mm   mass g   gr     CoM mm  FOC %   tip x_B | v m/s (fps)    KE J    eff    method   "
          "left in bow J  T peak N/half | 65 % placeholder: KE J, v m/s | BAL-03 submitted (not merged): v, KE, eff")
    for r in res.rows:
        b3 = BAL03_SUBMITTED.get(int(r.target_gr))
        print(f"  {r.id} {r.material:13s} {r.length_mm:6.1f} {r.mass_g:7.3f} {r.mass_gr:6.1f} {r.com_from_nock_mm:7.1f} "
              f"{r.foc_pct:6.2f} {r.tip_x_B:8.2f} | {r.v_mps:6.2f} ({r.v_fps:5.1f}) {r.KE_bolt_J:7.3f} {r.efficiency:6.3f} "
              f"{r.method:8s} {r.left_in_bow_J:7.3f} {r.T_peak_N or float('nan'):10.0f} | {r.KE_at_65pct_J:6.2f} "
              f"{r.v_at_65pct_mps:6.2f} | {b3[0]:.2f}, {b3[1]:.2f}, {b3[2]:.3f}" if b3 else "")
    mm = load_mass_model(design, cad)
    vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    path = ShotPath(df, vm)
    s_l = path.s_at_x(x_l)
    f = ElasticFields(path)
    e = res.rows[0].E_shot_J
    print("  string EA band (assumed), efficiency [method]:")
    for ea in (150e3, 300e3, 600e3):
        cells = []
        for r in res.rows:
            d = launch(path, r.mass_g, s_l, ea_n=ea, e_shot_j=e, fields=f)
            cells.append(f"{r.id} {d['v_mps']:.2f} m/s {d['efficiency']:.3f} [{d['method']}]")
        print(f"    EA {ea / 1e3:4.0f} kN: " + "; ".join(cells))
    rig = [launch(path, r.mass_g, s_l, ea_n=None, e_shot_j=e) for r in res.rows]
    print("    rigid-string bound (not a result): " + "; ".join(f"{r.id} {d['efficiency']:.3f}" for r, d in zip(res.rows, rig)))
    if res.E_shot_strain_pct is not None:
        sb, sm = res.E_shot_strain_pct
        print(f"  energy case strain: {sb:.3f} % bending, {sm:.3f} % with membrane (STR-11); Gabriel's cap is 0.77 %. The 0.77 % "
              "build is not simulated (STR-13 / STR-03). Rough energies at 0.77 %, ASSUMED, not simulated, times each bolt's "
              "simulated efficiency above (efficiency taken as carried over):")
        for lab, ej in ((f"this build scaled by strain squared, {e:.3f} x (0.77/{sb:.3f})^2", e * (0.77 / sb) ** 2),
                        ("interview, 25 mm unripped, low", 15.0), ("interview, 25 mm unripped, high", 18.0),
                        ("interview, 30 mm, low", 18.0), ("interview, 30 mm, high", 21.0)):
            print(f"    {lab:58s} {ej:6.2f} J stored -> at the bolt " +
                  " / ".join(f"{r.id} {ej * r.efficiency:5.2f} J" for r in res.rows))
    print("  steps between the bolts (same method on both sides): " + "; ".join(
        f"{a.id}->{b.id} {b.KE_bolt_J - a.KE_bolt_J:+.2f} J, string peak {(b.T_peak_N or 0) - (a.T_peak_N or 0):+.0f} N/half"
        for a, b in zip(res.rows, res.rows[1:])))
    print()

    print("## 4. Hand formulas (assumed constants; numbers for BAL-05, not checks)")
    print(f"  force on the string holder at the latch {res.rows[0].F_latch_N:.1f} N (draw_force, this preset); design load "
          f"{res.F_design_N:.0f} N (nut overload, North Star section 4)")
    for r in res.rows:
        print(f"  {r.id}: shaft free length {r.shaft_free_length_mm:.1f}; Euler pinned, constant load {r.euler_const_N:.0f} N "
              f"({r.euler_const_N / res.F_design_N:.2f} x 600 N); load falling to 0 along the rod {r.euler_linear_N:.0f} N "
              f"({r.euler_linear_N / res.F_design_N:.2f}); tang {r.tang_stress_MPa:.0f} MPa at 600 N vs yield "
              f"{r.yield_MPa:.0f} ({r.yield_MPa / r.tang_stress_MPa:.1f} x); tang buckling (fixed-free) {r.tang_buckling_N:.0f} N")
    print()

    print("## 5. Nock alternatives (tang 18 long, 4 tall, on the Ø5 shaft; same latched state)")
    print("  width  end           bend R  clr nom  clr min  clr min+pos  kink eq  slack/half  string-shaft  floor clr  "
          "tang buckling N (7075)")
    g = nut["groove_width"]
    tb = doc["tolerance"]
    pos = max(abs(v) for v in tb["bolt_axis_to_groove_y_band_mm"])
    for w in (2.0, 2.5, 2.8):
        a = 0.5 * w
        for lab, rc in (("square, 0.2 break", 0.2), ("R0.5 corners", 0.5), ("full round", a)):
            cmin = 0.5 * ((g + tb["groove_width_band_mm"][0]) - (w + tb["tang_thickness_band_mm"][1]))
            ke = equivalent_kink_y(x_r, a, T, rc)
            sl = slack_at_release(x_r, a, T, nut_k, rc)
            cl = string_shaft_clearance(x_r, a, tang["length_mm"], 5.0, T, rc)
            fl = n.z_band_B[0] - floor_z_at(nut, a)
            pb = math.pi ** 2 * 71.7e3 * (4.0 * w ** 3 / 12.0) / (2.0 * tang["length_mm"]) ** 2
            mark = "  <- chosen" if (w == 2.5 and rc == a) else ""
            print(f"  {w:4.1f}   {lab:17s} {rc:5.2f}  {0.5 * (g - w):6.2f}  {cmin:7.2f}  {cmin - pos:10.2f}  {ke:7.3f}  "
                  f"{sl:9.3f}  {cl:11.2f}  {fl:9.2f}  {pb:8.0f}{mark}")
    print(f"  nut path for comparison: kink {nut_k} (claws), slack 0 by definition. BAL-03 ran the nock at kink 1.25 "
          f"(square 2.5): slack {slack_at_release(x_r, 1.25, T, nut_k, 0.0):.3f}/half, 0.91 ms slack, 0.1075 J at release")
    print()

    lt = doc["tang"]["length_mm"]
    san = res.string_at_nock
    print("## 6. Where the string bears on the nock, latch to brace (audit #1 F1; frame B z, Ø5 axis)")
    print("  The nock's rear face is flat in z: the string sits at its free z (latch_contact 24.93 at the latch, the CAD "
          "string plane 25.39 after release) unless the BoltGuide wall tops lift it. z_guide: lowest cord-centre z that "
          "clears the guide (CAD-01 mesh) along the wrap and the first 30 mm of the string.")
    print("  stroke mm  string x   axis z   z_guide   string z (walls drawn)  - axis   | walls cut: string z  - axis   binds at (x, y)")
    for q in san:
        if q.stroke_mm in (0.0,) or any(abs(q.stroke_mm - d) < 1e-6 for d in (0.1, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.5, 10.0))                 or q is san[-1] or (q.stroke_mm > 10 and abs((q.stroke_mm % 20.0)) < 0.6):
            zg = f"{q.z_guide_B:7.3f}" if q.z_guide_B is not None else "   none"
            b = f"({q.binds_at_xy_B[0]:.2f}, {q.binds_at_xy_B[1]:.2f})" if q.binds_at_xy_B else ""
            print(f"  {q.stroke_mm:8.2f}  {q.string_x_B:8.2f}  {q.axis_z_B:7.3f}  {zg}   {q.z_band_B[0]:6.3f}..{q.z_band_B[1]:6.3f}  "
                  f"{q.z_band_B[0] - q.axis_z_B:+5.2f}..{q.z_band_B[1] - q.axis_z_B:+5.2f}  |  {q.z_band_walls_cut_B[0]:6.3f}..{q.z_band_walls_cut_B[1]:6.3f}  "
                  f"{q.z_band_walls_cut_B[0] - q.axis_z_B:+5.2f}..{q.z_band_walls_cut_B[1] - q.axis_z_B:+5.2f}   {b}")
    print(f"  lift-off at {n.string_lift_off_stroke_mm} mm, crosses the Ø5 axis at {n.string_crosses_axis_stroke_mm} mm; "
          f"{len(san)} stations. String on the tang (check): margin {n.string_z_margin_mm:.3f} latch to brace, "
          f"{n.string_z_margin_latch_mm:.3f} at the latch")
    print()

    print(f"## 7. Shaft diameter (tang 2.5 x 4 x {lt:g} centred on the axis, full-round end)")
    print("  string - axis: + above (nose-down), - below (nose-up). Phases: at the latch (peak force); over the guide from "
          "7.5 mm to brace, walls as drawn; latch to brace, walls cut. Spring: hump underside minus the bolt top under it")
    print("  OD   axis z@nock  latch          guide 7.5..brace  walls cut       spring gap 4-tall / full  string-shaft build / CAD pose  "
          "floor clr  7075/Ti/steel g per 100 mm  Euler 7075 L 180")
    hx, hz = res.spring_hump_xz_B
    for od in (4.0, 5.0, 6.0, 7.0):
        dz = 0.5 * (od - 5.0)  # the axis moves with OD; the string's z does not
        za = guide["bottom_z0"] + guide["bottom_slope"] * x_r + 0.5 * od
        lat = (n.string_z_band_B[0] - za, n.string_z_band_B[1] - za)
        gp = [q for q in san if q.stroke_mm >= 7.5 - 1e-9]
        gd = (min(q.z_band_B[0] - q.axis_z_B for q in gp) - dz, max(q.z_band_B[1] - q.axis_z_B for q in gp) - dz)
        wc = (min(q.z_band_walls_cut_B[0] - q.axis_z_B for q in san) - dz, max(q.z_band_walls_cut_B[1] - q.axis_z_B for q in san) - dz)
        zah = guide["bottom_z0"] + guide["bottom_slope"] * hx + 0.5 * od
        on_tang = hx < x_r + lt
        g4 = hz - (zah + (2.0 if on_tang else 0.5 * od))
        gf = hz - (zah + 0.5 * od)
        cb = string_shaft_clearance(x_r, 1.25, lt, od, T)
        cc = string_shaft_clearance(x_r, 1.25, lt, od, T_cad)
        fl = (za - 2.0) - floor_z_at(nut, 1.25)
        per = [0.25 * math.pi * od ** 2 * 100 * rho * 1e-3 for rho in (2.81, 4.43, 7.85)]
        print(f"  {od:3.0f}  {za:9.2f}    {lat[0]:+5.2f}..{lat[1]:+5.2f}   {gd[0]:+5.2f}..{gd[1]:+5.2f}     {wc[0]:+5.2f}..{wc[1]:+5.2f}"
              f"     {g4:+6.2f} / {gf:+6.2f}           {cb:6.2f} / {cc:6.2f}            {fl:6.2f}     "
              f"{per[0]:5.2f} / {per[1]:5.2f} / {per[2]:5.2f}        {euler_pinned(71.7, od, 180.0):6.0f}")
    print(f"  spring hump at x {hx:.2f}, underside z {hz:.3f} (lead-in lip {res.spring_lip_bottom_z_B:.2f}, not the contact). "
          f"The string passes {res.spring_string_clearance_mm[0]:.2f} mm under the spring as the nock goes by, walls as drawn "
          f"({res.spring_string_clearance_mm[1]:.2f} with the walls cut).")
    print()

    print("## 8. Material alternatives at each mass (Ø5, same tang and point)")
    tang = doc["tang"]
    for lab, rho, E, rest in (
        ("154 gr, 7075 solid (chosen)", 2.81, 71.7, None),
        ("154 gr, carbon tube 5x3 (1.55 g/cm3, E 120 assumed) + 7075 nock + steel point", 1.55, 120.0, "carbon"),
        ("250 gr, Ti-6Al-4V solid (chosen)", 4.43, 113.8, None),
        ("250 gr, 7075 solid + steel nose weight", 2.81, 71.7, "steel_nose"),
        ("400 gr, carbon steel solid (chosen)", 7.85, 205.0, None),
        ("400 gr, brass CW614N solid (8.47)", 8.47, 97.0, None),
    ):
        target = float(lab.split()[0]) * GRAIN_G
        if rest is None:
            b = Bolt("x", lab, rho, E, 0.0, 5.0, 190.0, tang["thickness_mm"], tang["height_mm"], tang["length_mm"], 10.0)
            v = b.volumes()
            fixed = (v["tang"] + v["point"]) * rho * 1e-3
            L = b.lt + b.lc + (target - fixed) / (0.25 * math.pi * 25.0 * rho * 1e-3)
            b.length = L
            print(f"  {lab:80s} L {L:6.1f}  FOC {b.foc_pct():5.1f} %  Euler {euler_pinned(E, 5.0, L - b.lt):5.0f} N")
        elif rest == "carbon":
            L = doc["designs"][0]["length_mm"]
            b0 = Bolt("x", lab, 2.81, 71.7, 0.0, 5.0, L, tang["thickness_mm"], tang["height_mm"], lt, 10.0)
            shaft = 0.25 * math.pi * (25.0 - 9.0) * (L - lt - 10.0) * 1.55e-3
            nock = (b0.volumes()["tang"] + 0.25 * math.pi * 9.0 * 10.0) * 2.81e-3
            point = target - shaft - nock
            lp = (point / 7.85e-3 - 65.4 - 0.25 * math.pi * 9.0 * 10.0) / (0.25 * math.pi * 25.0)
            I = math.pi * (5.0 ** 4 - 3.0 ** 4) / 64.0
            cm = (shaft * (lt + (L - lt - 10) / 2) + nock * lt / 2 + point * (L - 6)) / target
            print(f"  {lab:80s} L {L:6.1f}  shaft {shaft:.2f} g, nock {nock:.2f} g, steel point {point:.2f} g = Ø5 x "
                  f"{lp + 10:.0f} mm; FOC {100 * (cm - L / 2) / L:5.1f} %; Euler {math.pi ** 2 * 120e3 * I / (L - lt) ** 2:5.0f} N; "
                  "bonded nock and point")
        else:
            L = doc["designs"][0]["length_mm"]
            b = Bolt("x", lab, 2.81, 71.7, 0.0, 5.0, L, tang["thickness_mm"], tang["height_mm"], tang["length_mm"], 10.0)
            dm = target - b.mass_g()
            l_steel = dm / ((7.85 - 2.81) * 1e-3 * 0.25 * math.pi * 25.0)
            print(f"  {lab:80s} L {L:6.1f}  needs {dm:.2f} g more: a steel nose {l_steel:.0f} mm long in place of "
                  f"aluminium (FOC rises), or a 7.85 g/cm3 insert; Euler {euler_pinned(71.7, 5.0, L - lt):5.0f} N")
    print()
    print("## 9. Findings")
    for fnd in res.findings:
        print(f"  - {fnd}")
    for note in res.notes:
        print(f"  note: {note}")
    return ""


if __name__ == "__main__":
    pre = sys.argv[1] if len(sys.argv) > 1 else "frozen_2026_11_29"
    buf = io.StringIO()
    with redirect_stdout(buf):
        main(pre)
    text = buf.getvalue()
    print(text)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            fh.write(text)
