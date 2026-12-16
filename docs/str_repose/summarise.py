"""STR-REPOSE: tables and LIMB-PATH's pose file from solve.py's results (scratch/str_repose/<case>.json).
    python docs/str_repose/summarise.py
writes docs/str_repose/summary.json (tables, every number labelled) and data/limb_path/str_repose_poses.json (the
Preload and Load poses at today's Tensioner setting, crown f_R300e + TPU root, E37) for LIMB-PATH."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RES = REPO / "scratch" / "str_repose"
TAKE_UPS = (0.715, 1.2, 1.64)

# CAD-A2 (12-03), from CAD: data/cad_snapshots/2026-12-03_CAD-A2_limbs.json poses / limb_shape
CAD_A2 = {
    "brace": dict(axle=(-70.5048, 125.4277), phi=278.74137, tip_deg=15.0 - 4.768, mate="AnglePreloadCam",
                  mate_deg=130.588214),
    "full": dict(axle=(-65.0865, 84.9630), phi=174.60854, tip_deg=15.0 - 20.292, mate="Angle1 (flipped)",
                 mate_deg=41.979387),
}
# the two angle mates hold the cam against the limb tip face: mate = (phi - tip_deg) - C, C from CAD-A2's two poses
MATE_C = [CAD_A2[k]["phi"] - CAD_A2[k]["tip_deg"] - CAD_A2[k]["mate_deg"] for k in ("brace", "full")]

# E37-SWITCH (branch run2/E37-SWITCH, docs/handoffs/E37-SWITCH.md sections 1, 2, 4; simulated): margins at today's
# setting, 154 gr / 250 gr shot at E37 with the as-built tip; loads they scale with
REF = dict(
    F1_cam_H1_fatigue_154=0.90, H6_cam_H1_static_154=1.26, F2_cam_H1_fatigue_250=1.24,
    F5_tensioner_b_fatigue_154=1.12, F10_cam_post_fatigue_154=1.84,
    # TENS-ROOT2: knob (b) static 1.56 at a 154 gr E40 shot (old tip); to E37 + as-built tip x 1/1.0130 (E37-SWITCH)
    T_b_static_154=1.56 / 1.0130,
    rear_stop_holders_E37_N=461.9, loss_model_154_E35_J=11.297, twin_154_E35_J=11.700, eta_best_drop=0.045,
)


def load(name):
    f = RES / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def tk(t):
    return f"{t:g}" if t != 0.715 else "0.71"


def pose_row(label, r, src):
    if r is None:
        return None
    out = dict(label=label, source=src, provenance="simulated")
    for st in ("brace", "full"):
        p = r[st]
        ax = p["axle_xy"]
        c = CAD_A2[st]
        d = dict(axle_B=[round(ax[0], 3), round(ax[1], 3)], phi_deg=round(p["phi_deg"], 3),
                 tip_deg=round(p["tip_deg"], 3), limb_end_B=p["limb_xy"][-1],
                 strain_pct=round(p["strain_pct"], 4), U_J=round(p["U_J"], 3),
                 Tp_N=round(p["Tp_N"], 1), Ts_N=round(p["Ts_N"], 1),
                 d_axle_vs_CAD_A2_mm=round(math.hypot(ax[0] - c["axle"][0], ax[1] - c["axle"][1]), 3),
                 d_axle_vs_CAD_A2_xy=[round(ax[0] - c["axle"][0], 3), round(ax[1] - c["axle"][1], 3)],
                 d_phi_vs_CAD_A2_deg=round(p["phi_deg"] - c["phi"], 3),
                 cam_mate_deg=round(p["phi_deg"] - p["tip_deg"] - float(np.mean(MATE_C)), 3))
        rk = "root_brace" if st == "brace" else "root_full"
        if r.get(rk):
            rd = r[rk]
            d.update(crown_N_per_limb=round(rd["crown_R_N_per_limb"], 1), crown_s=round(rd["crown_s"], 2),
                     cushion_N_per_limb=round(rd["cushion_R_N_per_limb"], 1),
                     rear_holder_N_per_limb=round(rd["rear_R_N_per_limb"], 1),
                     strain_root_pct=round(rd["strain_root_pct"], 4), strain_free_pct=round(rd["strain_free_max_pct"], 4),
                     peak_strain_s=round(rd["peak_strain_s"], 2),
                     gap_to_M3x8_tip_mm_est=round(2.0 - rd["lift_off_screw_zone_mm"], 3))
        out[st] = d
    out["U_full_J"] = round(r["U"], 3)
    out["peak_hook_N"] = round(r["peak_hook"], 1)
    out["latched_hook_N"] = round(r["latched"]["hook_N"], 1) if r.get("latched") else None
    out["rear_stop_hook_seat_N"] = round(r["rear_stop_peak_hook"], 1) if r.get("rear_stop_peak_hook") else None
    out["rear_stop_strain_pct"] = round(r["rear_stop_peak_strain"], 4) if r.get("rear_stop_peak_strain") else None
    out["Lp_mm"], out["Ls_mm"] = round(r["Lp"], 3), round(r["Ls"], 3)
    out["cable_wrap_mm"] = dict(brace=r["paths_brace"]["cable_wrap_len"], full=r["paths_full"]["cable_wrap_len"])
    return out


def pad_press(r, key):
    """TPU squeeze along s (limb +n face minus the cushion face, > 0 = pressed) from the recorded root profile."""
    import sys
    sys.path[:0] = [str(REPO), str(REPO / "docs" / "fe" / "limb_root"), str(REPO / "docs" / "fe" / "limb_crown")]
    from px2_twin.sims.draw_force.root import RootGeometry
    g = RootGeometry(cushion_flat_n=float(r["extra"].get("cushion_n", 2.0)))
    p = r[key]["profile"]
    s = np.asarray(p["s"])
    w = np.asarray(p["w"])
    th = np.asarray(p["th"])
    face = w + 2.5 * np.sqrt(1 + th ** 2)
    cn, _ = g.cushion_n(s)
    sq = face - cn
    k = np.isfinite(cn)
    return dict(s_range=[float(s[k].min()), float(s[k].max())], squeeze_max_mm=round(float(sq[k].max()), 3),
                squeeze_on_flat_mm=[round(float(sq[(s >= 8.4345) & (s <= 15.4345)].min()), 3),
                                    round(float(sq[(s >= 8.4345) & (s <= 15.4345)].max()), 3)])


def thin(pts, step=0.2):
    """Keep points at least `step` mm apart along the polyline, always the first and the last (wrapped cam tracks)."""
    keep = [pts[0]]
    for q in pts[1:-1]:
        if math.hypot(q[0] - keep[-1][0], q[1] - keep[-1][1]) >= step:
            keep.append(q)
    keep.append(pts[-1])
    return keep


def centreline(r, st):
    """Limb centreline in frame B, butt (s -58) to the limb end (s 232): root segment nodes (recorded w(s)), the free
    elastica samples, then the 20 mm held in the LimbClamp, straight along the tip direction."""
    cl = np.asarray(r["limb_clamp_B"], float)
    th0 = math.radians(r["limb_clamp_angle_deg"])
    t0 = np.array([math.cos(th0), math.sin(th0)])
    n0 = np.array([-math.sin(th0), math.cos(th0)])
    p = r["root_brace" if st == "brace" else "root_full"]["profile"]
    s = np.asarray(p["s"])
    w = np.asarray(p["w"])
    root = cl[None, :] + s[:, None] * t0[None, :] + w[:, None] * n0[None, :]
    free = np.asarray(r[st]["limb_xy"], float)
    sj = float(s[-1])
    # limb_xy = 5 root samples (s 0..20) + the free elastica from s_j: drop the root samples (the nodes replace them)
    free = free[5:]
    tip = math.radians(r[st]["tip_deg"])
    end = free[-1] + 20.0 * np.array([math.cos(tip), math.sin(tip)])
    pts = np.vstack([root[:-1], free, end[None, :]])
    s_free = sj + np.r_[0.0, np.cumsum(np.hypot(*np.diff(free, axis=0).T))]
    s_all = np.r_[s[:-1], s_free, s_free[-1] + 20.0]
    return dict(s_mm=[round(float(x), 3) for x in s_all], xy_B=[[round(float(a), 4), round(float(b), 4)] for a, b in pts],
                join_root_free_mm=round(float(np.hypot(*(root[-1] - free[0]))), 4))


def main():
    S = {}
    rows = [
        ("CAD-A2 (12-03, drawn in CAD today)", None, "data/cad_snapshots/2026-12-03_CAD-A2_limbs.json (from CAD)"),
        ("p2_pick, rigid clamp (CAD-A2's build, re-solved on the nut seat)", load("pick_rigid_E37"), "pick_rigid_E37"),
        ("p2_sized, rigid clamp (today's twin)", load("sized_rigid_E37_t0.71"), "sized_rigid_E37_t0.71"),
        ("p2_sized, crown f_R300e, root segment to s 22 (audit 12-16)", load("audit_crown_sj22_E37_t0.71"),
         "audit_crown_sj22_E37_t0.71"),
        ("p2_sized, crown f_R300e, no TPU", load("sized_crown_E37_t0.71"), "sized_crown_E37_t0.71"),
        ("p2_sized, crown f_R300e + TPU pad (NEW)", load("sized_crowntpu_E37_t0.71"), "sized_crowntpu_E37_t0.71"),
    ]
    pose = []
    for label, r, src in rows:
        if r is None and label.startswith("CAD-A2"):
            pose.append(dict(label=label, source=src, provenance="from CAD",
                             brace=dict(axle_B=list(CAD_A2["brace"]["axle"]), phi_deg=CAD_A2["brace"]["phi"],
                                        tip_deg=CAD_A2["brace"]["tip_deg"], cam_mate_deg=CAD_A2["brace"]["mate_deg"]),
                             full=dict(axle_B=list(CAD_A2["full"]["axle"]), phi_deg=CAD_A2["full"]["phi"],
                                       tip_deg=CAD_A2["full"]["tip_deg"], cam_mate_deg=CAD_A2["full"]["mate_deg"])))
        else:
            row = pose_row(label, r, src)
            if row:
                pose.append(row)
    S["pose_table_E37"] = pose
    S["cam_mate_constant_deg"] = MATE_C

    new = load("sized_crowntpu_E37_t0.71")
    if new:
        S["pad_press"] = {st: pad_press(new, k) for st, k in (("brace", "root_brace"), ("full", "root_full"),
                                                              ("rear_stop", "root_rear_stop"))}

    # take-up table
    tu = []
    s154_ref = load("shot_E37_t0.71")
    ts_ref = {int(x["bolt_gr"]): x["Ts_peak_N"] for x in s154_ref["sd"]["rows"]} if s154_ref else {}
    ax_ref = {int(x["bolt_gr"]): x["axle_peak_N"] for x in s154_ref["sd"]["rows"]} if s154_ref else {}
    rs_ref = s154_ref["rear_stop_hook"] if s154_ref else None
    for t in TAKE_UPS:
        rig = load(f"sized_rigid_E37_t{tk(t)}")
        ct = load(f"sized_crowntpu_E37_t{tk(t)}")
        s35 = load(f"shot_E35_t{tk(t)}")
        s37 = load(f"shot_E37_t{tk(t)}")
        row = dict(take_up_mm=round(t, 3), dLs_mm=round(-3.30 - (t - 0.715), 3))
        if rig:
            row.update(strain_rigid_pct=round(rig["peak_strain"], 4), margin_rigid=round(0.77 / rig["peak_strain"], 4),
                       rear_stop_strain_rigid_pct=round(rig["rear_stop_peak_strain"], 4),
                       brace_axle_rigid=[round(v, 3) for v in rig["brace"]["axle_xy"]],
                       full_axle_rigid=[round(v, 3) for v in rig["full"]["axle_xy"]])
        if ct:
            row.update(strain_crowntpu_pct=round(ct["peak_strain"], 4), U_crowntpu_E37_J=round(ct["U"], 3),
                       rear_stop_strain_crowntpu_pct=round(ct["rear_stop_peak_strain"], 4),
                       brace_axle_crowntpu=[round(v, 3) for v in ct["brace"]["axle_xy"]],
                       full_axle_crowntpu=[round(v, 3) for v in ct["full"]["axle_xy"]],
                       brace_phi_crowntpu=round(ct["brace"]["phi_deg"], 3), full_phi_crowntpu=round(ct["full"]["phi_deg"], 3))
        if s35:
            r154 = next(x for x in s35["sd"]["rows"] if x["bolt_gr"] == 154.0)
            r250 = next(x for x in s35["sd"]["rows"] if x["bolt_gr"] == 250.0)
            ke = r154["KE_bolt_J"]
            loss = ke * REF["loss_model_154_E35_J"] / REF["twin_154_E35_J"]
            best = loss - REF["eta_best_drop"] * s35["sd"]["E_shot_J"]
            row.update(U_E35_J=round(s35["U"], 3), E_shot_E35_J=round(s35["sd"]["E_shot_J"], 3),
                       KE154_twin_E35_J=round(ke, 3), v154_twin_E35_mps=round(r154["v_bolt_mps"], 2),
                       KE154_loss_model_E35_J=round(loss, 3), KE154_best_estimate_E35_J=round(best, 3),
                       KE250_twin_E35_J=round(r250["KE_bolt_J"], 3),
                       floor_11J_margin_loss_model_J=round(loss - 11.0, 3), floor_11J_margin_best_J=round(best - 11.0, 3))
        if s37:
            r154 = next(x for x in s37["sd"]["rows"] if x["bolt_gr"] == 154.0)
            r250 = next(x for x in s37["sd"]["rows"] if x["bolt_gr"] == 250.0)
            k154 = ts_ref[154] / r154["Ts_peak_N"]
            k250 = ts_ref[250] / r250["Ts_peak_N"]
            rs_hold = REF["rear_stop_holders_E37_N"] * s37["rear_stop_hook"] / rs_ref
            row.update(U_E37_J=round(s37["U"], 3), latched_E37_N=round(s37["latched"]["hook_N"], 1),
                       rear_stop_seat_E37_N=round(s37["rear_stop_hook"], 1),
                       rear_stop_holders_E37_N_est=round(rs_hold, 1), margin_600N=round(600.0 / rs_hold, 3),
                       hand_worst_E37_N=round(s37["cs"]["worst_hand_hook_N"], 1),
                       margin_120N=round(120.0 / s37["cs"]["worst_hand_hook_N"], 3),
                       Ts154_E37_N=round(r154["Ts_peak_N"], 1), Tp154_E37_N=round(r154["Tp_peak_N"], 1),
                       axle154_E37_N=round(r154["axle_peak_N"], 1), Ts250_E37_N=round(r250["Ts_peak_N"], 1),
                       Ts154_vs_today=round(r154["Ts_peak_N"] / ts_ref[154], 4),
                       axle154_vs_today=round(r154["axle_peak_N"] / ax_ref[154], 4),
                       F1_cam_H1_fatigue_154=round(REF["F1_cam_H1_fatigue_154"] * k154, 3),
                       H6_cam_H1_static_154=round(REF["H6_cam_H1_static_154"] * k154, 3),
                       F2_cam_H1_fatigue_250=round(REF["F2_cam_H1_fatigue_250"] * k250, 3),
                       F5_tensioner_b_fatigue_154=round(REF["F5_tensioner_b_fatigue_154"] * k154, 3),
                       F10_cam_post_fatigue_154=round(REF["F10_cam_post_fatigue_154"] * k154, 3),
                       T_b_static_154=round(REF["T_b_static_154"] * k154, 3))
        tu.append(row)
    S["take_up_table"] = tu

    sens = []
    base = new
    for name, what in (("sens_crowntpu_E35_t0.71", "E 35 instead of 37"),
                       ("sens_crowntpu60_E37_t0.71", "TPU E 60 MPa instead of 30"),
                       ("sens_crowntpu_sq110_E37_t0.71", "cushion overlap 1.10 mm instead of 0.85 (flat n 1.75)"),
                       ("sens_crowntpu_refine2_E37_t0.71", "root mesh refined x2"),
                       ("sens_crowntpu_sj20_E37_t0.71", "root segment to s 20 instead of 22"),
                       ("sized_crown_E37_t0.71", "no TPU pad")):
        r = load(name)
        if r is None or base is None:
            continue
        d = dict(case=name, what=what)
        for st in ("brace", "full"):
            a, b = r[st], base[st]
            d[st] = dict(d_axle_mm=round(math.hypot(a["axle_xy"][0] - b["axle_xy"][0], a["axle_xy"][1] - b["axle_xy"][1]), 4),
                         d_phi_deg=round(a["phi_deg"] - b["phi_deg"], 4), strain_pct=round(a["strain_pct"], 4))
        d["d_strain_full_pts"] = round(r["peak_strain"] - base["peak_strain"], 4)
        d["U_J"] = round(r["U"], 3)
        sens.append(d)
    S["sensitivity_vs_new"] = sens

    S["cable_wrap_check"] = json.loads((HERE / "cable_wrap.json").read_text(encoding="utf-8")) \
        if (HERE / "cable_wrap.json").exists() else None
    (HERE / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")

    # ---------------------------------------------------------------- LIMB-PATH's pose file
    if new:
        poses = {}
        for st, cfg in (("brace", "Preload"), ("full", "Load")):
            p = new[st]
            paths = new[f"paths_{st}"]
            c = CAD_A2[st]
            mate = p["phi_deg"] - p["tip_deg"] - float(np.mean(MATE_C))
            poses[cfg] = dict(
                state="brace (rest, strung)" if st == "brace" else "full draw (string on the nut seat at x_B %.3f)" % p["string_x_B"]
                if "string_x_B" in p else "full draw",
                cam_axle_B=[round(v, 4) for v in p["axle_xy"]], cam_phi_deg=round(p["phi_deg"], 4),
                limb_tip_deg=round(p["tip_deg"], 4),
                cam_angle_mate_deg=dict(name=c["mate"], value=round(mate, 4), CAD_A2=c["mate_deg"],
                                        change=round(mate - c["mate_deg"], 4),
                                        rule="mate = (cam_phi - limb_tip_deg) - %.4f, the constant read from CAD-A2's two poses "
                                             "(both give %.4f / %.4f)" % (float(np.mean(MATE_C)), MATE_C[0], MATE_C[1])),
                change_vs_CAD_A2=dict(axle_mm=[round(p["axle_xy"][0] - c["axle"][0], 4), round(p["axle_xy"][1] - c["axle"][1], 4)],
                                      phi_deg=round(p["phi_deg"] - c["phi"], 4)),
                limb_centreline=centreline(new, st),
                root_contacts=dict(
                    crown_N_per_limb=round(new[f"root_{st}"]["crown_R_N_per_limb"], 1),
                    crown_contact_s_mm=round(new[f"root_{st}"]["crown_s"], 3),
                    tpu_pad_N_per_limb=round(new[f"root_{st}"]["cushion_R_N_per_limb"], 1),
                    tpu_pad_press=S["pad_press"]["brace" if st == "brace" else "full"],
                    rear_holder_N_per_limb=round(new[f"root_{st}"]["rear_R_N_per_limb"], 1),
                    rear_holder_contact_s_mm=round(new[f"root_{st}"]["rear_s"], 3),
                    gap_to_M3x8_tip_mm_est=round(2.0 - new[f"root_{st}"]["lift_off_screw_zone_mm"], 3),
                    gap_note="estimate: STR-08's M3x8 tip at n +4.5 (FrontLimbHolder) minus the limb's tension face lift over "
                             "s 9.18..14.68 (root model's old M3x6 zone); the model's own M3x6 head at n +3.0 (CAD-09) is gone"),
                strain_pct=round(p["strain_pct"], 4), Tp_N_E37=round(p["Tp_N"], 1), Ts_N_E37=round(p["Ts_N"], 1),
                string_primary=dict(wrapped_on_cam=thin(paths["primary_wrapped"]), free=paths["primary_free"],
                                    tangent_point=paths["primary_tangent"], length_half_mm=paths["primary_length_check"]),
                cable=dict(wrapped_on_cam=thin(paths["cable_wrapped"]), free=paths["cable_free"], tangent_point=paths["cable_tangent"],
                           wrap_len_mm=paths["cable_wrap_len"], span_mm=paths["cable_span"],
                           length_mm=paths["cable_length_check"], post_B=new["cable_post_B"]),
            )
        doc = dict(
            task="STR-REPOSE", date="2026-12-16", provenance="simulated",
            model="draw_force (px2_twin.sims.draw_force) on build p2_sized at E 37 GPa (design case), two-support root "
                  "(STR-10 RootOption) on LIMB-CROWN2's crown f_R300e with the pre-squeezed TPU LimbCushion (flat n +2.000, "
                  "E 30 MPa assumed, 7.5 thick, 5.0 wide per limb), root segment to s 28, CAD tip grip (free 212 mm, last "
                  "20 mm held). Today's Tensioner setting: cable take-up 0.71 mm (twin cable change -3.30 mm). Script "
                  "docs/str_repose/solve.py case sized_crowntpu_E37_t0.71; tables docs/handoffs/STR-REPOSE.md.",
            frame="frame B (PX2 assembly frame since CAD-GND, mm; Preload and Load both at offset 0). Left/upper cam and its "
                  "two limbs (y > 0); the other side is the mirror in y. Limb centre planes z_B 45.0 / 1.8 (CAD-A2). "
                  "Limb s: from the twin clamp point B(-286.43, 72.74) along 15.000 deg (s 0), butt at s -58, end at s 232.",
            positions_depend_on_E="slightly (the TPU pad's force does not scale with E): E35 vs E37 moves the axle by the "
                                  "amount in summary.json sensitivity_vs_new",
            string_lengths=dict(Lp_half_mm=round(new["Lp"], 4), Ls_mm=round(new["Ls"], 4),
                                note="draw_force lengths (string centreline, twin path definitions)"),
            poses=poses,
        )
        out = REPO / "data" / "limb_path" / "str_repose_poses.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in S.items() if k != "cable_wrap_check"}, indent=1)[:12000])


if __name__ == "__main__":
    main()
