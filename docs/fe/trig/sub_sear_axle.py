"""FE-TRIG sear pins, continuation 2 (separate file: tools/fe hashes the geometry module's source, so sub_sear.py and
sub_sear_conv.py stay untouched and their cache keys valid).

1. Sear pivot pin, physical contact model: the pin peaks of the tie-mode pin study (9a0dd32e3f1d2e67 / 2eed336ebd1ff4e7)
   sit at the end of the tie band (|y| 4.88-5.39), a boundary-condition artefact. In the pin-contact passes
   (74fb88855c654a9d h_bore 0.48, c049025af012a287 h_bore 0.24 on +y) the pin is pressed by the real bores. Its
   interior (|y| <= 3.0 under the centre plate, 4.0 <= |y| <= 4.6 inside the cheek) is read from those cached results;
   the bands at the plate faces (|y| 3.0-4.0 and 4.6-5.5: sharp bore edges pressing into the pin) are listed under
   not_converged. No solve.
2. Roller axle two-density pair: axle alone refined 0.30 -> 0.15 mm (+y half, sear pin and nose dowel left at 0.60 mm so
   the pin ties stay coarse; D11: the 0.30 mm pin ties took 10.4 GB). The node count is printed before each solve.

Results are merged into sear_results.json (pin_contact_interior_study, axle_density_study, cases.600_mu030.converged).
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from tools.fe import api  # noqa: E402
from docs.fe.trig import geom, loads, sub_sear  # noqa: E402
from docs.fe.trig.sub_sear_conv import Y_HALF, with_fields  # noqa: E402

OUT = sub_sear.OUT
PIN_CONTACT_KEYS = (("coarse", 0.48, "74fb88855c654a9d"), ("fine", 0.24, "c049025af012a287"))
AX_PEAK_B = (-202.86, 0.0, 0.75)   # tie-mode axle peak (bearing side, midspan)


def axle_case(name: str, N_ns: float, N_st: float, h_axle: float, h_ball: float | None) -> dict:
    c = sub_sear.build_case(name, N_ns, N_st, h_lock=0.28, h_cheek=0.28, h_fork=0.22)
    extra = []
    for (cx, cz), rr, ymax, hh in ((geom.SEAR_PIVOT_B, 1.5, 5.5, 0.60), (geom.NOSE_DOWEL_B, 1.5, 5.0, 0.60),
                                   (geom.SEAR_AXLE_B, 1.0, 3.5, h_axle)):
        extra.append(f"Min(1.4, {hh} + 0.85*(Max(0, Sqrt((x+{abs(cx):.3f})^2 + (z-({cz:.3f}))^2) - {rr}) + Max(0, Abs(y)-{ymax}){Y_HALF}))")
    if h_ball is not None:
        px, _, pz = AX_PEAK_B
        extra.append(f"Min(1.4, {h_ball} + 0.85*Max(0, Sqrt((x+{abs(px):.3f})^2 + (z-({pz:.3f}))^2 + Max(0, Abs(y)-1.2)^2) - 0.7))")
    return with_fields(c, extra)


def _bodies(f):
    nb = np.full(len(f["nodes"]), -1)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    return nb


def _max_in(X, vm, mask):
    i = int(np.argmax(np.where(mask, vm, -1.0)))
    return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}


def pin_contact_rows() -> list[dict]:
    rows = []
    for dens, hb, key in PIN_CONTACT_KEYS:
        r = api.load(key)
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        nb = _bodies(f)
        y = X[:, 1]
        pin = (nb == 2) & (y >= 0.0)
        rows.append({
            "density": dens, "h_bore_mm": hb, "key": key, "side": "+y",
            "pin_interior_vm": _max_in(X, vm, pin & ((y <= 3.0) | ((y >= 4.0) & (y <= 4.6)))),
            "pin_centre_span_vm": _max_in(X, vm, pin & (y <= 3.0)),
            "pin_cheek_span_vm": _max_in(X, vm, pin & (y >= 4.0) & (y <= 4.6)),
            "pin_plate_face_band_vm": _max_in(X, vm, pin & (y > 3.0) & (y < 4.0)),
            "pin_cheek_outer_edge_band_vm": _max_in(X, vm, pin & (y > 4.6) & (y <= 5.5)),
        })
        del f, r
        gc.collect()
    return rows


def axle_row(r, h_axle, h_ball) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = _bodies(f)
    y = X[:, 1]
    from tools.fe.mesh import local_mesh_stats
    st = local_mesh_stats(X, f["tets"], AX_PEAK_B, 0.5)
    row = {
        "key": r["key"], "h_axle_mm": h_axle, "h_ball_mm": h_ball, "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"], "mem_GB": round(r["mem_GB"], 3), "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4), "equilibrium": loads.equilibrium_summary(r),
        "roller_axle_vm": _max_in(X, vm, (nb == 3) & (y >= -0.3) & (y <= 1.2)),
        "roller_axle_all_plus_y_vm": _max_in(X, vm, (nb == 3) & (y >= 0.0)),
    }
    if st:
        row["local_mesh_at_peak"] = {k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in st.items()
                                     if isinstance(v, (int, float))}
    del f
    gc.collect()
    return row


def _chg(a, b):
    return round(100.0 * (b - a) / b, 2)


def main():
    cfg = loads.CASES["600_mu030"]
    N_ns, N_st = cfg["N_ns"], cfg["N_st"]
    res = json.loads(OUT.read_text(encoding="utf-8"))

    def _save():
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

    # 1. pin interior from the cached pin-contact passes
    prow = pin_contact_rows()
    pchg = {k: _chg(prow[0][k]["vm_MPa"], prow[1][k]["vm_MPa"]) for k in
            ("pin_interior_vm", "pin_centre_span_vm", "pin_cheek_span_vm", "pin_plate_face_band_vm", "pin_cheek_outer_edge_band_vm")}
    res["pin_contact_interior_study"] = {"rows": prow, "change_pct": pchg,
                                         "basis": "pin-contact passes (bores press the pin), +y side; bands at the plate faces listed under not_converged"}
    _save()
    print("pin contact", json.dumps(pchg), flush=True)

    if "--pins-only" in sys.argv:
        return
    # 2. axle pair
    rows = []
    for tag, ha, hb in (("c", 0.30, None), ("f", 0.30, 0.15)):
        case = axle_case(f"sear_600_axle_{tag}", N_ns, N_st, ha, hb)
        if "--mesh-only" in sys.argv:
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            c = normalise(case)
            m, h = build_mesh(c, c["h"], [])
            print(tag, "nodes", len(m.nodes), "tets", len(m.tets), flush=True)
            continue
        r = fe.solve(case, where="winder", timeout_s=2400.0)
        rows.append(axle_row(r, ha, hb))
        print("axle", tag, rows[-1]["n_nodes"], rows[-1]["mem_GB"], rows[-1]["roller_axle_vm"], flush=True)
        del r
        gc.collect()
    if "--mesh-only" in sys.argv:
        return
    achg = _chg(rows[0]["roller_axle_vm"]["vm_MPa"], rows[1]["roller_axle_vm"]["vm_MPa"])
    res["axle_density_study"] = {"rows": rows, "change_pct": achg}

    sm = res["cases"]["600_mu030"]
    body_keys = ("sear_upper_converged", "sear_center_plate_smooth", "sear_fork_lug")
    pin_chg = res["pin_density_study"]["change_pct"]
    sm["converged"] = (all(abs(sm["spot_convergence_pct"][k]) <= 5.0 for k in body_keys)
                       and abs(pchg["pin_interior_vm"]) <= 5.0 and abs(pin_chg["nose_dowel_vm"]) <= 5.0 and abs(achg) <= 5.0)
    sm["converged_basis"] = (
        "sear body spots from the cheek passes (" + ", ".join(body_keys) + "); sear pivot pin interior from the pin-contact "
        "passes (pin_contact_interior_study, plate-face bands under not_converged); nose dowel from pin_density_study; roller "
        "axle from axle_density_study (axle 0.30 -> 0.15 mm at its peak)")
    _save()
    print("axle", achg, "converged", sm["converged"], flush=True)


if __name__ == "__main__":
    main()
