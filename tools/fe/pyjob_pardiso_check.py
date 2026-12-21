"""tools/fe/pyjob_pardiso_check.py: a small real in-house FE solve (TET10 cantilever, MKL PARDISO) to compare a
tools.fe.pyjob run on Winder with the same run here. Needs numpy, scipy and pypardiso only.

The beam is 100 x 10 x 10 mm 7075-T6 (E 71 700 MPa), fixed at x = 0, 100 N down (-z) spread over the x = 100 face;
mesh: a structured triangle grid in x-z extruded through the thickness by px2_twin's fe_tet10 (assembly and the
PARDISO solve are the project's own code). Writes <cache>/pyjob_pardiso_check/<tag>/result.json (tip deflection,
peak von Mises, timing) and u.npz.

    python -m tools.fe.pyjob tools/fe/pyjob_pardiso_check.py <tag> --peak-gb 1.5 --code px2_twin/sims/carriage_statics \
        --out <cache>/pyjob_pardiso_check/<tag>
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
# fe_tet10 imports triangle and shapely for its 2D mesher, which this check does not use: stand-ins when absent
for name in ("triangle", "shapely", "shapely.geometry"):
    try:
        __import__(name)
    except ImportError:
        m = types.ModuleType(name)
        m.Polygon = object
        sys.modules[name] = m

import numpy as np  # noqa: E402
import scipy  # noqa: E402

from px2_twin.sims.carriage_statics import fe_tet10 as T  # noqa: E402

L, H, W, E, NU, F = 100.0, 10.0, 10.0, 71700.0, 0.33, 100.0


def grid(nx: int, nz: int):
    xs, zs = np.linspace(0, L, nx + 1), np.linspace(0, H, nz + 1)
    P = np.array([(x, z) for z in zs for x in xs])
    T2 = []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c, d = a + 1, a + nx + 1, a + nx + 2
            T2 += [(a, b, d), (a, d, c)]
    return P, np.array(T2)


def main(tag: str, nx: int = 80, nz: int = 8, layers: int = 8) -> int:
    t0 = time.perf_counter()
    P2, T2 = grid(nx, nz)
    mesh = T.extrude(P2, T2, W, layers)
    K = T.assemble_K(mesh, E, NU)
    X = mesh.nodes
    n = len(X)
    fixed_nodes = np.where(X[:, 0] < 1e-9)[0]
    fixed = np.concatenate([3 * fixed_nodes + k for k in range(3)])
    tip = np.where(X[:, 0] > L - 1e-9)[0]
    f = np.zeros(3 * n)
    f[3 * tip + 1] = -F / len(tip)          # column 1 is z (in-plane height)
    t1 = time.perf_counter()
    u, info, _ = T.solve_identity(K, f, fixed, X, M="pardiso", direct_max_dofs=0)
    t2 = time.perf_counter()
    s = T.nodal_stress(mesh, u, E, NU)
    vm = T.von_mises(s[0] if isinstance(s, tuple) else s)
    tip_uz = float(u[3 * tip + 1].mean())
    beam = -F * L**3 / (3 * E * (W * H**3 / 12))
    cache = Path(os.environ.get("PX2_FE_CACHE") or REPO / "scratch" / "fe_cache")
    out = cache / "pyjob_pardiso_check" / tag
    out.mkdir(parents=True, exist_ok=True)
    res = dict(tag=tag, nodes=int(n), dofs=int(3 * n), tets=int(len(mesh.tets)), solver=info.get("solver"),
               rel_residual=info.get("rel_residual_free"), tip_uz_mm=tip_uz, euler_bernoulli_uz_mm=beam,
               vm_max_MPa=float(np.max(vm)), t_assemble_s=round(t1 - t0, 2), t_solve_s=round(t2 - t1, 2),
               python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)
    np.savez_compressed(out / "u.npz", u=u)
    (out / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "t"))
