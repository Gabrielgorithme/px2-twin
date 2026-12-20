"""HSS-FATIGUE: the slot-edge table from slot_fe.json: per side the peaks (vM, max / min principal), the bearing force on
each wall from the plate's reaction resolved on the wall normals (frictionless contact: the end wall carries the U
component, the back wall the P component; CalculiX's corner-node CPRESS integral over-counts at the contact edges, so it
is not used for force), the average bearing = force / area on (a) the nominal flat wall in the plate (flat length x
1.75 mm: plate 2.0 minus the 0.25 inner-face edge break) and (b) the FE contact patch; u against 460 (600 N, static)
and 369.8 (408 N, fatigue R 0 25 000 cycles), SEAR-7075B.

    python docs/hss_fatigue/slot_table.py   -> docs/hss_fatigue/slot_table.json (+ markdown on stdout)
Labels: simulated (CalculiX), nominal areas from the slot geometry.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "docs/sear_margin/fe"))
import hss_geom as G  # noqa: E402

LIMIT = {600: 460.0, 408: 369.8}
T_EFF = 2.0 - 0.25
FLAT = {"dog": {"back": (G.H + G.FIT - 2 * G.R_DOG), "end": (G.T + G.FIT - 2 * G.R_DOG)},
        "tb": {"back": (G.H + G.FIT - 2 * G.R_DOG), "end": (G.T + G.FIT)}}
FIXSET = {"plus": "FIX0", "minus": "FIX1"}


def main() -> dict:
    J = json.loads((HERE / "slot_fe.json").read_text(encoding="utf-8"))
    out, md = {"_labels": __doc__.split("Labels: ")[1].strip(), "t_eff_mm": T_EFF, "flat_mm": FLAT, "cases": {}}, []
    md.append("| case | side | peak vM (MPa) at B | max princ. | min princ. | wall force end / back (N) | avg bearing nominal end / back (MPa) | avg bearing on FE patch end / back (MPa) | u peak vM | u avg end |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for slot, c in sorted(J["cases"].items()):
        var = "tb" if slot.startswith("tb") else "dog"
        lim = LIMIT[int(c["shot_N"])]
        rc = c["sides"].get("reactions") or {}
        oc = {}
        for sd in ("plus", "minus"):
            s = c["sides"][sd]
            R = np.asarray(rc[FIXSET[sd]], float)
            F = {"end": abs(float(R[[0, 2]] @ G.U)), "back": abs(float(R[[0, 2]] @ G.P))}
            An = {w: FLAT[var][w] * T_EFF for w in F}
            Ap = {w: s["contact"][w]["area_mm2"] for w in F}
            bn = {w: F[w] / An[w] for w in F}
            bp = {w: F[w] / Ap[w] if Ap[w] else None for w in F}
            o = dict(vm_MPa=s["vm_MPa"], vm_at_B=s["vm_at_B"], max_principal_MPa=s["max_principal_MPa"],
                     max_principal_at_B=s["max_principal_at_B"], min_principal_MPa=s["min_principal_MPa"],
                     wall_force_N={w: round(v, 1) for w, v in F.items()}, nominal_area_mm2={w: round(v, 3) for w, v in An.items()},
                     fe_patch_area_mm2=Ap, avg_bearing_nominal_MPa={w: round(v, 1) for w, v in bn.items()},
                     avg_bearing_fe_patch_MPa={w: (round(v, 1) if v else None) for w, v in bp.items()},
                     limit_MPa=lim, u_peak_vm=round(s["vm_MPa"] / lim, 3), u_peak_max_principal=round(s["max_principal_MPa"] / lim, 3),
                     u_avg_nominal={w: round(v / lim, 3) for w, v in bn.items()})
            oc[sd] = o
            md.append(f"| {slot} ({c.get('n_nodes')} nodes) | {sd} | {o['vm_MPa']} at {o['vm_at_B']} | {o['max_principal_MPa']} | {o['min_principal_MPa']} | "
                      f"{F['end']:.0f} / {F['back']:.0f} | {bn['end']:.0f} / {bn['back']:.0f} | "
                      f"{(bp['end'] or 0):.0f} / {(bp['back'] or 0):.0f} | {o['u_peak_vm']:.2f} | {o['u_avg_nominal']['end']:.2f} |")
        out["cases"][slot] = dict(key=c["key"], shot_N=c["shot_N"], h_edge=c["h_edge"], n_nodes=c.get("n_nodes"),
                                  variant=var, bar_peak_vm_MPa=c.get("bar_peak_vm_MPa"), sides=oc)
    cs = out["cases"]
    if "s600_h080" in cs and "s600_h160" in cs:
        out["convergence_600_h160_to_h080_pct"] = {
            sd: {q: round(100 * (cs["s600_h080"]["sides"][sd][q] - cs["s600_h160"]["sides"][sd][q]) / cs["s600_h080"]["sides"][sd][q], 1)
                 for q in ("vm_MPa", "max_principal_MPa", "min_principal_MPa")} for sd in ("plus", "minus")}
    if "s600_h080" in cs and "s408_h080" in cs:
        out["ratio_408_over_600_h080"] = {sd: round(cs["s408_h080"]["sides"][sd]["vm_MPa"] / cs["s600_h080"]["sides"][sd]["vm_MPa"], 3)
                                          for sd in ("plus", "minus")}
        out["force_ratio"] = round(408 / 600, 3)
    # SLOT-TBONE: the stiff-block force ratio the 408 / 600 stresses are compared with (866.1 / 1140.9 N, secant 200)
    out["block_force_ratio"] = round(866.1 / 1140.9, 3)
    for v6, v4, key in (("s600_h080", "s408_h080", "ratio_408_over_600_h080_detail"),
                        ("tb600_h080", "tb408_h080", "ratio_408_over_600_tb_h080")):
        if v6 in cs and v4 in cs:
            out[key] = {sd: {q: round(cs[v4]["sides"][sd][q] / cs[v6]["sides"][sd][q], 3)
                             for q in ("vm_MPa", "max_principal_MPa", "min_principal_MPa")} |
                        {"wall_force_end": round(cs[v4]["sides"][sd]["wall_force_N"]["end"] / cs[v6]["sides"][sd]["wall_force_N"]["end"], 3),
                         "wall_force_back": round(cs[v4]["sides"][sd]["wall_force_N"]["back"] / cs[v6]["sides"][sd]["wall_force_N"]["back"], 3)}
                        for sd in ("plus", "minus")}
    (HERE / "slot_table.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    print(json.dumps({k: v for k, v in out.items() if k not in ("cases", "flat_mm")}, indent=1))
    return out


if __name__ == "__main__":
    main()
