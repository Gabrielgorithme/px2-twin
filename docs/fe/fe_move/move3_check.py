"""FE-MOVE3: slow-slide check of the outer plate's moving field (FE-MOVE / FE-MOVE2's step 6, limits unchanged: far
field max |du| <= 0.03, far-field peak and governing peak within 5 %), and the convergence numbers at the peak.

Truth: move3.truth_case (plate + two iglidur W300 sliders in frictional contact, mu 0.2, slider pitch free, 0.5 N1 /
0.5 N2 as bearing loads), solved on Winder (move3.py truth). Live: the stations (moving_outplate_v2) at the same
sample's pins, built exactly as move3_cycle.field does for the pins (no pivot or latched load: the truth frames carry
none). u = vm / 276 MPa on the station mesh's surface nodes (truth interpolated onto them).
Far field: farther than 3.55 + 3.0 mm from the front contact and 4.55 + 5.0 mm from the rear contact (FE-MOVE's
distances) and 2.5 mm from the six held holes. Governing window: the cycle's governing spot, the rear slot's rear end
(box x -190 .. -178, z 5 .. 13, whole thickness), contact zone included.

    python docs/fe/fe_move/move3_check.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import move3 as M3  # noqa: E402
import move3_cycle as MC  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.twin import interpolate  # noqa: E402

GOV = dict(x=(-190.0, -178.0), z=(5.0, 13.0))
# the outline's sharp inner corner near the front screws (frame 83's far-field worst vertex sits 0.6 mm below it):
# each mesh's own surface-node peak within 1 mm is reported beside the interpolated du (FE-MOVE2 decision 6)
CORNER = np.array([-3.31, 11.5, -0.35])
# Session 6: on the 12-12 STEP the corner has its R1.5 radius; the h 0.25 corner truth (6ec23434, old STEP) is not re-run
EXTRA = []


def live_pins(meta, paths, s) -> np.ndarray:
    sc = s["scalars"]
    xR = float(s["poses"]["carriage"]["origin_B"][0])
    n1, n2 = float(sc["carriage_N1_N"]["value"]), float(sc["carriage_N2_N"]["value"])
    pdm = meta["paths"]
    S6 = n1 * MC.interp(paths[0], MC.q_of(pdm[0], xR + 20.0))
    k = 1 if n2 >= 0 else 2
    return S6 + abs(n2) * MC.interp(paths[k], MC.q_of(pdm[k], xR))


def run():
    meta, paths, surf_nodes, _ = MC.load_stations()
    X = fe.load(meta["mesh_fe_key"]).fields()["nodes"][surf_nodes].astype(np.float64)
    d_hold = np.min([np.hypot(X[:, 0] - cx, X[:, 2] - cz) for (cx, cz), _, _ in M3.BODY_HOLES], axis=0)
    gov = (X[:, 0] >= GOV["x"][0]) & (X[:, 0] <= GOV["x"][1]) & (X[:, 2] >= GOV["z"][0]) & (X[:, 2] <= GOV["z"][1])
    ck = json.loads(M3.CKPT.read_text(encoding="utf-8"))["slots"]
    samps = M3.timeline()
    frames = []
    todo = [(f"truth_{i}", i, "station-like truth mesh") for i in M3.FRAMES] + EXTRA
    for slot_name, idx, mesh_note in todo:
        slot = ck.get(slot_name)
        if not slot:
            frames.append(dict(slot=slot_name, sample_index=idx, status="pending"))
            continue
        s, xF, n1, xR, n2 = M3.frame_rows(samps, idx)
        _, zr_con = M3.truth_case(f"s{idx}", xF, n1, xR, n2)
        r = fe.load(slot["key"])
        fd = r.fields()
        vm_t, _ = interpolate(fd["nodes"], fd["tets"][fd["body"] == 0], fd["vm"], X)
        u_t = np.maximum(vm_t, 0.0) / M3.ALLOWABLE
        u_l = MV.vm6(live_pins(meta, paths, s)) / M3.ALLOWABLE
        d_f = np.linalg.norm(X - np.array([xF, M3.Y_MID, 14.9]), axis=1)
        d_r = np.linalg.norm(X - np.array([xR, M3.Y_MID, zr_con]), axis=1)
        far = (d_f > 3.55 + 3.0) & (d_r > 4.55 + 5.0) & (d_hold > 2.5)
        du = np.abs(u_l - u_t)
        i_far = int(np.nonzero(far)[0][int(np.argmax(du[far]))])
        g = gov & (d_hold > 2.5)
        pk = lambda u, m: (float(u[m].max()), X[m][int(np.argmax(u[m]))].round(2).tolist())  # noqa: E731
        (fl, _), (ft, fat) = pk(u_l, far), pk(u_t, far)
        (gl, gat_l), (gt, gat) = pk(u_l, g), pk(u_t, g)
        reac = np.asarray(r["reactions"]["FIX0"], float)
        exp = np.array([M3.SHARE * M3.MU * (abs(n1) + abs(n2)), 0.0, M3.SHARE * (n1 + n2)])
        b0 = np.unique(fd["tets"][fd["body"] == 0])
        mt = np.linalg.norm(fd["nodes"][b0] - CORNER, axis=1) < 1.0
        ml = np.linalg.norm(X - CORNER, axis=1) < 1.0
        corner_own = [round(float(u_l[ml].max()), 5), round(float(fd["vm"][b0][mt].max()) / M3.ALLOWABLE, 5)]
        frames.append(dict(
            slot=slot_name, truth_mesh=mesh_note, sample_index=idx, phase=f"{s['phase']}/{s['segment']}", xF_mm=round(xF, 3), xR_mm=round(xR, 3),
            N1_N=round(n1, 3), N2_N=round(n2, 3), truth_key=slot["key"], n_nodes=r["n_nodes"],
            solve_s=r.get("total_s"), plate_reaction_N=reac.round(2).tolist(), expected_reaction_N=exp.round(2).tolist(),
            far_max_du=round(float(du[far].max()), 5), far_worst_at=X[i_far].round(2).tolist(),
            far_worst_live_truth=[round(float(u_l[i_far]), 5), round(float(u_t[i_far]), 5)],
            far_peak_live_u=round(fl, 5), far_peak_truth_u=round(ft, 5), far_peak_at=fat,
            far_peak_diff_pct=round(100 * (fl / ft - 1), 2),
            gov_peak_live_u=round(gl, 5), gov_peak_truth_u=round(gt, 5), gov_peak_at_live=gat_l, gov_peak_at_truth=gat,
            gov_peak_diff_pct=round(100 * (gl / gt - 1), 2),
            corner_own_peak_live_truth=corner_own,
            corner_own_peak_diff_pct=round(100 * (corner_own[0] / corner_own[1] - 1), 2),
            contact_zone_max_du=round(float(du[~far & (d_hold > 2.5)].max()), 5),
            pass_far_0p03=bool(du[far].max() <= 0.03), pass_far_peak_5pct=bool(abs(fl / ft - 1) <= 0.05),
            pass_gov_peak_5pct=bool(abs(gl / gt - 1) <= 0.05)))
        print(json.dumps(frames[-1]), flush=True)
        del fd, vm_t
    out = json.loads(MC.OUT.read_text(encoding="utf-8")) if MC.OUT.exists() else {}
    out["slow_slide"] = dict(label="simulated", limits="far field max |du| <= 0.03; far-field and governing peaks within 5 %",
                             governing_window=GOV, frames=frames)
    MC.OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    return frames


if __name__ == "__main__":
    run()
