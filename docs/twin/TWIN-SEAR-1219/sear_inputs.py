"""TWIN-SEAR-1219: the twin's inputs for the approved sear stop (Gabriel 12-19 ~20:55, "Yes, apply all"), each with its
source and label, old -> new. Written once here, read by the build (data/twin/builds/p2_sized.json latch.sear_spring
holds the latch torque) and by the Play toy's release replay (px2_twin/toy/toy_trigger.py).

  spring  stock 1.4 mm wire / OD 7 / 3 turns / 180 deg legs (Amazon.fr B0CZYLVJ4M, P02 variant B0CZY5CYMH), rate from
          the coil formula (SEAR-CAD spring_s18), leg S1 9.4 / S2 7.0 (SEAR-CAD session 20 SearSpring), installed
          192.0 deg (A. Slider, SEAR-CAD s20 / SEAR-ASM), coil on pin D B(-210.50, 12.25); closing torque on the sear
          at the latch = the middle of the bench acceptance band 40.5-43.1 N mm (bench sheet Part D item 8); the
          closing curve over the sear's opening from SEAR-CAD's own wire model (docs/trig_stops/sear_session4.py
          track + tune at the new coil axis, as spring_s18.py runs it), held at its last tracked value past the end
          of the track (assumed);
  sear    mass and inertia about the pivot from CAD: the 7075-T6 body (Sear.SLDPRT as saved 12-19, STEP read-back
          947.529 mm3, CAD-RESYNC-1219) and the steel parts that turn with it (roller bush, axle, 9 needles, nose
          dowel), volume integrals of the 12-20 export meshes (CAD-RESYNC-1219 mesh set px2_2026-12-20) about the sear
          pivot, densities assumed (7075-T6 2.81, steel 7.85 g/cm3); the roller's spin on its needles is free, so the
          roller and needles count with their mass at their centre only;
  stop    the flat lug on the Flexfill 98A block (StopBlock98A on BackerBar7075): first contact 33.4 deg open from the
          latch (SEAR-CAD s17/s18 design, SEAR-ASM read in CAD), the drawn block's rubber profile t(r) (SEAR-CAD
          flatface_s18.json blocks real_b2.5, W 8.1 mm), its law M = E_c W sin(dtheta) int r^2/t dr (SEAR-CAD's linear
          Winkler law, estimate), E_c over the 98A band 42.3-200 MPa (SEAR-CAD session 14 / 18), Play shows the nominal
          Gent 66.9 MPa (assumed).
          CAD-RESYNC-1220 (coordinator note 12-20 ~11:45): W and t(r) are now measured on the saved StopBlock98A in the
          mesh set (block_measured()): t(r) = the chord through the block's section along the face normal at each
          radius of the radial front face (r 6.0..9.75 from the pivot), W = the y overlap of the block (-5.5..2.6)
          with the sear lug at first contact (-5.25..3.5) = 7.85 mm. The same measurement on px2_2026-12-20 gives
          the drawn stepped profile exactly (I2 58.0085 vs SEAR-CAD's 58.0093); on px2_2026-12-21 the back is
          SEAR-BACKER's flat line on the HSS bar. The sear body is the 12-21 read (SEAR-EDGE's rounded Sear).

    python docs/twin/TWIN-SEAR-1219/sear_inputs.py   -> data/twin/builds/p2_sized_sear_stop.json
Labels: spring data assumed (stock part, coil formula); geometry measured (CAD read-back, export meshes) or simulated
(2D wire model); densities and the 98A modulus assumed; the stop law an estimate (SEAR-CAD).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "twin" / "builds" / "p2_sized_sear_stop.json"
MESH_SET = "px2_2026-12-21"   # CAD-RESYNC-1220 (was px2_2026-12-20)
PIVOT_B = (-195.4327, 9.5901)          # sear pivot, frame B (x, z): SEAR-CHK / TRIG-FIX, CAD-RESYNC-1219 sear_profiles.py
RHO_7075, RHO_STEEL = 2.81e-3, 7.85e-3  # g/mm3, assumed
PIN_D = (-210.5, 12.25)
LEG_S1, LEG_S2 = 9.4, 7.0
INSTALLED_DEG = 192.0
LATCH_BAND = (40.5, 43.1)
LATCH_NMM = round(0.5 * (LATCH_BAND[0] + LATCH_BAND[1]), 2)   # 41.8
SPRING_TURNING = {   # node -> (density, own-axis inertia counted): what turns with the sear about its pivot
    "SearRollerAxle#1": (RHO_STEEL, True), "SearRoller#1": (RHO_STEEL, False), "3x10 Dowel#5": (RHO_STEEL, True),
    **{f"SearNeedle#{i}": (RHO_STEEL, False) for i in range(1, 10)}}


def spring():
    for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw", "docs/sear_chk", "docs/trig_stops2"):
        sys.path.insert(0, str(ROOT / p))
    import pind_s15 as P
    import sear_session4 as S4
    import spring_s18 as SS
    P.env()
    pd = SS.axis(PIN_D)
    rows = S4.track(LEG_S1, pd)
    s0 = next(r for r in rows if r["sear_deg"] == 0.0)
    fit, curve = S4.tune(SS.SP, rows, LATCH_NMM / s0["ratio"])
    rate = S4.rate_sig(SS.SP)[0]
    cv = [[round(-c["sear_deg"], 3), round(c["closing_Nmm"], 3)] for c in curve]   # opening deg (+ = open), N mm
    cv.sort()
    return {
        "part": "stock torsion spring d 1.4 x OD 7 x 3 turns, 180 deg legs, Amazon.fr B0CZYLVJ4M (P02 variant "
                "B0CZY5CYMH, HW-LIST5)",
        "wire_d_mm": SS.SP["d"], "mean_D_mm": SS.SP["D"], "OD_mm": SS.SP["D"] + SS.SP["d"], "turns": SS.SP["n"],
        "rate_Nmm_per_deg": round(rate, 3),
        "rate_source": "coil formula E d^4 / (64 D n), E 206 GPa (docs/trig_stops/sear_session4.py rate_sig; SEAR-CAD "
                       "spring_s18.json 12.846), assumed",
        "leg_S1_mm": LEG_S1, "leg_S2_mm": LEG_S2,
        "legs_source": "SEAR-CAD session 20 SearSpring (S1 5.5 -> 9.4, S2 7.0 unchanged), from CAD",
        "installed_included_deg": INSTALLED_DEG,
        "installed_source": "A. Slider assembly, SEAR-CAD session 20 / SEAR-ASM re-mate, from CAD (SEAR-CAD's wire "
                            "model gives %.1f, the HW-LIST5 jig 192.4)" % fit["installed_included_deg"],
        "pin_D_B": list(PIN_D), "coil_axis_B": [round(v, 3) for v in pd],
        "pin_D_source": "SEAR-CAD session 21 edit (2): six slider plates, from CAD (fe_steps.json holes_new)",
        "latch_closing_Nmm": LATCH_NMM, "latch_band_Nmm": list(LATCH_BAND),
        "latch_source": "middle of the bench acceptance band (docs/trigger_hw/bench_sheet.md Part D item 8: latch "
                        "closing 40.5-43.1 N mm keeps the cocking balance >= 1.5; SEAR-CAD spring_s18.json), assumed",
        "closing_curve": {"opening_deg_Nmm": cv, "tracked_to_opening_deg": round(-rows[-1]["sear_deg"], 2),
                          "beyond": "held at the last tracked value (assumed)",
                          "source": "SEAR-CAD's wire model (sear_session4.track at the new coil axis, tune to the "
                                    "latch closing above), simulated 2D on assumed spring data"},
        "fit": {k: fit[k] for k in ("T0_Nmm", "preload_deg", "free_included_deg", "sigma_over_Rm")},
        "old": {"twin_latch_Nmm": 15.0, "twin_latch_source": "preset trigger_v3_candidate latch.sear_spring_torque_Nmm "
                                                            "(Run 1 placeholder, assumed)",
                "release_model_latch_Nmm": 28.13, "release_model_source": "TRIG-HW 1.2 mm spring curve "
                                                                         "(docs/trigger_hw/trig_hw.json sear_spring)"},
    }


def sear_inertia():
    import trimesh
    sc = trimesh.load(ROOT / "px2_twin" / "web" / "3d" / "meshes" / MESH_SET / "px2.glb", force="scene")
    cad = json.loads((ROOT / "docs/cad/CAD-RESYNC-1220/sear_cad_profiles_2026-12-21.json").read_text(encoding="utf-8"))
    rows, tot = [], 0.0

    def body(node):
        T, g = sc.graph[node]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        c = m.center_mass
        d2 = (c[0] - PIVOT_B[0]) ** 2 + (c[2] - PIVOT_B[1]) ** 2
        return m, c, d2

    m, c, d2 = body("Sear#1")
    k = cad["step_volume_mm3"] / float(m.volume)               # the export mesh to the CAD read-back volume
    I_body = (float(m.moment_inertia[1, 1]) + float(m.volume) * d2) * k * RHO_7075   # g mm2
    mass = cad["step_volume_mm3"] * RHO_7075
    rows.append({"node": "Sear#1", "material": "7075-T6", "volume_mm3": cad["step_volume_mm3"], "mass_g": round(mass, 4),
                 "com_dist_mm": round(math.sqrt(d2), 3), "I_pivot_g_mm2": round(I_body, 2)})
    tot += I_body
    for node, (rho, own) in SPRING_TURNING.items():
        m, c, d2 = body(node)
        I = ((float(m.moment_inertia[1, 1]) if own else 0.0) + float(m.volume) * d2) * rho
        rows.append({"node": node, "material": "steel", "volume_mm3": round(float(m.volume), 3),
                     "mass_g": round(float(m.volume) * rho, 4), "com_dist_mm": round(math.sqrt(d2), 3),
                     "own_axis_counted": own, "I_pivot_g_mm2": round(I, 2)})
        tot += I
    return {"mass_g": round(mass, 3), "mass_source": "Sear.SLDPRT 12-21 (SEAR-EDGE's rounded Sear); STEP read-back "
                                                     "%.3f mm3 x 2.81 g/cm3 (CAD-RESYNC-1220), from CAD" % cad["step_volume_mm3"],
            "I_body_kg_m2": I_body * 1e-9, "I_total_kg_m2": tot * 1e-9, "parts": rows,
            "pivot_B": list(PIVOT_B), "mesh_set": MESH_SET,
            "source": "volume integrals of the %s export meshes (trimesh, parallel axis to the sear pivot), scaled to "
                      "the CAD volume for the body; densities assumed (7075-T6 2.81, steel 7.85 g/cm3); the roller "
                      "and needles spin free on the axle: mass at their centre only" % MESH_SET,
            "old": {"I_sear_kg_m2": 2.6255183788338593e-07,
                    "source": "docs/trig_stops/release_model.py INPUTS: 5.56 g 4140 sear x rg^2 of the old silhouette "
                              "(body only, no pins)"}}


FACE_B = ((-199.2891, 14.1864), (-201.6996, 17.0591))   # the block's front face in frame B (x, z): r 6.0 .. 9.75, radial
LUG_Y = (-5.25, 3.5)                                     # sear lug y at first contact (mesh: the sear points on the face)


def block_measured(mesh_set=MESH_SET):
    """CAD-RESYNC-1220: t(r) and the loaded width W of the saved StopBlock98A in ``mesh_set`` (frame B). The block is a
    prism along y: its section at y_min, the chord along the front face's inward normal at each radius 6.0..9.75 step
    0.25 (the last a hair inside the corner); W = the y overlap of block and lug."""
    sys.path.insert(0, str(ROOT))
    from shapely.geometry import LineString, Point, Polygon
    from tools.fe import twin
    V = np.asarray(twin.part_mesh("StopBlock98A#1", mesh_set, merged=True).vertices)
    y0, y1 = float(V[:, 1].min()), float(V[:, 1].max())
    sec = V[np.abs(V[:, 1] - y0) < 1e-3][:, [0, 2]]
    c = sec.mean(0)
    poly = Polygon(sec[np.argsort(np.arctan2(sec[:, 1] - c[1], sec[:, 0] - c[0]))])
    assert poly.is_valid
    pv, A, B = np.array(PIVOT_B), np.array(FACE_B[0]), np.array(FACE_B[1])
    u = (B - A) / np.linalg.norm(B - A)
    n = np.array([-u[1], u[0]])
    if not poly.contains(Point(*(A + 0.5 * u + 0.1 * n))):
        n = -n
    assert abs(float(u[0] * (A - pv)[1] - u[1] * (A - pv)[0])) < 1e-3          # the face is radial
    r = np.arange(6.0, 9.75 + 1e-9, 0.25)
    t = np.array([LineString([pv + min(x, 9.7495) * u - 0.01 * n, pv + min(x, 9.7495) * u + 20 * n]).intersection(poly).length
                  for x in r])
    W = min(y1, LUG_Y[1]) - max(y0, LUG_Y[0])
    return {"r": r, "t": t, "W": W, "block_y": (y0, y1), "section_area_mm2": float(poly.area)}


def stop():
    ff = json.loads((ROOT / "docs/sear_cad/flatface_s18.json").read_text(encoding="utf-8"))
    b = ff["blocks"]["real_b2.5"]
    bm = block_measured()
    r, t = bm["r"], bm["t"]
    I2 = float(np.trapezoid(r ** 2 / t, r))
    I2_drawn = float(np.trapezoid(np.array(b["r"]) ** 2 / np.array(b["t"]), np.array(b["r"])))
    E = {k: b[k]["E_c_MPa"] for k in ("soft_gent", "nominal_gent", "stiff_gent", "nominal_secant", "stiff_secant")}
    return {"first_contact_open_deg": 33.4,
            "first_contact_source": "SEAR-CAD s17/s18 design (flatface_s17.py A0 -33.4 deg, today's release timing "
                                    "kept); SEAR-ASM measured -33.4 deg in A. Slider (data/cad_snapshots/"
                                    "2026-12-20_SEAR-ASM.json), from CAD",
            "room_end_open_deg": 48.5, "width_mm": round(bm["W"], 4), "r_mm": [round(float(v), 3) for v in r],
            "t_mm": [round(float(v), 3) for v in t], "I2_mm2": round(I2, 4),
            "block_source": ("measured on the saved StopBlock98A, mesh set %s (CAD-RESYNC-1220 block_measured(): chord "
                             "along the face normal, W = y overlap of block %.2f..%.2f and lug %.2f..%.2f)"
                             % (MESH_SET, bm["block_y"][0], bm["block_y"][1], LUG_Y[0], LUG_Y[1])),
            "drawn_design": {"width_mm": 8.1, "I2_mm2": round(I2_drawn, 4), "W_I2": round(8.1 * I2_drawn, 2),
                             "source": "SEAR-CAD flatface_s18.json blocks real_b2.5 (the stepped back, block length)"},
            "W_I2": round(bm["W"] * I2, 2),
            "law": "M = E_c W I2 sin(dtheta) about the sear pivot, dtheta = opening past first contact; strain "
                   "e(r) = r sin(dtheta) / t(r) (SEAR-CAD flatface_s18.py block_rows, linear Winkler layer, estimate)",
            "E_c_MPa": E, "E_c_play": "nominal_gent",
            "E_c_source": "Flexfill 98A band (SEAR-CAD session 14 tpu98a_band, session 18), assumed / estimate",
            "elastic": True,
            "elastic_note": "no restitution loss (the toy replay's undamped contacts, an upper bound on the rebound)",
            "check": {k: {"408": b[k]["408"], "600": b[k]["600"]} for k in E},
            "check_source": "SEAR-CAD's judged rows on the drawn design profile (real_b2.5, W 8.1), kept as judged",
            "old": {"open_deg": 34.69, "arm_mm": 5.333810103725109, "k_N_per_m": 1.5e7,
                    "source": "TRIG-HW hard Ø2 pin stop with the round sleeve (docs/trig_stops/release_model.py "
                              "INPUTS sear_stop, K_HARD)"}}


def main():
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "task": "TWIN-SEAR-1219",
           "decision": "Gabriel 12-19 ~20:55 'Yes, apply all (Recommended)' (run2/lock/7_order_and_later.md)",
           "spring": spring(), "sear": sear_inertia(), "stop": stop()}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"latch": out["spring"]["latch_closing_Nmm"], "rate": out["spring"]["rate_Nmm_per_deg"],
                      "tracked_to": out["spring"]["closing_curve"]["tracked_to_opening_deg"],
                      "mass_g": out["sear"]["mass_g"], "I_body": out["sear"]["I_body_kg_m2"],
                      "I_total": out["sear"]["I_total_kg_m2"], "I2": out["stop"]["I2_mm2"]}))


if __name__ == "__main__":
    main()
