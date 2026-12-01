"""Assemble data/cad_snapshots/2026-12-01_anchor_envelope.json from the CAD-10 tool outputs.

Usage: python build_snapshot.py <folder with the tool outputs> <output json>
"""
import json, os, sys

src, dst = sys.argv[1], sys.argv[2]
J = lambda f: json.load(open(os.path.join(src, f), encoding="utf-8"))
carriers = J("carriers.json"); a1 = J("anchors_check.json"); a2 = J("anchors2.json"); s165 = J("search165.json")
limbw = J("limbw.json"); contact = J("contact.json"); passes = J("passes.json"); sims = J("sims.json")

PACK = "data/cad_exports/2026-11-30_v1"
def pick_summary(name):
    v = sims[name]; f = v["points"][-1]; b = v["brace"]
    return dict(post_B=v["post"], Lp_half_mm=round(v["Lp"], 3), Ls_mm=round(v["Ls"], 3), brace_x_B=round(b["x"], 2),
                full_draw=dict(pin_x_B=f["pin_x"], axle_B=[round(c, 3) for c in f["axle"]], phi_deg=round(f["phi"], 2), secondary_tangent_B=[round(c, 2) for c in f["st"]]),
                brace=dict(axle_B=[round(c, 3) for c in b["axle"]], phi_deg=round(b["phi"], 2), secondary_tangent_B=[round(c, 2) for c in b["st"]]),
                n_states=len(v["points"]) + 1)

snap = {
  "version": "2026-12-01_anchor_envelope",
  "task": "CAD-10", "request": "CAD-1796089052 (STR-02)",
  "frame": "B (mm). +x forward, z up, +y LeftCam / Limb-1 side. Load world = B (identity); Preload mapped to B by the pack's manifest frames.Preload.",
  "provenance": {
    "geometry": "read from the CAD: meshes and Load/Preload transforms of " + PACK + " (CadSnapshot layer, nominal design geometry). Nothing is measured.",
    "poses_through_the_stroke": "simulated: px2_twin draw_force (frozen_2026_11_29 preset, geometry independent of E and width) run with the STR-02 picks (branch task/STR-02 c76c4d3, docs/strings/map.md section 5); STR-02 is not audited",
    "post_size": "assumed: today's CableKnob (CAD: flange R 7.5, groove R 6.0 at z 19.99) + 0.5 mm clearance -> post-centre keep-out R 8.0",
    "new_hole_rule": "assumed: M6 clearance hole R 3.2 + 3.0 mm wall to the ear edge",
    "measured_values": 0,
    "tools": "data/cad_exports/tools/cad10 (README.md gives the order)",
    "solidworks": "not opened by this task; no CAD file written",
  },
  "frame_check": {
    "source": PACK + "/manifest.json frames.landmarks (CAD-01); plus an independent mesh read here: OutPlateV2 face holes at B(-185.99, z 16.00) and B(-195.09, z 14.31), both sides",
    "residuals_mm": {"nut pivot": 0.0033, "trigger pivot": 0.0033, "lever pivot": 0.0033, "sear pivot": 0.0035},
    "max_residual_mm": 0.0035,
  },
  "cad02_snapshot": "not merged (CAD-02 in audit, 2026-12-01 03:00). Full-draw carriage and lever placement: not checked. Load = string at the nut, mechanism stowed.",
  "z_band": {
    "secondary_track_z": {"Load": 21.18, "Preload": 21.30, "source": "LeftCam mesh: groove centre (min radius) by sections, = cam axle z - 2.10 (axle 23.279 Load, 23.400 Preload)", "note": "Load cam sits 0.12 mm lower than Preload (CAD-01 observation)"},
    "primary_track_z": {"Load": 25.38, "Preload": 25.50, "source": "LoadPrimaryString mesh centre 25.39 (Load), PreloadPrimaryString 24.0..27.0 and cam groove 25.50 (Preload)"},
    "limb_faces_z": {"lower_limb": [-8.20, 16.80], "upper_limb": [30.00, 55.00], "centres": [4.30, 42.50], "gap": [16.80, 30.00], "source": "25mm Limb-1..4 and 25mm Limb Preload-1..4 meshes (same in Load and Preload)"},
    "tip_clamp_gap_z": {"Load": [18.68, 27.88], "Preload": [18.80, 28.00], "source": "ExtLimbClamp-1/-2 and LimbClamp-1/-2 meshes"},
    "cam_z": {"Load": [19.08, 27.48], "Preload": [19.20, 27.60]},
    "cableknob": {"groove_z": 19.99, "groove_radius": 6.00, "flange_radius": 7.50, "z": [18.00, 22.00], "centre_B": {"+Y": [-188.187, 27.677], "-Y": [-188.187, -27.777]},
                  "asymmetry_y_mm": 0.100, "screw": "M6x16 Countersunk through the knob into the Tensioner ear slot, M6 washer z 11.4..12.9 and nut z 6.4..11.4 under the ear",
                  "source": "CableKnob-1/-2, M6x16 Countersunk-1/-2, M6 Nut/Washer meshes"},
    "cable": {"diameter": 3.0, "z_at_knob": 20.0, "z_at_cam": 21.17, "source": "LoadSecondaryString mesh sections; the CAD cable is modelled symmetric (+-27.67 at the knob) while knob-2 is at -27.777"},
    "primary_string_z": {"Load": [23.89, 26.89], "Preload": [24.00, 27.00]},
    "bolt_and_rail": {"BoltGuide": "|y| <= 3.40, z 20.39..25.34 (bottom rises 20.39 at x -170 to 20.74 at x -60), groove floor 23.23 at x -120 (section)",
                      "body_plates_top_z": 23.00, "outplate_face_y": 12.50,
                      "outplate_material_z_at_x_-120": [[0.0, 3.9], [8.1, 14.9], [19.1, 23.0]],
                      "bolt": "no bolt part in the CAD; bolt path taken as the strip |y| <= 3.4 from the string at the nut (x -185.14) forward, above the BoltGuide groove"},
    "free_band_for_cable": "between the lower limb top 16.80 and the primary string bottom 23.89 (Load); today's cable occupies 18.49..22.68. Clearance: 1.69 to the lower limb (at the knob end, cable bottom 18.49), 1.21 to the primary string bottom (at the cam end, cable top 22.68), 7.32 to the upper limb.",
    "what_todays_cable_passes": passes,
  },
  "carriers": carriers,
  "anchors": {"picks_reproduced": {k: pick_summary(k) for k in sims}, "checks_at_own_anchor": a1, "envelope_and_nearest": a2,
              "nearest_clean_to_B(-165,-15)": s165},
  "limb_width": {"first_part_met_growing_each_limb": limbw, "holder_contact_bands": contact},
}
json.dump(snap, open(dst, "w", encoding="utf-8"), indent=1)
print("written", dst, os.path.getsize(dst), "bytes")
