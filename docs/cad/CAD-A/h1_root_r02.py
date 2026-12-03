"""CAD-A: AS-SIZE's H1 boss FE (docs/as_size/cam_h1_fe.py) re-run with a R0.2 boss root instead of R0.25.

Same model, meshes, loads and BCs; only RHO changes. Writes docs/as_size/cam_h1_fe_r02.json.
    python docs/cad/CAD-A/h1_root_r02.py --h 0.3 0.2
"""
import argparse
import json
import sys
from pathlib import Path

AS = Path(__file__).resolve().parents[2] / "as_size"
sys.path.insert(0, str(AS))
import cam_h1_fe as m  # noqa: E402
import numpy as np  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=float, nargs="+", default=[0.3, 0.2])
    ap.add_argument("--rho", type=float, default=0.2)
    ap.add_argument("--amg", action="store_true", help="AMG-preconditioned CG (rtol 1e-10) instead of Pardiso: same "
                    "system, far less memory (Pardiso ran out of memory at h 0.2 on this PC with other jobs running)")
    a = ap.parse_args()
    m.RHO = a.rho
    if a.amg:
        fe3d, fe = m.fe3d, m.fe

        def solve_amg(mesh, E, nu, f, fixed_nodes):
            K = fe.assemble_K(mesh, E, nu)
            fixed = (3 * fixed_nodes[:, None] + np.arange(3)[None, :]).ravel()
            u, info, _ = fe.solve_identity(K, f, fixed, mesh.nodes, M=None, direct_max_dofs=0)
            avg, elem = fe.nodal_stress(mesh, u, E, nu)
            return u, avg, elem, info

        fe3d.solve = solve_amg
    runs = []
    for h in a.h:
        runs.append(m.run(h))
        r = runs[-1]
        print(json.dumps({k: r[k] for k in ("h", "n_tet", "secs")}), flush=True)
        for k, v in r["regions"].items():
            print("   ", k, v, flush=True)
    fin = runs[-1]["regions"]
    cases = {n: dict(Ts_N=ts, vm_MPa={k: round(v["vm_per_kN"] * ts / 1000, 1) for k, v in fin.items()})
             for n, ts in m.CASES.items()}
    out = dict(task="CAD-A", what=f"cam H1 boss FE of AS-SIZE re-run with root R{a.rho}", root_radius=a.rho,
               provenance="as docs/as_size/cam_h1_fe.json; only the root radius changed",
               runs=runs, cases=cases, yield_MPa=m.SY_7075)
    (AS / f"cam_h1_fe_r{str(a.rho).replace('.', '')}.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
