"""LIMB-ROOT twin-ready fields: the solved 2D root and tip fields (nominal material, mu 0.2, base mesh), resampled on
a regular (s, n) grid, written to data/fe_fields/limb_root/<root|tip>_<state>.json (format px2.fe_field2d v1).
Read from the cached CalculiX results in scratch/limb_root (re-solved locally only when missing).
For LIMB-ROOT-TWIN: the limb's root lies on the root frame (s along (cos15, sin15) from B(-286.43, 72.74) per limb,
n = (-sin15, cos15), mirrored like FE-LIMB's mirror_parts); the tip grid is in the clamp frame (a from the exit, s =
182 + a along the deformed limb). Fibre strain eps_x in %, sig_n (through-thickness) and tau (interlaminar shear,
s-n plane) in MPa, contact pressure on the faces in MPa on the 25 mm flat. Label: simulated (loads), assumed (material).
Run: PYTHONPATH=. python docs/fe/limb_root/export_fields.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import root2d as R  # noqa: E402
import tip2d as TP  # noqa: E402

OUTD = R.REPO / "data" / "fe_fields" / "limb_root"
STATES = ["brace", "full", "rear_stop", "shot", "full_E40", "rear_stop_E40"]


def grid_field(c, x_lo, x_hi, dx, ny=11):
    from scipy.interpolate import griddata
    from tools.fe.ccx import read_frd
    d, L = c["deck"], c["L"]
    frd = c["inp"].with_suffix(".frd")
    if not frd.exists():
        R.run_deck(c["inp"])
    r = read_frd(frd, len(d.nodes))
    X = np.array(d.nodes)
    ids = np.unique(L[L > 0]) - 1
    S = r["STRESS"][ids]
    eps = R.strain_x(S, c["m"], c["E1"]) * 100
    xs = np.round(np.arange(x_lo, x_hi + 1e-9, dx), 4)
    ns = np.linspace(-R.T / 2, R.T / 2, ny)
    G = np.array([[x, n] for n in ns for x in xs])
    f = lambda v: griddata(X[ids], v, G, method="linear").reshape(ny, len(xs))
    return xs, ns, f(eps), f(S[:, 1]), f(S[:, 3])


def main():
    OUTD.mkdir(parents=True, exist_ok=True)
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    for kind, mk, lo, hi in (("root", R.root_case, -58.0, 44.0), ("tip", TP.tip_case, -24.0, 17.0)):
        for stn in STATES:
            c = mk(stn)
            xs, ns, eps, sn, tau = grid_field(c, lo, hi, 0.25)
            row = next((o for o in res.get(kind, []) if o.get("state") == stn and o.get("mat", "nom") == "nom"
                        and o.get("mu") == 0.2 and o.get("dens", 1) == 1), None)
            rnd = lambda a, k=5: [[None if not np.isfinite(v) else round(float(v), k) for v in rr] for rr in a]
            js = dict(format="px2.fe_field2d", version=1, source="LIMB-ROOT", kind=kind, state=stn,
                      label="simulated (twin p2_sized loads), material assumed (nominal), geometry CAD",
                      frame=("root: s along (cos15, sin15) from the clamp point B(-286.43, 72.74), n = (-sin15, cos15) "
                             "= tension face" if kind == "root" else
                             "tip: a along the LimbClamp slot from the exit (s 182), + into the slot; n as the root"),
                      x_name="s_mm" if kind == "root" else "a_mm", x=xs.tolist(), n=ns.round(4).tolist(),
                      eps_x_pct=rnd(eps), sig_n_MPa=rnd(sn, 3), tau_MPa=rnd(tau, 3),
                      faces=row["profile"] if row and "profile" in row else None,
                      summary={k: v for k, v in (row or {}).items() if k != "profile"},
                      allowable=dict(strain_pct=0.77, name="limb life strain 0.77 % (DESIGN_LOCK 2); display 0.78 %"),
                      masked=dict(
                          regions=([dict(quantity="eps_x_pct", x=[row["crown_contact_s"][0] - 0.3, row["crown_contact_s"][1] + 0.3],
                                         n=[-2.5, -2.0], note="compression-face surface at the crown contact edge: not "
                                         "converged (stick/slip edge singularity, -0.84 -> -0.91 % at full draw with the mesh "
                                         "doubled); read the face 0.3 mm outside the contact")]
                                   if kind == "root" and row and row.get("crown_contact_s") else []),
                          note="the cut ends (root s > 39, tip a < -19) are load-introduction zones: use FE-LIMB's beam field there"))
            p = OUTD / f"{kind}_{stn}.json"
            p.write_text(json.dumps(js, separators=(",", ":")), encoding="utf-8", newline="\n")
            print(p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
