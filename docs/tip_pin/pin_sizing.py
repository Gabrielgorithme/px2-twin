"""TIP-PIN: hand sizing of the limb-tip cross pin (re-scope, coordinator 12-04 18:35), Ø2 and Ø3 side by side.

    python docs/tip_pin/pin_sizing.py   -> docs/tip_pin/pin_sizing.json

- Load direction: docs/tip_load/tip_axial_table.md (coordinator's run, simulated): worst reversal +30.5 N per cam
  (dry fire, EA 75 kN). Design reversed load **150 N per cam** (re-scope, assumed), and each pin is checked as if it
  carried all 150 N alone (the other limb of the cam carrying nothing).
- Moment at the hole: the static tip load of the solved limb (draw_force, STR-03 pick preset, rigid-clamp family as
  BAL-04 / the tip_load run) at brace, full draw and the rear stop, E 35 solved, E 40 scaled by 40/35.
- Geometry from CAD after TIP-PIN: pin axis at a -10 (clamp mid-length), 7.0 from the limb's end face (a -3) and 10.0
  from the exit face (a -20), limb width centre; walls 3.0 (tension) and 2.0 (compression), slot 5.10, limb 5.0.
- Material values `assumed` (named in A). Units mm, N, MPa.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

T_LIMB, W_FLAT, W_LIMB, T_WALL_T, T_WALL_C, SLOT = 5.0, 25.0, 30.0, 3.0, 2.0, 5.10
E_END = 7.0             # pin axis to the limb's end face
GRIP = 17.0             # limb end face to the exit face
LEV_A, LEV_M = 10.0, 7.75  # axle relative to the exit section (along a, across m), CAD-B
R_DESIGN_CAM = 150.0    # N reversed per cam (re-scope, assumed); checked on one pin
WORST_SIM_CAM = 30.5    # N, tip_axial_table.md, dry fire EA 75 kN (simulated)
PINS = {"Ø2 (hole 2.2 in the limb)": (2.0, 2.2), "Ø3 (hole 3.2 in the limb) - drawn": (3.0, 3.2)}

A = dict(dowel_Sy=1100.0,                 # ISO 8734 through-hardened, Rm about 1300 (DESIGN_LOCK s4), assumed
         al7075_bearing=250.0,            # 7075-T6 bearing allowable used in TRIG-FIX
         gfrp_bearing=200.0,              # UD glass/epoxy pin bearing, low end, assumed
         gfrp_shear=40.0,                 # UD glass/epoxy in-plane shear, low end of 40-70, assumed
         E2=12.0, G12=4.5, nu12=0.28,     # assumed (STR-08: E2 8-16)
         strain_limit_pct=0.77)


def kt_ortho(E1, E2=A["E2"], G12=A["G12"], nu12=A["nu12"]):
    """Lekhnitskii open-hole Kt, infinite orthotropic plate in tension along the fibres (upper bound in bending)."""
    return 1.0 + math.sqrt(2.0 * (math.sqrt(E1 / E2) - nu12) + E1 / G12)


def z_sec(d_hole):
    i_gross = W_FLAT * T_LIMB ** 3 / 12.0 + math.pi * T_LIMB ** 4 / 64.0  # stadium 30 x 5
    return (i_gross - d_hole * T_LIMB ** 3 / 12.0) / (T_LIMB / 2.0), i_gross / (T_LIMB / 2.0)


def static_points() -> dict:
    """Tip load on the limb per cam, resolved on the tip axes (axial < 0 into the end cap), from draw_force."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    d, cad = load_preset("str03_pick_camD_30x5"), load_snapshot()
    polys = cam_polylines_d(d.solver.cam_polyline_step_mm)
    dfn, _ = SIM.solve_at_string_x(d, cad, [], kink_y=3.5236, length_kink_y=3.5236, cam_polylines=polys)
    pts = list(dfn.points) + list(dfn.overtravel_points or [])
    out = {}
    for name, p in (("brace", dfn.brace), ("full draw", dfn.points[-1]), ("rear stop", max(pts, key=lambda q: q.draw_mm))):
        th = math.radians(p.tip_deg)
        out[name] = dict(axial_N=p.Fx_N * math.cos(th) + p.Fy_N * math.sin(th),
                         normal_N=-p.Fx_N * math.sin(th) + p.Fy_N * math.cos(th), strain_root_pct=p.strain_total_pct)
    return out


