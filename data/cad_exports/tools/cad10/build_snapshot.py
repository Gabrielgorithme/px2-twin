"""Assemble data/cad_snapshots/2026-12-01_anchor_envelope.json from the CAD-10 tool outputs.

Usage: python build_snapshot.py <folder with the tool outputs> <output json>
"""
import json, os, sys

src, dst = sys.argv[1], sys.argv[2]
J = lambda f: json.load(open(os.path.join(src, f), encoding="utf-8"))
carriers = J("carriers.json"); a1 = J("anchors_check.json"); a2 = J("anchors2.json"); s165 = J("search165.json")
limbw = J("limbw.json"); contact = J("contact.json"); passes = J("passes.json"); sims = J("sims.json")
ks = J("knobslot.json"); pm = J("posemargin.json"); fd = J("fulldraw.json"); pocket = J("pocket.json"); roomy = J("roomy165.json")
HERE = os.path.dirname(os.path.abspath(__file__))
AB = json.load(open(os.path.join(HERE, "..", "..", "..", "cad_snapshots", "2026-12-01_asbuilt.json"), encoding="utf-8"))   # CAD-02, merged

PACK = "data/cad_exports/2026-11-30_v1"
Z_TRACK = {"Load": 21.18, "Preload": 21.30}; R_CAB = 1.5
Z_LIMB_LO_TOP, Z_LIMB_HI_BOT = 16.80, 30.00
Z_PRIM_BOT = {"Load": 23.89, "Preload": 24.00}
zg = ks["+Y"]["groove_centre_z"]
assert ks["-Y"]["groove_centre_z"] == zg
assert passes["Load"]["z_at_knob"] == zg and passes["Load"]["z_at_cam"] == Z_TRACK["Load"]

def pick_summary(name):
    v = sims[name]; f = v["points"][-1]; b = v["brace"]
    return dict(post_B=v["post"], Lp_half_mm=round(v["Lp"], 3), Ls_mm=round(v["Ls"], 3), brace_x_B=round(b["x"], 2),
                full_draw=dict(pin_x_B=f["pin_x"], axle_B=[round(c, 3) for c in f["axle"]], phi_deg=round(f["phi"], 2), secondary_tangent_B=[round(c, 2) for c in f["st"]]),
                brace=dict(axle_B=[round(c, 3) for c in b["axle"]], phi_deg=round(b["phi"], 2), secondary_tangent_B=[round(c, 2) for c in b["st"]]),
                n_states=len(v["points"]) + 1)

def cad02_cited():
    cz = AB["cam_and_string_z"]; kn = AB["strings"]["anchors"]["secondary"]["cable_posts"]
    g1, g2 = kn["CableKnob-1"]["groove"], kn["CableKnob-2"]["groove"]
    c = dict(source="data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02, done and merged 2026-12-01 03:21)",
             LeftCam_origin_z=cz["LeftCam_origin_z"], primary_string_z_band=cz["string_z_band"], load_cam_0p12_low=cz["cause"]["reading"],
             cableknob_groove=dict(centre_B={"+Y": g1["centre_B"], "-Y": g2["centre_B"]}, major_r=g1["major_r"], minor_r=g1["minor_r"], floor_r=g1["floor_r"],
                                   lips_z_B=kn["CableKnob-1"]["lips_R7.5_cylinders_z_B"], knob_z_B=kn["CableKnob-1"]["z_range_B"]),
             full_draw_pose=dict(definition=AB["full_draw_pose"]["definition"], provenance=AB["full_draw_pose"]["provenance"], pins_B=AB["full_draw_pose"]["pins_B"]))
    # the same quantities read here from the pack meshes
    d = dict(groove_z=abs(g1["centre_B"][2] - zg), knob_axis_x=abs(g1["centre_B"][0] - ks["+Y"]["axis_B"][0]),
             knob_axis_y_plus=abs(g1["centre_B"][1] - ks["+Y"]["axis_B"][1]), knob_axis_y_minus=abs(g2["centre_B"][1] - ks["-Y"]["axis_B"][1]),
             primary_string_bottom_Load=abs(cz["string_z_band"]["Load_primary"][0] - Z_PRIM_BOT["Load"]), primary_string_bottom_Preload=abs(cz["string_z_band"]["Preload_primary"][0] - Z_PRIM_BOT["Preload"]),
             secondary_track_Load=abs(cz["LeftCam_origin_z"]["Load"] - 2.10 - Z_TRACK["Load"]), secondary_track_Preload=abs(cz["LeftCam_origin_z"]["Preload"] - 2.10 - Z_TRACK["Preload"]))
    c["difference_from_this_file_mm"] = {k: round(v, 4) for k, v in d.items()}
    assert max(d.values()) < 0.005, d
    return c
def gap(cfg, part):
    return passes[cfg]["parts_within_9_mm"][part]["gap_mm"]

