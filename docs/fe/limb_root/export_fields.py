"""LIMB-ROOT twin-ready fields: the solved 2D root and tip fields (nominal material, mu 0.2, base mesh), resampled on
a regular (s, n) grid, written to data/fe_fields/limb_root/<root|tip>_<state>.json (format px2.fe_field2d v1).
Read from the cached CalculiX results in scratch/limb_root (re-solved locally only when missing).
For LIMB-ROOT-TWIN: the limb's root lies on the root frame (s along (cos15, sin15) from B(-286.43, 72.74) per limb,
n = (-sin15, cos15), mirrored like FE-LIMB's mirror_parts); the tip grid is in the clamp frame (a from the exit, s =
182 + a along the deformed limb). Fibre strain eps_x in %, sig_n (through-thickness) and tau (interlaminar shear,
s-n plane) in MPa, contact pressure on the faces in MPa on the 25 mm flat. Label: simulated (loads), assumed (material).
LIMB-CROWN (12-11): the root files are on the chosen crown ROOT_GEO (docs/fe/limb_crown/crowns.py, rocker b3_R140);
their summary comes from docs/fe/limb_crown/results.json and their contact_strain block from LIMB-ROOT 5d's
decomposition on that crown (docs/fe/limb_crown/post.py). The tip files do not depend on the crown (twin loads).
Run: PYTHONPATH=. python docs/fe/limb_root/export_fields.py [root|tip ...]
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
ROOT_GEO = "f_R300e"  # LIMB-CROWN2 pick as drawn (R 300 to 4.0 deg, head 23.3 mm; was "b3_drawn", before that "cad")
CROWN_RES = HERE.parent / "limb_crown" / "results.json"
# TWIN-GAB5: the tip is solved with the loads at the CAD clamp mouth (tip_cad.py; a = 0 at s TIP_EXIT_S)
TIP_LOADS_FILE = HERE / "loads_tip_cad.json"


def _tip_loads():
    return json.loads(TIP_LOADS_FILE.read_text(encoding="utf-8")) if TIP_LOADS_FILE.exists() else None


def crown_contact_strain(stn):
    """LIMB-CROWN: compression face under the crown contact on the chosen crown (bending fit + orthotropic
    half-plane term on the FE pressure, LIMB-ROOT 5d's method, which matched its converged third mesh within 0.3 %)."""
    sys.path.insert(0, str(HERE.parent / "limb_crown"))
    import post
    o = post.decompose(state=stn, geo=ROOT_GEO)
    return dict(note="compression face under the crown contact = bending + the contact's own surface stress "
                     "(orthotropic Hertz: d eps = -(sqrt(E1/E2) - nu12) p / E1). DESIGN_LOCK 2 (12-11): 0.77 % applies at "
                     "full draw; rear stop WARN only. Crown: LIMB-CROWN rocker " + ROOT_GEO,
                hertz_total_min_pct=round(o["comp_total_pct"], 4), bending_part_pct=round(o["bending_pct"], 4),
                contact_part_pct=round(o["contact_part_pct"], 4), base_grid_min_pct=round(o["fe_min_pct"], 4),
                contact_s=[round(v, 3) for v in o["contact_s"]], limit_pct=0.77,
                verdict=("PASS" if -o["comp_total_pct"] <= 0.77 else ("WARN" if stn.startswith("rear_stop") else "FAIL")))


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


def contact_strain(res, stn):
    """Compression-face fibre strain under the crown contact (root): a real local contact strain (bending plus the
    contact's own surface stress), not an artefact. The base grid under-reads it; this gives the converged value."""
    rows = {(o.get("dens", 1), o.get("ref", 1)): o for o in res.get("root", []) + res.get("root_mesh3", [])
            if o.get("state") == stn and o.get("geo", "cad") == "cad" and o.get("mat", "nom") == "nom" and o.get("mu") == 0.2}
    if not rows:
        return None
    m = R.MATERIALS["nom"]
    b = rows[(1, 1)]
    beta = (b["E1"] / m["E2"]) ** 0.5  # orthotropic half-plane: surface sig_s = -sqrt(E1/E2) p under a pressure p
    out = dict(note="compression face under the crown contact: real local contact strain = bending + the contact's own "
                    "surface stress (orthotropic Hertz: d eps = -(sqrt(E1/E2) - nu12) p / E1). Judged against 0.77 % it "
                    "exceeds it at full draw and rear stop; whether the 0.77 % bending rule governs contact compression "
                    "is Gabriel's call (handoff LIMB-ROOT, open question)",
               hertz_local_pct_per_MPa=round(-(beta - m["nu12"]) / b["E1"] * 100, 6),
               hertz_local_at_pmax_pct=round(-(beta - m["nu12"]) * b["p_crown_max_MPa"] / b["E1"] * 100, 4),
               meshes={f"d{k[0]}" + (f"r{k[1]}" if k[1] > 1 else ""): dict(min_pct=o["bot_min_pct"], at_s=o["bot_min_s"],
                                                                          n_nodes=o["n_nodes"]) for k, o in sorted(rows.items())})
    cs = [o for o in res.get("contact_strain", {}).get("rows", []) if o["geo"] == "cad" and o["state"] == stn]
    if cs:
        fine = min(cs, key=lambda o: o["h_contact_mm"])
        out.update(converged_min_pct=round(fine["fe_min_pct"], 4), converged_at_s=round(fine["fe_min_s"], 3),
                   hertz_total_min_pct=round(fine["hertz_total_min_pct"], 4), bending_part_pct=round(fine["bending_pct"], 4),
                   base_grid_under_reads_by_pct=round(fine["fe_min_pct"] - b["bot_min_pct"], 4))
    return out


def main(kinds=("root", "tip")):
    OUTD.mkdir(parents=True, exist_ok=True)
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    cres = json.loads(CROWN_RES.read_text(encoding="utf-8")) if CROWN_RES.exists() else {}
    for kind, mk, lo, hi in (("root", lambda st: R.root_case(st, geo=ROOT_GEO), -58.0, 44.0),
                             ("tip", lambda st: TP.tip_case(st, loads=_tip_loads()), -24.0, 17.0)):
        if kind not in kinds:
            continue
        for stn in STATES:
            c = mk(stn)
            xs, ns, eps, sn, tau = grid_field(c, lo, hi, 0.25)
            if kind == "root":
                row = cres.get(f"geo={ROOT_GEO}|state={stn}")
            else:
                row = next((o for o in res.get(kind, []) if o.get("state") == stn and o.get("mat", "nom") == "nom"
                            and o.get("mu") == 0.2 and o.get("dens", 1) == 1), None)
            rnd = lambda a, k=5: [[None if not np.isfinite(v) else round(float(v), k) for v in rr] for rr in a]
            js = dict(format="px2.fe_field2d", version=1, source="LIMB-CROWN" if kind == "root" else "LIMB-ROOT",
                      kind=kind, state=stn,
                      label="simulated (twin p2_sized loads), material assumed (nominal), geometry CAD"
                            + (f" (crown: LIMB-CROWN {ROOT_GEO})" if kind == "root" else ""),
                      frame=("root: s along (cos15, sin15) from the clamp point B(-286.43, 72.74), n = (-sin15, cos15) "
                             "= tension face" if kind == "root" else
                             f"tip: a along the LimbClamp slot from the exit (s {(_tip_loads() or {}).get('tip_exit_s', 182.0):g}), "
                             "+ into the slot; n as the root"),
                      x_name="s_mm" if kind == "root" else "a_mm", x=xs.tolist(), n=ns.round(4).tolist(),
                      eps_x_pct=rnd(eps), sig_n_MPa=rnd(sn, 3), tau_MPa=rnd(tau, 3),
                      faces=row["profile"] if row and "profile" in row else None,
                      summary={k: v for k, v in (row or {}).items() if k != "profile"},
                      allowable=dict(strain_pct=0.77, name="limb life strain 0.77 % (DESIGN_LOCK 2); display 0.78 %"),
                      contact_strain=(crown_contact_strain(stn) if kind == "root" else None),
                      masked=dict(
                          regions=[],
                          note="the cut ends (root s > 39, tip a < -19) are load-introduction zones: use FE-LIMB's beam field there"))
            p = OUTD / f"{kind}_{stn}.json"
            p.write_text(json.dumps(js, separators=(",", ":")), encoding="utf-8", newline="\n")
            print(p.name, p.stat().st_size)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("root", "tip"))
