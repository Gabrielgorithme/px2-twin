"""BOLT-VANES: vane tip positions in frame B as the twin draws them, at the latch and at bolt exit.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/BOLT-VANES/vane_tips.py

Reads the twin service's own answers for the default build (p2_sized): run_info's bolt.fletch (the mesh shot.js draws,
bolt-local frame) and the timeline's bolt pose (origin_B, axis_B, angle_deg) for the 154 / 250 / 400 gr shots. Applies
the pose exactly as shot.js updateBolt does (rotation about axis_B by angle_deg, then translation to origin_B) to the
tip corners and to every mesh vertex. Writes vane_tips.txt next to this file. Positions: the vane geometry is assumed
(bolts_v1.json), the bolt pose is simulated (shot_dynamics) or placed (TWIN-SMOOTH display, before release).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = "p2_sized"
HOLDARM_FRONT_X = -154.80  # BoltHoldArm front x_B over the shaft (CAD 2026-12-07_p2; BOLT-WING section 1)
# BOLT-NOCK: CAD Load pose of the bolt (BOLT-VANES session 2, measured): tang rear face on the axis, top vane TE tip
CAD_REAR_FACE_B = (-181.635, 0.0, 25.5546)
CAD_TOP_TE_TIP_X = -152.667


def rot(axis, ang_deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(ang_deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def main():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin.service import SERVICE

    SERVICE.warm(BUILD)
    c = TestClient(app)
    info = c.get("/api/twin/run_info", params={"build": BUILD}).json()
    F = info["bolt"]["fletch"]
    V = np.array(F["positions"], float).reshape(-1, 3)
    L = [f"BOLT-VANES vane tips in frame B as drawn by the twin, build {BUILD} (mesh: bolt sim fletch, assumed geometry; "
         "pose: the timeline's bolt pose, shot.js updateBolt)", "",
         f"mesh: {len(V)} vertices, {len(F['indices']) // 3} triangles; local extents x {V[:, 0].min():.2f}..{V[:, 0].max():.2f}, "
         f"y {V[:, 1].min():.3f}..{V[:, 1].max():.3f}, z {V[:, 2].min():.3f}..{V[:, 2].max():.3f}; "
         f"largest radius {np.hypot(V[:, 1], V[:, 2]).max():.3f} (design tip radius {F['tip_radius_mm']}, "
         f"plus half the 0.8 thickness at the tip corners)", ""]
    rows_info = {r["target_gr"]: r for r in info["bolt"]["rows"]}
    for gr in (154, 250, 400):
        tl = c.post("/api/twin/timeline", json={"build": BUILD, "n": 241, "include_shapes": False, "bolt_gr": gr,
                                                 "ea_kN": float(info["ea_kN"]["default"])}).json()
        S = tl["samples"]
        withpose = [s for s in S if "bolt" in s.get("poses", {})]
        launch = [s for s in withpose if s["phase"] in ("launch", "after_shot")]
        latch = launch[0]  # release, t = 0: the bolt still at the latch (no bolt pose in trigger_pull frames)
        # exit: the launch sample nearest the shot's exit time (hud.js shotPoint: point_results of shot_dynamics)
        sp = next((p for p in tl.get("point_results", []) if p.get("sim") == "shot_dynamics"), None)
        texit = sp["values"]["t_exit_ms"]["value"] / 1e3 if sp and "t_exit_ms" in sp.get("values", {}) else None
        timed = [s for s in launch if "time_s" in s["scalars"]]
        ex = min(timed, key=lambda s: abs(s["scalars"]["time_s"]["value"] - texit)) if texit is not None else timed[-1]
        d = rows_info[min(rows_info, key=lambda g: abs(g - gr))]
        L.append(f"## {gr} gr shot -> drawn design {d['id']} (length {d['length_mm']}, complete {d['mass_gr']:.1f} gr, "
                 f"vanes {d['vane_mass_g']:.3f} g, margin {d['static_margin_cal']:.2f} cal / {d['static_margin_pct_L']:.1f} % L)")
        for lab, s in (("latch (first launch sample, t 0)", latch), ("exit" + (f" t {texit * 1e3:.3f} ms" if texit else ""), ex)):
            P = s["poses"]["bolt"]
            R = rot(P["axis_B"], P["angle_deg"])
            o = np.array(P["origin_B"], float)
            dp = info["bolt"].get("display_pose")
            if dp:  # BOLT-NOCK: as shot.js updateBolt: rear face STRING_R ahead, on the CAD rest line, pitched with it
                xr = o[0] + dp["rear_face_dx_mm"]
                o = np.array([xr, o[1], dp["axis_z0_mm"] + dp["axis_slope"] * xr])
                R = R @ rot((0.0, 1.0, 0.0), -dp["pitch_deg"])
            W = V @ R.T + o
            L.append(f"  {lab}: bolt origin_B ({o[0]:.3f}, {o[1]:.3f}, {o[2]:.3f}), angle {P['angle_deg']:.3f} deg; "
                     f"fletch x {W[:, 0].min():.3f}..{W[:, 0].max():.3f}, top z {W[:, 2].max():.3f}, lowest z {W[:, 2].min():.3f}")
            for t in F["tips"]:
                te = R @ np.array(t["tip_te"]) + o
                le = R @ np.array(t["tip_le"]) + o
                L.append(f"     vane phi {t['phi_deg']:+5.0f}: tip TE ({te[0]:9.3f}, {te[1]:7.3f}, {te[2]:7.3f})  "
                         f"tip LE ({le[0]:9.3f}, {le[1]:7.3f}, {le[2]:7.3f})  r from axis {math.hypot(*(R.T @ (te - o))[1:]):.3f}")
            if s is latch:
                L.append(f"     trailing edges x {W[:, 0].min():.3f}: {W[:, 0].min() - HOLDARM_FRONT_X:+.3f} ahead of the "
                         f"BoltHoldArm front x {HOLDARM_FRONT_X} (CAD {CAD_TOP_TE_TIP_X - HOLDARM_FRONT_X:.3f}; BOLT-WING 2.17 "
                         f"unpitched; >= 2.0 asked)")
                dc = o - np.array(CAD_REAR_FACE_B)
                L.append(f"     drawn rear face vs CAD Load pose {CAD_REAR_FACE_B}: dx {dc[0]:+.4f} dy {dc[1]:+.4f} "
                         f"dz {dc[2]:+.4f} mm; top TE tip x vs CAD {W[:, 0].min() - CAD_TOP_TE_TIP_X:+.4f} mm")
        L.append("")
    (HERE / "vane_tips.txt").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