cable_lo, cable_hi = round(zg - R_CAB, 2), round(Z_TRACK["Load"] + R_CAB, 2)
snap = {
  "version": "2026-12-01_anchor_envelope",
  "revision": "r4 (rework after audits CAD-10.1, CAD-10.2 and CAD-10.3)",
  "task": "CAD-10", "request": "CAD-1796089052 (STR-02)",
  "frame": "B (mm). +x forward, z up, +y LeftCam / Limb-1 side. Load world = B (identity); Preload mapped to B by the pack's manifest frames.Preload.",
  "provenance": {
    "geometry": "read from the CAD: meshes and Load/Preload transforms of " + PACK + " (CadSnapshot layer, nominal design geometry). Nothing is measured.",
    "poses_through_the_stroke": "simulated: px2_twin draw_force (frozen_2026_11_29 preset, geometry independent of E and width) run with the STR-02 picks (branch task/STR-02 c76c4d3, docs/strings/map.md section 5). STR-02 is not audited and is in rework: its picks may move.",
    "post_size": "assumed: today's CableKnob (CAD: flange R 7.5, groove floor R 6.0, groove centre z %.2f) + 0.5 mm clearance -> post-centre keep-out R 8.0" % zg,
    "pose_margin": "assumed: %.1f mm grown onto every moving footprint (cam, tip clamp stack, limbs; simulated sweeps and CAD poses) before a point is recommended. Sized on the simulated-vs-CAD pose difference, see pose_margin." % pm["M_POSE"],
    "post_height_band": "z 17.99..23.0: the knob flange (18.00..22.00) and up to the plate top, static parts and the mechanism sectioned at 17.99, 18.0, 18.01 and every 0.25 mm from 18.25. 17.99 is 0.01 under the flange bottom, so a face at 18.00 under the flange (the Tensioner ear top flat) is an obstacle with zero clearance, except for a post carried by the ear itself (carriers.Tensioner_ear_*). r3 started the band at 18.01 and missed the ear (audit CAD-10.3); r1-r2 started it at 18.25.",
    "new_hole_rule": "assumed: M6 clearance hole R 3.2 + 3.0 mm wall",
    "polygons": "GeoJSON-like, B (x, y), simplified to 0.25 mm; the areas quoted beside them are those of the unsimplified regions",
    "measured_values": 0,
    "tools": "data/cad_exports/tools/cad10 (README.md gives the order)",
    "mechanism_at_full_draw_and_rear_stop": "derived from CAD geometry: CAD-02's full-draw placement (full_draw_pose.transforms, pin_paths), the rear stop placed from it (mech.py: rear pin x -183.52, 2.73 mm behind full draw), and the front-pin travel from the rear stop forward; not a SolidWorks solve, no interference check",
    "solidworks": "not opened by this task; no CAD file written",
  },
  "frame_check": {
    "source": PACK + "/manifest.json frames.landmarks (CAD-01); plus an independent mesh read here: OutPlateV2 face holes at B(-185.99, z 16.00) and B(-195.09, z 14.31), both sides",
    "residuals_mm": {"nut pivot": 0.0033, "trigger pivot": 0.0033, "lever pivot": 0.0033, "sear pivot": 0.0035},
    "max_residual_mm": 0.0035,
  },
  "cad02_snapshot": "merged (data/cad_snapshots/2026-12-01_asbuilt.json). Its values are cited in cad02_cited. Its full-draw placement of the lever, midarm and carriage (31 components; derived from CAD geometry, not a SolidWorks solve) and its pin paths are in the envelope as keep-outs, from full draw back to the rear stop (rear pin x -183.52, the rearmost pose of every cocking stroke; audit CAD-10.2), and reported in full_draw. The Load configuration itself has the string at the nut and the mechanism stowed.",
  "cad02_cited": cad02_cited(),
  "full_draw": fd,
  "pose_margin": pm,
  "z_band": {
    "secondary_track_z": {"Load": Z_TRACK["Load"], "Preload": Z_TRACK["Preload"], "source": "LeftCam mesh: groove centre (min radius) by sections, = cam axle z - 2.10 (axle 23.279 Load, 23.400 Preload)", "note": "Load cam sits 0.12 mm lower than Preload (CAD-01 observation)"},
    "primary_track_z": {"Load": 25.38, "Preload": 25.50, "source": "LoadPrimaryString mesh centre 25.39 (Load), PreloadPrimaryString 24.0..27.0 and cam groove 25.50 (Preload)"},
    "limb_faces_z": {"lower_limb": [-8.20, Z_LIMB_LO_TOP], "upper_limb": [Z_LIMB_HI_BOT, 55.00], "centres": [4.30, 42.50], "gap": [Z_LIMB_LO_TOP, Z_LIMB_HI_BOT], "source": "25mm Limb-1..4 and 25mm Limb Preload-1..4 meshes (same in Load and Preload)"},
    "tip_clamp_gap_z": {"Load": [18.68, 27.88], "Preload": [18.80, 28.00], "source": "ExtLimbClamp-1/-2 and LimbClamp-1/-2 meshes"},
    "cam_z": {"Load": [19.08, 27.48], "Preload": [19.20, 27.60]},
    "cableknob": {"groove_z": zg, "groove_ring_z": ks["+Y"]["groove_ring_z"], "groove_floor_radius": 6.00, "groove_floor_radius_mesh": ks["+Y"]["groove_floor_radius_mesh"],
                  "flange_radius": ks["+Y"]["flange_radius"], "z": ks["+Y"]["z"],
                  "centre_B": {"+Y": ks["+Y"]["axis_B"], "-Y": ks["-Y"]["axis_B"]},
                  "asymmetry_y_mm": abs(ks["asymmetry_y_mm"]), "asymmetry_cause": ks["asymmetry_cause"],
                  "screw": "M6x16 Countersunk through the knob into the Tensioner ear slot, M6 washer z 11.4..12.9 and nut z 6.4..11.4 under the ear",
                  "source": "CableKnob-1/-2 mesh vertex rings (knobslot.py); M6x16 Countersunk-1/-2, M6 Nut/Washer meshes"},
    "cable": {"diameter": 2 * R_CAB, "z_at_knob": zg, "z_at_cam": Z_TRACK["Load"], "z_occupied_today": [cable_lo, cable_hi],
              "source": "cam track and knob groove (above); the LoadSecondaryString mesh agrees (straight leg z 20.03 -> 21.17). The CAD cable is modelled symmetric (+-27.67 at the knob) while knob-2 is at -27.777"},
    "primary_string_z": {"Load": [Z_PRIM_BOT["Load"], 26.89], "Preload": [Z_PRIM_BOT["Preload"], 27.00]},
    "bolt_and_rail": {"BoltGuide": "|y| <= 3.40, z 20.39..25.34 (bottom rises 20.39 at x -170 to 20.74 at x -60), groove floor 23.23 at x -120 (section)",
                      "body_plates_top_z": 23.00, "outplate_face_y": 12.50,
                      "outplate_material_z_at_x_-120": [[0.0, 3.9], [8.1, 14.9], [19.1, 23.0]],
                      "bolt": "no bolt part in the CAD; bolt path taken as the strip |y| <= 3.4 from the string at the nut (x -185.14) forward, above the BoltGuide groove"},
    "free_band_for_cable": {
        "band_z": [Z_LIMB_LO_TOP, Z_PRIM_BOT["Load"]], "bounded_by": "lower limb top face (below), primary string bottom in Load (above)",
        "cable_today_z": [cable_lo, cable_hi],
        "z_bounds_mm": {"to_lower_limb_face": round(cable_lo - Z_LIMB_LO_TOP, 2), "to_primary_string_Load": round(Z_PRIM_BOT["Load"] - cable_hi, 2),
                        "to_primary_string_Preload": round(Z_PRIM_BOT["Preload"] - (Z_TRACK["Preload"] + R_CAB), 2), "to_upper_limb_face": round(Z_LIMB_HI_BOT - cable_hi, 2),
                        "note": "differences of z levels: the least a gap can be wherever the cable goes. The gaps where today's cable really passes each part are in real_gaps_3d_mm."},
        "real_gaps_3d_mm": {"Load": {"lower_limb (25mm Limb-2)": gap("Load", "25mm Limb-2"), "upper_limb (25mm Limb-1)": gap("Load", "25mm Limb-1"), "Tensioner ear": gap("Load", "Tensioner-1")},
                            "Preload": {"lower_limb (25mm Limb Preload-3)": gap("Preload", "25mm Limb Preload-3"), "upper_limb (25mm Limb Preload-1)": gap("Preload", "25mm Limb Preload-1"),
                                        "Tensioner ear": gap("Preload", "Tensioner-1"), "primary string": gap("Preload", "PreloadPrimaryString^PX2-1")},
                            "source": "what_todays_cable_passes"},
        "new_post_groove_height": {"recommended_groove_z": Z_TRACK["Load"], "why": "level with the cam track: today's 1.18 mm drop is 0.6 deg over 109 mm of cable but 3.6..4.7 deg over the 14.5..19.1 mm a B(-95, ..) post leaves at full draw (audit CAD-10.1)",
                                   "z_bounds_then_mm": {"to_lower_limb_face": round(Z_TRACK["Load"] - R_CAB - Z_LIMB_LO_TOP, 2), "to_primary_string_Load": round(Z_PRIM_BOT["Load"] - cable_hi, 2)},
                                   "note": "the anchor checks in this file keep today's groove height (%.2f)" % zg}},
    "what_todays_cable_passes": passes,
  },
  "carriers": carriers,
  "anchors": {"picks_reproduced": {k: pick_summary(k) for k in sims}, "checks_at_own_anchor": a1, "envelope_and_nearest": a2,
              "nearest_clean_to_B(-165,-15)": s165, "pocket_static_gaps": pocket, "roomy_pair_for_B(-165,-15)": roomy},
  "limb_width": {"first_part_met_growing_each_limb": limbw, "holder_contact_bands": contact},
}
json.dump(snap, open(dst, "w", encoding="utf-8"), indent=1)
print("written", dst, os.path.getsize(dst), "bytes")
