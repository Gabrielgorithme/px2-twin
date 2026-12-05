"""BOLT-G: the BoltHold arm against the carriage over the cocking stroke (x-z, |y| <= 3.9 layer of the SliderSpacer).

    python docs/cad/BOLT-G/hold_arm_check.py      # -> docs/cad/BOLT-G/hold_arm_check.json

Spacer outline: CAR-W spacer_joint.spacer_C (CAD mesh px2_2026-12-04 section, fitted in C), placed on the straight
cocking stroke (upright, z_B = z_C + 6) from the stow catch to the rear stop B -183.52, every 0.25 mm. Arm: the BOLT-G
design outline (docs/cad/BOLT-G_design.md section 3), rotated about its pivot. For each spacer place: the smallest
upward turn of the arm that clears the spacer, the foot lift it means, the force on the carriage (45 deg ramp,
mu 0.2 assumed), and whether anything but the foot ramps and pad touches. Also: arm-down clearances to the spacer at
full draw / rear stop, to the nut's swept circle, to the string (free and on the carriage), and the foot's Hertz
contact on each bolt. Geometry from CAD and BOLT-G design values (assumed); everything else simulated.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "docs" / "carriage" / "CAR-W"))
sys.path.insert(0, str(REPO))
import car_w_study as S  # noqa: E402
import spacer_joint as J  # noqa: E402
from px2_twin.sims.bolt.guide_g import (ARM_UNDERSIDE_Z, FOOT_DX, FOOT_GAP, FOOT_K_N_PER_MM, FOOT_P0_N,  # noqa: E402
                                        PIVOT_B)

X_R0 = -181.635          # tang rear face at the latch (BAL-05 chain, frozen and pick latched x -183.135 + 1.5)
FLOOR = (23.55429, 0.0030428)
FOOT_X = X_R0 + FOOT_DX
AXIS_Z = FLOOR[0] + FLOOR[1] * FOOT_X + 2.5
TANG_TOP = AXIS_Z + 2.0
SHAFT_TOP = AXIS_Z + 2.5
FOOT_Z = TANG_TOP + FOOT_GAP     # pad bottom on its stop
PAD_R = 3.0
RAMP = math.radians(45.0)
ARM_TOP = ARM_UNDERSIDE_Z + 3.0
TAIL_X = PIVOT_B[0] - 3.5
NUT_PIVOT, NUT_R = (-185.9867, 16.0), 13.436   # NutV2 farthest point from its pivot (CAD mesh)
STRING_TOP_FREE = 25.389 + 1.5                 # free string top at the nock (walls cut), CAD Ø3
MU = 0.2


def arm_polygon():
    """Arm (x-z), foot on its stop: body, pivot boss R3, tail, foot = R3 pad with 45 deg ramps up to the body."""
    rise = ARM_UNDERSIDE_Z - FOOT_Z
    # pad arc centre above the contact point; ramps tangent to it
    cz = FOOT_Z + PAD_R
    t = PAD_R * math.cos(RAMP)
    zt = cz - PAD_R * math.sin(RAMP)
    run = (ARM_UNDERSIDE_Z - zt) / math.tan(RAMP)
    arc = [(FOOT_X + PAD_R * math.cos(a), cz - PAD_R * math.sin(a)) for a in np.linspace(RAMP, math.pi - RAMP, 25)]
    foot = Polygon([(FOOT_X + t + run, ARM_UNDERSIDE_Z + 0.01)] + arc[::1][::-1][::-1] +
                   [(FOOT_X - t - run, ARM_UNDERSIDE_Z + 0.01)]).buffer(0)
    body = box(TAIL_X, ARM_UNDERSIDE_Z, FOOT_X + t + run + 1.0, ARM_TOP)
    boss = Point(PIVOT_B).buffer(3.0, quad_segs=16)
    return unary_union([foot, body, boss]).buffer(0), rise, (FOOT_X - t - run, FOOT_X + t + run)


def boltspring_overlap(SP):
    """Today's BoltSpring (2026-11-30_v1 export, A. Handles, hidden in Load) against the SliderSpacer, x-z union of
    sections over |y| <= 3.9 (the spacer's width after CAR-W): mm2 of overlap at the rear stop and at full draw."""
    import trimesh
    from px2_twin.sims.bolt.design import _part_B
    tri = _part_B(REPO / "data" / "cad_exports" / "2026-11-30_v1", "/BoltSpring-1")
    m = trimesh.Trimesh(vertices=tri.reshape(-1, 3), faces=np.arange(len(tri) * 3).reshape(-1, 3), process=True)
    U = unary_union([s for s in (S.xz_section(m, y) for y in np.arange(-3.9, 3.91, 0.3)) if not s.is_empty])
    rs = S.c_to_b(SP, S.REAR_STOP_PIN_X, S.PIN_Z, 0.0)
    fd = S.c_to_b(SP, S.REAR_STOP_PIN_X + 2.7253, S.PIN_Z, 0.0)
    return {"rear_stop_mm2": U.intersection(rs).area, "full_draw_mm2": U.intersection(fd).area,
            "spacer_rear_stop_bounds_B": list(rs.bounds), "boltspring_bounds_B": list(U.bounds)}


def main():
    geo = S.load_mesh()
    SP, _, _ = J.spacer_C(geo)
    _, _, (_, _, _, cx) = S.plate_now_C(geo)
    arm, rise, foot_span = arm_polygon()
    catch_pin_x = cx - 30.0     # straight stroke starts forward of here (the arc centre; CAR-W stow_poses)
    pins = np.arange(S.REAR_STOP_PIN_X, catch_pin_x, 0.25)
    worst = {"turn_deg": 0.0}
    body_hits = []
    for px in pins:
        sp = S.c_to_b(SP, px, S.PIN_Z, 0.0)
        if sp.bounds[2] < foot_span[0] - 1 and sp.distance(arm) > 0.0:
            continue
        th = 0.0
        while arm.intersects(sp) if th == 0.0 else affinity.rotate(arm, th, origin=PIVOT_B).intersects(sp):
            th += 0.05
            if th > 20:
                break
        if th > worst["turn_deg"]:
            worst = {"turn_deg": th, "pin_x": float(px)}
        if th > 0.0:
            # what touched at th = 0: only the foot region (x within the foot span, below the body)?
            ov = arm.intersection(sp)
            if ov.bounds[3] > ARM_UNDERSIDE_Z + 1e-6:
                body_hits.append(float(px))
    lever = math.hypot(FOOT_X - PIVOT_B[0], FOOT_Z - PIVOT_B[1])
    lift = lever * math.sin(math.radians(worst["turn_deg"]))
    k_rot = FOOT_K_N_PER_MM * lever  # N per mm at the foot -> N mm per mm
    P_lift = FOOT_P0_N + FOOT_K_N_PER_MM * lift
    F_carriage = P_lift * math.tan(RAMP + math.atan(MU))
    rs = S.c_to_b(SP, S.REAR_STOP_PIN_X, S.PIN_Z, 0.0)
    fd = S.c_to_b(SP, S.REAR_STOP_PIN_X + 2.7253, S.PIN_Z, 0.0)
    nut_gap = min(Point(NUT_PIVOT).distance(Point(c)) for c in arm.exterior.coords) - NUT_R
    # Hertz, crossed cylinders (pad R3 axis y, shaft R2.5 axis x), point contact, equivalent R sqrt(R1 R2)
    hertz = {}
    for name, E2, nu2 in (("B154 7075", 71.7e3, 0.33), ("B250 Ti-6Al-4V", 113.8e3, 0.34), ("B400 steel", 205e3, 0.29)):
        Es = 1.0 / ((1 - 0.33 ** 2) / 71.7e3 + (1 - nu2 ** 2) / E2)
        F = FOOT_P0_N + FOOT_K_N_PER_MM * (SHAFT_TOP - FOOT_Z)
        Re = math.sqrt(PAD_R * 2.5)
        a = (3 * F * Re / (4 * Es)) ** (1 / 3)
        p0 = 3 * F / (2 * math.pi * a * a)
        hertz[name] = {"F_N": F, "p0_MPa": p0, "tau_max_MPa": 0.31 * p0}
    out = {
        "provenance": "geometry from CAD (spacer, nut, floor line) and BOLT-G design values (assumed); forces simulated by hand",
        "foot": {"x_B": FOOT_X, "pad_bottom_z_on_stop": FOOT_Z, "tang_top_z": TANG_TOP, "shaft_top_z": SHAFT_TOP,
                 "lift_by_shaft_mm": SHAFT_TOP - FOOT_Z, "span_x": foot_span, "rise_to_body_mm": rise},
        "arm_lever_mm": lever,
        "spacer_pass": {"largest_turn_deg": worst, "foot_lift_mm": lift, "foot_force_N": P_lift,
                        "push_on_carriage_N_45deg_mu0.2": F_carriage, "arm_body_contacts_at_pin_x": body_hits[:5],
                        "n_body_contacts": len(body_hits)},
        "arm_down_clearance_mm": {"spacer_rear_stop": arm.distance(rs), "spacer_full_draw": fd.distance(arm) if not fd.intersects(arm) else -1.0,
                                  "nut_swept_circle": nut_gap, "free_string_top": FOOT_Z - STRING_TOP_FREE,
                                  "carriage_string_top": FOOT_Z - STRING_TOP_FREE,
                                  "tang_top_after_step": FOOT_GAP},
        "hertz_pad_R3_on_shaft": hertz,
        "torsion_spring": {"torque_on_stop_Nmm": FOOT_P0_N * lever, "torque_at_lift_Nmm": P_lift * lever,
                           "rate_Nmm_per_deg": FOOT_K_N_PER_MM * lever * lever * math.pi / 180.0},
        "arm_bending_MPa": P_lift * lever / (3.0 * 3.0 ** 2 / 6.0),
        "today_boltspring_vs_spacer": boltspring_overlap(SP),
    }
    (HERE / "hold_arm_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
