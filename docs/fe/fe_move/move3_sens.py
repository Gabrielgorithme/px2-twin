"""FE-MOVE3: sensitivity of the cycle peak (sample 94, front slot end) to the slot friction mu (0, 0.2, 0.3) and to the
pin's patch shape (FE-MOVE's slider profile vs a flat 3 mm patch), in-house on the station mesh (one factorisation).

    python docs/fe/fe_move/move3_sens.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE))

import move3 as M3  # noqa: E402
import move3_cycle as MC  # noqa: E402
import stations_outplate as SO  # noqa: E402
import study as S  # noqa: E402
from px2_twin.sims.carriage_statics import fe_tet10 as tet10  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402


def run(i_peak: int = 94):
    L, s_grid, p_norm = S._pressure_shape()
    case, r, fd, nodes, tets, m_tools, surf_nodes, n_lite = SO.load_mesh()
    ndof = 3 * len(nodes)
    X = nodes[surf_nodes]
    j_pk = int(np.argmin(np.linalg.norm(X - np.array([-165.66, 12.09, 15.02]), axis=1)))
    solver, U_ff, idx_free, m0, t_fac, _ = SO.factorize(case, nodes, tets, m_tools)
    samps = M3.timeline()
    s, xF, n1, xR, n2 = M3.frame_rows(samps, i_peak)
    F_piv, _ = MC.pivot_force(s)
    Fh = 0.5 * F_piv
    wf = SO.wall_faces(m_tools, "front_low")
    wr = SO.wall_faces(m_tools, "rear_low" if n2 >= 0 else "rear_up")
    s_c = float((s_grid * p_norm).sum() / p_norm.sum())
    prof = lambda p: (lambda xg: np.interp(xg[:, 0] - p + s_c, s_grid, p_norm, left=0.0, right=0.0))  # noqa: E731
    flat = lambda p: (lambda xg: (np.abs(xg[:, 0] - p) <= 1.5).astype(float))  # noqa: E731
    piv = SO.bearing_unit(m_tools, M3.PIVOT, (Fh / np.linalg.norm(Fh)).tolist(), ndof) * float(np.linalg.norm(Fh))
    sz = -0.5 if n2 >= 0 else 0.5
    out = {}
    Fs, names = [], []
    for mu in (0.0, 0.2, 0.3):
        for shape, fn in (("profile", prof), ("flat3", flat)):
            F = (tet10.face_load(m0, wf, fn(xF), [-0.5 * mu * n1, 0.0, -0.5 * n1])
                 + tet10.face_load(m0, wr, fn(xR), [-0.5 * mu * abs(n2), 0.0, sz * abs(n2)]) + piv)
            Fs.append(F)
            names.append(f"mu{mu:g}_{shape}")
    gL0, _ = tet10._grad_bary(nodes[tets[:, :4]])
    cnt = np.zeros(len(nodes))
    np.add.at(cnt, tets.ravel(), 1.0)
    smap = np.full(len(nodes), -1, dtype=np.int64)
    smap[surf_nodes] = np.arange(len(surf_nodes))
    ctx = (tets, tet10._iso_D(SO.E_OUT, SO.NU_OUT), gL0, (1.0 / np.maximum(cnt, 1.0))[surf_nodes], smap[tets])
    St = S._solve_rhs_batch(solver, U_ff, idx_free, m0, surf_nodes, Fs, stress_ctx=ctx)   # 6061-T6 stresses
    for k, nm in enumerate(names):
        vm = MV.vm6(St[:, :, k])
        out[nm] = dict(u_at_slot_end=round(float(vm[j_pk]) / M3.ALLOWABLE, 4), u_max=round(float(vm.max()) / M3.ALLOWABLE, 4),
                       at=X[int(np.argmax(vm))].round(2).tolist())
        print(nm, out[nm], flush=True)
    base = out["mu0.2_profile"]["u_at_slot_end"]
    for nm in names:
        out[nm]["vs_base_pct"] = round(100 * (out[nm]["u_at_slot_end"] / base - 1), 2)
    d = json.loads(MC.OUT.read_text(encoding="utf-8")) if MC.OUT.exists() else {}
    d["sensitivity_s94"] = dict(label="simulated (in-house, station mesh)", sample=i_peak, cases=out)
    MC.OUT.write_text(json.dumps(d, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    run()
