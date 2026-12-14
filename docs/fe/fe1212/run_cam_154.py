"""FE-1212 item 2: the cam's 154 gr shot peak solved at today's loads (report only, no resize: Gabriel 12-08).

FE-CAM's model and mesh rule verbatim (docs/fe/cam/run_fe_cam.py solve_and_pack: cam_geom LeftCam on its real radii,
full wrapped string loads, frictionless pin, H1 and post root tubes h 0.055, two-density at h_peak 0.030 mm, 7075-T6
Sy 503 MPa), with the loads of the p2_sized build now on main (TWIN-FIX4's re-sized cable): run_build('p2_sized')
shot_dynamics row 154 gr. The cord directions are FE-CAM's live brace-pose directions (get_load_cases); d_prim 0.164
and r_cable 10.621 as FE-CAM. Output: docs/fe/fe1212/cam_154.json.

  python docs/fe/fe1212/run_cam_154.py
"""

from __future__ import annotations

import copy
import gc
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from docs.fe.cam import cam_loads  # noqa: E402
from docs.fe.cam import run_fe_cam as C  # noqa: E402

OUT = Path(__file__).resolve().parent / "cam_154.json"
WHERE = os.environ.get("PX2_FE_WHERE", "local")
SY = 503.0


def today_rows() -> list[dict]:
    from px2_twin.twin.build import run_build
    sd = run_build("p2_sized").sims["shot_dynamics"]
    sd = sd if isinstance(sd, dict) else sd.model_dump()
    return [dict(bolt_gr=r["bolt_gr"], Tp_N=r["Tp_peak_N"], Ts_N=r["Ts_peak_N"], axle_N=r["axle_peak_N"]) for r in sd["rows"]]


def above_yield(r, sy: float = SY) -> dict:
    """Surface area and volume of the cam above Sy (elements whose mean nodal vM > Sy), outside the masked sharp
    z = 0 step corner (FE-CAM not_converged)."""
    f = r.fields()
    X, T, vm = f["nodes"], f["tets"], f["vm"]
    corner = np.array([-63.05, 73.70, 23.32])  # FE-CAM: unfilleted z = 0 step, singular, never quoted
    v4 = X[T[:, :4]]
    vol = np.abs(np.einsum("ij,ij->i", v4[:, 1] - v4[:, 0], np.cross(v4[:, 2] - v4[:, 0], v4[:, 3] - v4[:, 0]))) / 6.0
    cen = v4.mean(1)
    far = np.linalg.norm(cen - corner, axis=1) > 1.0
    hot = (vm[T].mean(1) > sy) & far
    # boundary faces (corner nodes) of the tets: faces that appear once
    faces = np.concatenate([T[:, [0, 1, 2]], T[:, [0, 1, 3]], T[:, [0, 2, 3]], T[:, [1, 2, 3]]])
    key = np.sort(faces, 1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bf = faces[idx[cnt == 1]]
    fv = vm[bf].mean(1)
    fc = X[bf].mean(1)
    a = 0.5 * np.linalg.norm(np.cross(X[bf[:, 1]] - X[bf[:, 0]], X[bf[:, 2]] - X[bf[:, 0]]), axis=1)
    hot_f = (fv > sy) & (np.linalg.norm(fc - corner, axis=1) > 1.0)
    out = dict(volume_mm3=round(float(vol[hot].sum()), 4), surface_mm2=round(float(a[hot_f].sum()), 4),
               n_tets=int(hot.sum()), extent_mm=None)
    if hot_f.any():
        p = fc[hot_f]
        out["extent_mm"] = round(float(np.linalg.norm(p.max(0) - p.min(0))), 3)
        out["centre_B"] = [round(float(v), 3) for v in p.mean(0)]
    del f
    gc.collect()
    return out


def main() -> None:
    rows = today_rows()
    r154 = next(r for r in rows if abs(r["bolt_gr"] - 154.0) < 1e-6)
    lcs = cam_loads.get_load_cases()
    old = lcs["shot_154gr_E35_p2_sized"]
    lc = copy.deepcopy(old)
    lc.update(label="simulated (p2_sized 154 gr peak on main after TWIN-FIX4, E 35 GPa; run_build shot_dynamics)",
              Tp_N=float(r154["Tp_N"]), Ts_N=float(r154["Ts_N"]), axle_sim_N=float(r154["axle_N"]))
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    r, info = C.solve_and_pack("fe1212_cam_shot_154gr_E35_p2_sized_fix4", lc, where=WHERE, converge=True,
                               h_peak=0.030, peak_which="both")
    h1 = info["spots"]["cam_h1_boss_root"]["stress_MPa"]
    ay = above_yield(r)
    # bolt mass at margin 1.0: the H1 root follows Ts (FE-CAM: H1 root rows scale on Ts_N); Ts against bolt mass from
    # today's shot rows, interpolated in log(mass) between the bracketing rows
    ts_star = float(r154["Ts_N"]) * SY / h1
    ms = [r["bolt_gr"] for r in rows]
    ts = [r["Ts_N"] for r in rows]
    m_star = None
    for (m0, t0), (m1, t1) in zip(zip(ms, ts), zip(ms[1:], ts[1:])):
        if (t0 - ts_star) * (t1 - ts_star) <= 0:
            w = (ts_star - t0) / (t1 - t0)
            m_star = float(np.exp(np.log(m0) + w * (np.log(m1) - np.log(m0))))
    res = dict(task="FE-1212", what="cam 154 gr shot peak at today's loads, FE-CAM model and mesh rule",
               loads_today=r154, loads_old=dict(Tp_N=old["Tp_N"], Ts_N=old["Ts_N"], axle_N=old["axle_sim_N"]),
               shot_rows_today=rows, fe=info, h1_root_MPa=h1, h1_root_margin=round(SY / h1, 4),
               above_yield=ay, Ts_at_margin_1_N=round(ts_star, 1), bolt_gr_at_margin_1=m_star,
               bolt_mass_note="H1 root taken proportional to Ts at fixed directions (linear cam, FE-CAM); Ts(m) "
                              "log-interpolated between today's 154/250/400 gr rows (simulated)",
               label="simulated")
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(h1=h1, margin=SY / h1, conv=info["converged"], change=info["change_pct"], ay=ay,
                          ts_star=ts_star, m_star=m_star), default=float), flush=True)


if __name__ == "__main__":
    main()
