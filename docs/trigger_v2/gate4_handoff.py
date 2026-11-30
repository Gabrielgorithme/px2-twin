"""Gate 4: writes data/cad_snapshots/trigger_v3_spec_B.json (the released spec: generator, parameters, profiles,
plus a 'handoff' block with every sketch dimension quoted in 04_handoff.md) and renders 04_handoff_parts.png.
Run from DigitalTwin/:  python docs/trigger_v2/gate4_handoff.py"""
import json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G

r3 = lambda v: [round(float(x), 3) for x in v]
ang = lambda v: round(math.degrees(math.atan2(v[1], v[0])), 2)


def main():
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text())
    params = cand["parameters"]
    p = {**G.DEFAULTS, **params}
    L = G.derive(p); lc = load_snapshot().latch
    nut, fn = G._nut(p, L, lc.nut_poly_rel)
    sear, rings, fs = G._sear(p, L)
    trig, ft = G._trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    N, S, T = L["N"], L["S"], L["T"]
    phi_face = math.degrees(math.atan2(L["C_ns"][1] - N[1], L["C_ns"][0] - N[0]))
    rt = (p["tail_dowel_d_mm"] or p["dowel_d_mm"]) / 2
    t_face_t = np.array([-L["d_t"][1], L["d_t"][0]]); t_face_t = t_face_t if t_face_t[1] > 0 else -t_face_t
    h = {
        "frame": "B (mm): x forward, z up, y lateral. Angles in degrees, CCW from +x in the x-z view.",
        "pivots_B": {"nut": r3(N), "sear": r3(S), "trigger": r3(T), "sear_today": [-195.093, 14.313]},
        "nut": {
            "thickness": 6.6, "material": "7075-T6", "bore": "Ø3 H7 reamed",
            "outline": "CAD NutV2 (claws, string groove, front) with the changes below",
            "periphery_arc": {"centre": "nut pivot", "R": p["ns_R_periphery_mm"], "from_deg": round(phi_face, 2),
                              "to_deg": round(phi_face + p["ns_periphery_span_deg"], 2)},
            "notch_recess": {"from_deg": round(phi_face - p["ns_recess_span_deg"], 2), "to_deg": round(phi_face, 2),
                             "floor_R": p["ns_recess_floor_r_mm"], "note": "material outside R3.3 and in front of the insert face plane removed"},
            "catch_insert": {"face_contact_point_B": r3(L["C_ns"]), "face_normal_deg": ang(L["d_ns"]),
                             "insert": f"{p['blade_t_mm']} x {round(p['ns_blade_len_in_mm'] + p['ns_R_periphery_mm'] - float(np.linalg.norm(L['C_ns'] - N)) - 0.05, 2)} x 6.6, SK5/1095 ~Rc60, ground face",
                             "from_contact_inward_mm": p["ns_blade_len_in_mm"],
                             "pocket": f"{p['blade_pocket_depth_mm']} deep, square ends (engrave + file), face {round(p['blade_t_mm'] - p['blade_pocket_depth_mm'], 2)} proud"},
            "closer_face_setback": {"mm": p["ns_closer_face_trim_mm"], "at_B": r3(N + np.asarray(p["ns_closer_face_pt_rel"]))},
        },
        "sear": {
            "plates": "centre 7.0 (y +-3.45) + two cheeks 1.75 (|y| 3.55..5.30), 7075-T6, Ø3 H7 pivot bore through all",
            "boss_R": p["boss_r_mm"],
            "centre_plate": {"tail_seat_centre_B": r3(L["P_t"]), "seat_R": round(rt + p["dowel_seat_wall_mm"], 2),
                             "outline": "tangent lines boss R to seat R; front trimmed by the midarm arc; dowel stands proud 0.6 toward the trigger",
                             "front_trim_arc": p.get("sear_front_arc")},
            "cheeks": {"nose_hole_centre_B": r3(L["P_n"]), "nose_R": round(p["dowel_d_mm"] / 2 + p["cheek_hole_wall_mm"] + 0.8, 2),
                       "front_limit_x_B": round(p["step_x_B"] - p["step_clear_mm"], 2)},
            "lock_pin": {"centre_B": r3(L["_sear_lock_pin"]) if "_sear_lock_pin" in L else None, "lobe_R": round(p["sear_lock_pin"]["d"] / 2 + 1.55, 2) if p.get("sear_lock_pin") else None,
                         "part": f"ISO 8734 Ø{p['sear_lock_pin']['d']:g}x10.6, press in all three plates" if p.get("sear_lock_pin") else None},
            "nose_dowel": f"ISO 8734 Ø{p['dowel_d_mm']:g}x10, hardened, press fit in the cheeks",
            "tail_dowel": f"ISO 8734 Ø{2 * rt:g}x6, hardened, bonded in the centre-plate seat (>180 deg wrap)",
            "lever_lengths_mm": {"pivot_to_nose_dowel": round(float(np.linalg.norm(S - L["P_n"])), 3),
                                 "pivot_to_tail_dowel": round(float(np.linalg.norm(S - L["P_t"])), 3)},
        },
        "trigger": {
            "outline": "today's TriggerLeft/Right (finger lever, boss, spring seat, 5.25/3.75 steps) with the changes below",
            "blade_insert": {"face_contact_point_B": r3(L["C_st"]), "face_normal_deg": ang(-L["d_t"]),
                             "face_along_deg": ang(t_face_t),
                             "from_contact_down_mm": p["st_blade_len_below_mm"], "from_contact_up_mm": round(p["st_engagement_mm"] + p["edge_break_mm"], 2),
                             "insert": f"{p['blade_t_mm']} thick, SK5/1095 ~Rc60, ground face; top (release) edge = blade spine, stoned R{p['edge_break_mm']}",
                             "pocket": f"{p['blade_pocket_depth_mm']} deep, square ends (engrave + file); 7075 kept {round(p['blade_t_mm'] - p['blade_pocket_depth_mm'], 2)} behind the face within R{p['face_plane_clear_r_mm']} of the contact"},
            "pad_backing_mm": p["trig_backing_mm"],
            "pad_cut_line": p.get("trigger_pad_cut_line"),
            "radius_pivot_to_contact_mm": round(float(np.linalg.norm(T - L["C_st"])), 3),
            "sear_clearance": f"today's outline minus the sear swept over its motion + {p['sear_clear_mm']} (see profile)",
        },
        "edge_break_mm": p["edge_break_mm"], "inside_corner_min_R": p["tool_r_mm"],
    }
    spec = {**cand, "name": "trigger_v3_spec_B",
            "note": "Released Gate 4 spec (generated: do not edit by hand). Same generator and parameters as trigger_v3_candidate.",
            "handoff": h}
    (ROOT / "data/cad_snapshots/trigger_v3_spec_B.json").write_text(json.dumps(spec, indent=1))

    # ---- render: latched assembly + the three parts with their key points ----
    fig, axs = plt.subplots(1, 2, figsize=(17, 8.5), gridspec_kw={"width_ratios": [1.2, 1]})

    def poly(ax, g, **kw):
        for q in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
            ax.add_patch(MP(np.asarray(q.exterior.coords), closed=True, **kw))

    for ax, (xl, zl) in zip(axs, (((-236, -176), (-45, 31)), ((-205, -184), (-3, 20)))):
        for piv, rel in ((N, lc.nut_poly_rel), (np.array([-195.093, 14.313]), lc.sear_poly_rel), (T, lc.trigger_poly_rel)):
            ax.add_patch(MP(np.asarray(rel) + piv, closed=True, fill=False, ec="0.6", ls="--", lw=0.6))
        poly(ax, trig, fc="#8ab", ec="k", lw=0.7, alpha=0.85)
        poly(ax, nut, fc="#9c6", ec="k", lw=0.7, alpha=0.85)
        poly(ax, L["_sear_cheek"], fc="none", ec="#c62", hatch="///", lw=1.0)
        poly(ax, L["_sear_centre"], fc="#e96", ec="k", lw=0.7, alpha=0.9)
        for dw in L["_dowels"]:
            poly(ax, dw, fc="0.25", ec="k")
        for bl in (L["_nut_blade"], L["_trig_blade"]):
            poly(ax, bl, fc="0.1", ec="k")
        for k, nm in (("N", "nut pivot"), ("S", "sear pivot (new hole)"), ("T", "trigger pivot")):
            ax.add_patch(Circle(L[k], 1.5, fc="w", ec="k")); ax.annotate(f"{nm}\n{r3(L[k])}", L[k] + np.array([0.5, -3.2]), fontsize=7)
        if "_sear_lock_pin" in L:
            ax.add_patch(Circle(L["_sear_lock_pin"], 0.75, fc="w", ec="k"))
        for k in ("C_ns", "C_st"):
            ax.plot(*L[k], "rx", ms=8, mew=2)
        ax.set_xlim(*xl); ax.set_ylim(*zl); ax.set_aspect("equal"); ax.grid(alpha=0.3)
        ax.set_xlabel("x_B (mm)"); ax.set_ylabel("z_B (mm)")
    axs[0].set_title("trigger_v3 spec B, latched. Dashed grey: today's parts. Green nut | orange sear centre plate 7.0 | hatched sear cheeks 2 x 1.75 |\n"
                     "dark: Ø3 nose / Ø2 tail dowels and the two SK5 inserts | blue trigger | red x: contacts | white: pivots, sear lock pin", fontsize=8)
    axs[1].set_title("zoom on the latch", fontsize=9)
    fig.tight_layout(); fig.savefig(HERE / "04_handoff_parts.png", dpi=120)
    print(json.dumps(h, indent=1))


if __name__ == "__main__":
    main()