def pin_rows(d, dh, R):
    gap = (SLOT - T_LIMB) / 2.0
    m_b = R / 2.0 * (T_WALL_C / 2.0 + gap + T_LIMB / 4.0)  # clevis pin, the thinner wall's side
    rows = {
        "pin double shear": (R / (2.0 * math.pi * d * d / 4.0), 0.577 * A["dowel_Sy"]),
        "pin bending (clevis)": (32.0 * m_b / (math.pi * d ** 3), A["dowel_Sy"]),
        "limb bearing": (R / (d * T_LIMB), A["gfrp_bearing"]),
        "limb shear-out to the end face": (R / (2.0 * (E_END - dh / 2.0) * T_LIMB), A["gfrp_shear"]),
        "clamp bearing, all on the 2.0 wall": (R / (d * T_WALL_C), A["al7075_bearing"]),
        "clamp bearing, all on the 3.0 wall": (R / (d * T_WALL_T), A["al7075_bearing"]),
    }
    return {k: dict(stress_MPa=round(s, 2), allowable_MPa=round(v, 1), margin=round(v / s, 1)) for k, (s, v) in rows.items()}


def main() -> None:
    st = static_points()
    e40 = 40.0 / 35.0
    out = dict(label="loads simulated (draw_force statics; tip_axial_table.md for the reversal); materials, Kt and the "
                     "design load assumed; geometry from CAD", per="limb unless stated",
               design_reversed_load_N=dict(per_cam=R_DESIGN_CAM, checked_on_one_pin=R_DESIGN_CAM,
                                           worst_simulated_per_cam=WORST_SIM_CAM,
                                           ratio=round(R_DESIGN_CAM / WORST_SIM_CAM, 1)),
               assumed=A, static_per_cam_E35={k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in st.items()},
               pins={})
    for lab, (d, dh) in PINS.items():
        zn, zg = z_sec(dh)
        strain = {}
        for name, v in st.items():
            for E in (35.0, 40.0):
                s = e40 if E == 40.0 else 1.0
                fa, fn = v["axial_N"] / 2.0 * s, v["normal_N"] / 2.0 * s  # per limb
                m_exit = LEV_A * abs(fn) + LEV_M * abs(fa)
                m_hole = m_exit * E_END / GRIP
                kt = kt_ortho(E)
                eps = lambda m, k: round(100.0 * k * (m / zn) / (E * 1e3), 3)
                strain[f"{name}, E {E:.0f}"] = dict(
                    M_exit_bound_Nmm=round(m_exit), M_hole_Nmm=round(m_hole), Kt=round(kt, 2),
                    strain_hole_pct=eps(m_hole, kt), strain_hole_rigid_bound_pct=eps(m_exit, kt),
                    strain_net_section_no_Kt_pct=eps(m_hole, 1.0),
                    strain_same_section_no_hole_pct=round(100.0 * (m_hole / zg) / (E * 1e3), 3))
        gov = strain["rear stop, E 40"]
        out["pins"][lab] = dict(
            pin_d=d, limb_hole_d=dh, Z_net_mm3=round(zn, 1), Z_gross_mm3=round(zg, 1),
            net_section_loss_pct=round(100 * (1 - zn / zg), 1),
            edges_mm=dict(to_end_face=E_END, shear_out_length=E_END - dh / 2.0, e_over_d=round(E_END / dh, 2),
                          to_flat_edge=W_FLAT / 2.0 - dh / 2.0, to_side=W_LIMB / 2.0 - dh / 2.0),
            checks_at_design_load=pin_rows(d, dh, R_DESIGN_CAM),
            strain_at_hole=strain,
            margin_to_077_rear_stop_E40=dict(hole=round(A["strain_limit_pct"] / gov["strain_hole_pct"], 2),
                                             rigid_bound=round(A["strain_limit_pct"] / gov["strain_hole_rigid_bound_pct"], 2)))
    # sensitivity of the governing strain (Ø3, rear stop E 40) to the assumed laminate constants
    d, dh = PINS["Ø3 (hole 3.2 in the limb) - drawn"]
    zn, _ = z_sec(dh)
    v = st["rear stop"]
    fa, fn = v["axial_N"] / 2.0 * e40, v["normal_N"] / 2.0 * e40
    m_hole = (LEV_A * abs(fn) + LEV_M * abs(fa)) * E_END / GRIP
    sens = {}
    for nm, kw in (("E2 8", dict(E2=8.0)), ("E2 16", dict(E2=16.0)), ("G12 3.5", dict(G12=3.5)), ("G12 6", dict(G12=6.0))):
        sens[nm] = round(100.0 * kt_ortho(40.0, **kw) * (m_hole / zn) / 40e3, 3)
    out["sensitivity_rear_stop_E40_Ø3_strain_pct"] = sens
    (HERE / "pin_sizing.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
