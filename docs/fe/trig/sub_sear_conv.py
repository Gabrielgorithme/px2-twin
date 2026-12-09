"""FE-TRIG sear convergence passes kept under the 3 GB limit (separate file so the cached sub_sear.py keys stay valid:
tools/fe hashes the geometry module's source into the cache key).

1. Pin-contact bore, +y half refined: the full-model fine pass (bee863420846f625, both bores at h_bore 0.24 mm) peaked at
   4.03 GB on Winder, over the 3 GB limit. This pass refines the +y bore and pin only (the sub-model is symmetric about
   y = 0; the latch load has a 0.5 % y-component) and is compared on the +y side with the full coarse pass
   (74fb88855c654a9d, h_bore 0.48 mm on both sides).
2. Pin two-density study (tie mode, mid sear mesh): the sear pivot pin, nose dowel and roller axle are refined
   0.60 -> 0.30 mm (+y half), which the cheek density passes (h_global 1.40 / 1.50) never refined.

Results are merged into sear_results.json (keys pin_contact_bore_study, pin_density_study, sensitivity.*).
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
from docs.fe.trig import geom, loads, sub_sear  # noqa: E402

OUT = sub_sear.OUT
Y_HALF = " + Max(0, -y - 0.3)"  # coarsens the -y side away from y = -0.3 mm
# Bore bands exclude one fine element (h_bore 0.24 mm) from every plate face (y = 3.5 and 5.25): the first fine element
# layer at the face edge is the edge singularity (FE-TRIG D17). Every bore band uses this one distance.
FACE_EXCL = 0.24
FACES_Y = (3.5, 5.25)


def with_fields(case: dict, extra: list[str]) -> dict:
    case = dict(case)
    case["fields"] = list(case["fields"]) + extra
    return case


def bore_half_case(name: str, N_ns: float, N_st: float, h_bore: float) -> dict:
    sx, sz = geom.SEAR_PIVOT_B
    c = sub_sear.build_case(name, N_ns, N_st, pin_mode="contact", h_lock=0.48, h_cheek=0.48, h_fork=0.48, h_global=1.50)
    return with_fields(c, [
        f"Min(1.5, {h_bore} + 0.85*(Max(0, Abs(Sqrt((x+{abs(sx):.3f})^2 + (z-{sz:.3f})^2) - 1.5) + Max(0, Abs(y)-5.25)){Y_HALF}))"
    ])


def pins_half_case(name: str, N_ns: float, N_st: float, h_pins: float) -> dict:
    c = sub_sear.build_case(name, N_ns, N_st, h_lock=0.28, h_cheek=0.28, h_fork=0.22)
    extra = []
    for (cx, cz), rr, ymax in ((geom.SEAR_PIVOT_B, 1.5, 5.5), (geom.NOSE_DOWEL_B, 1.5, 5.0), (geom.SEAR_AXLE_B, 1.0, 3.5)):
        extra.append(f"Min(1.4, {h_pins} + 0.85*(Max(0, Sqrt((x+{abs(cx):.3f})^2 + (z-({cz:.3f}))^2) - {rr}) + Max(0, Abs(y)-{ymax}){Y_HALF}))")
    return with_fields(c, extra)


def extract_plus_y(r: dict) -> dict:
    """Bore / pin maxima on the +y half only (the refined side of the half passes)."""
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    sx, sz = geom.SEAR_PIVOT_B
    y = X[:, 1]

    def max_in(mask):
        if not mask.any():
            return None
        i = int(np.argmax(np.where(mask, vm, -1.0)))
        return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}

    bore = (nb == 0) & (np.abs(np.hypot(X[:, 0] - sx, X[:, 2] - sz) - 1.5) < 0.15) & (y >= 0.0)
    return {
        "key": r["key"], "n_nodes": r["n_nodes"], "n_elements": r["n_elements"], "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1), "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": loads.equilibrium_summary(r),
        "center_interior": max_in(bore & (y <= FACES_Y[0] - FACE_EXCL)),
        "cheek_interior": max_in(bore & (y >= FACES_Y[0] + FACE_EXCL) & (y <= FACES_Y[1] - FACE_EXCL)),
        "center_edge": max_in(bore & (y > FACES_Y[0] - FACE_EXCL) & (y <= FACES_Y[0] + 0.005)),
        "cheek_edge": max_in(bore & (((y > FACES_Y[0] + 0.005) & (y < FACES_Y[0] + FACE_EXCL)) | (y > FACES_Y[1] - FACE_EXCL))),
        "sear_pin_vm": max_in((nb == 2) & (y >= 0.0) & (y <= 4.9)),
        "sear_pin_tie_edge_vm": max_in((nb == 2) & (y >= 0.0) & (y <= 5.4)),
        "nose_dowel_vm": max_in((nb == 1) & (y >= 0.0)),
        "roller_axle_vm": max_in((nb == 3) & (y >= 0.0)),
    }


def face_exclusion_table(r: dict, dists=(0.20, 0.24, 0.30, 0.36, 0.48, 0.60)) -> list[dict]:
    """Centre / cheek bore band maxima (+y) for several plate-face exclusion distances (D17 sensitivity)."""
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    sx, sz = geom.SEAR_PIVOT_B
    y = X[:, 1]
    bore = (nb == 0) & (np.abs(np.hypot(X[:, 0] - sx, X[:, 2] - sz) - 1.5) < 0.15) & (y >= 0.0)

    def mx(m):
        i = int(np.argmax(np.where(m, vm, -1.0)))
        return {"vm_MPa": round(float(vm[i]), 1), "y": round(float(y[i]), 3)}

    out = [{"d_mm": d, "center": mx(bore & (y <= FACES_Y[0] - d)),
            "cheek": mx(bore & (y >= FACES_Y[0] + d) & (y <= FACES_Y[1] - d))} for d in dists]
    del f
    gc.collect()
    return out


def rebase_bore_study():
    """Re-read the cached bore pair (no solve) under FACE_EXCL and rewrite pin_contact_bore_study (D17)."""
    cfg = loads.CASES["600_mu030"]
    N_ns, N_st = cfg["N_ns"], cfg["N_st"]
    res = json.loads(OUT.read_text(encoding="utf-8"))
    cc = sub_sear.build_case("sear_600_pincontact_c", N_ns, N_st, pin_mode="contact", h_lock=0.48, h_cheek=0.48,
                             h_fork=0.48, h_bore=0.48, h_global=1.50)
    cf = bore_half_case("sear_600_pincontact_fh", N_ns, N_st, 0.24)
    assert fe.is_cached(cc) and fe.is_cached(cf), "bore pair not cached: do not re-solve here"
    rows, tables = [], []
    for c in (cc, cf):
        r = fe.solve(c, where="winder", timeout_s=120.0)
        rows.append(extract_plus_y(r))
        tables.append(face_exclusion_table(r))
        del r
        gc.collect()
    old = res["pin_contact_bore_study"]
    for o, n in zip(old, rows):
        for k in ("center_interior", "cheek_interior", "center_edge", "cheek_edge"):
            o[k + "_d020"] = o[k]
            o[k] = n[k]
        o["face_exclusion_mm"] = FACE_EXCL
    pc, ph = old
    keys = ("center_interior", "cheek_interior", "center_edge", "cheek_edge", "sear_pin_vm")
    chg = {k: _chg(pc, ph, k) for k in keys}
    res["pin_contact_bore_face_exclusion_study"] = {
        "note": "Band maxima vs plate-face exclusion distance d (both bands use the same d). D17: d = h_bore fine = 0.24 mm, "
                "the first fine element layer at the face edge excluded. The band maximum always sits at the band edge "
                "next to the face; at d >= 0.48 mm the centre band moves +7.9 to +8.5 % between densities.",
        "rows": [{"d_mm": a["d_mm"], "center_c": a["center"], "center_f": b["center"],
                  "center_pct": round(100.0 * (b["center"]["vm_MPa"] - a["center"]["vm_MPa"]) / b["center"]["vm_MPa"], 2),
                  "cheek_c": a["cheek"], "cheek_f": b["cheek"],
                  "cheek_pct": round(100.0 * (b["cheek"]["vm_MPa"] - a["cheek"]["vm_MPa"]) / b["cheek"]["vm_MPa"], 2)}
                 for a, b in zip(*tables)],
    }
    sph = res["sensitivity"]["pin_contact_600_mu030"]
    sph["converged"] = abs(chg["center_interior"]) <= 5.0 and abs(chg["cheek_interior"]) <= 5.0
    sph["change_pct"] = chg["cheek_interior"]
    sph["bore_convergence_pct"] = chg
    sph["convergence"] = (
        f"two-density pin_contact bore on the +y side (h_bore 0.48 -> 0.24 on +y), bands {FACE_EXCL} mm off every plate face: "
        f"cheek interior {pc['cheek_interior']['vm_MPa']} -> {ph['cheek_interior']['vm_MPa']} MPa ({chg['cheek_interior']:+.2f} %); "
        f"centre interior {pc['center_interior']['vm_MPa']} -> {ph['center_interior']['vm_MPa']} MPa ({chg['center_interior']:+.2f} %)"
    )
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("rebased", json.dumps(chg), flush=True)


def _chg(a: dict, b: dict, k: str) -> float:
    return round(100.0 * (b[k]["vm_MPa"] - a[k]["vm_MPa"]) / b[k]["vm_MPa"], 2)


def main():
    cfg = loads.CASES["600_mu030"]
    N_ns, N_st = cfg["N_ns"], cfg["N_st"]
    res = json.loads(OUT.read_text(encoding="utf-8"))

    def _save():
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

    # 1. pin-contact bore: full coarse (cached) vs +y-half fine
    rpc = fe.solve(sub_sear.build_case("sear_600_pincontact_c", N_ns, N_st, pin_mode="contact", h_lock=0.48, h_cheek=0.48,
                                       h_fork=0.48, h_bore=0.48, h_global=1.50), where="winder", timeout_s=1800.0)
    pc = extract_plus_y(rpc)
    rpf = fe.solve(sub_sear.build_case("sear_600_pincontact_f", N_ns, N_st, pin_mode="contact", h_lock=0.48, h_cheek=0.48,
                                       h_fork=0.48, h_bore=0.24, h_global=1.50), where="winder", timeout_s=1800.0)
    pf = extract_plus_y(rpf)
    gc.collect()
    rph = fe.solve(bore_half_case("sear_600_pincontact_fh", N_ns, N_st, 0.24), where="winder", timeout_s=3600.0)
    ph = extract_plus_y(rph)
    sph = sub_sear.extract_spots(rph, N_ns, N_st)
    gc.collect()
    keys = ("center_interior", "cheek_interior", "center_edge", "cheek_edge", "sear_pin_vm")
    chg = {k: _chg(pc, ph, k) for k in keys}
    sph["converged"] = abs(chg["center_interior"]) <= 5.0 and abs(chg["cheek_interior"]) <= 5.0
    sph["change_pct"] = chg["cheek_interior"]
    sph["bore_convergence_pct"] = chg
    sph["convergence"] = (
        f"two-density pin_contact bore on the +y side ({pc['n_nodes']} nodes, h_bore 0.48 -> {ph['n_nodes']} nodes, h_bore 0.24 on +y): "
        f"cheek interior {pc['cheek_interior']['vm_MPa']} -> {ph['cheek_interior']['vm_MPa']} MPa ({chg['cheek_interior']:+.2f} %); "
        f"centre interior {pc['center_interior']['vm_MPa']} -> {ph['center_interior']['vm_MPa']} MPa ({chg['center_interior']:+.2f} %)"
    )
    fullfine = sub_sear.extract_spots(rpf, N_ns, N_st)
    if True:
        fullfine["convergence"] = "confirmation only: full-model fine pass (both bores h_bore 0.24), peak memory over the 3 GB limit"
        fullfine["converged"] = None
        fullfine["change_pct"] = None
        res["sensitivity"]["pin_contact_600_mu030_fullfine_over3GB"] = fullfine
    res["sensitivity"]["pin_contact_600_mu030"] = sph
    res["pin_contact_bore_study"] = [
        {"density": "coarse", "h_bore_mm": 0.48, "side": "+y", **pc},
        {"density": "fine", "h_bore_mm": 0.24, "side": "+y", **ph},
    ]
    res["pin_contact_bore_full_fine_over3GB"] = {"h_bore_mm": 0.24, "side": "+y", **pf}
    _save()
    print("bore study", json.dumps(chg), flush=True)

    # 2. pin two-density study
    rows = []
    for tag, hp in (("c", 0.60), ("f", 0.30)):
        rp = fe.solve(pins_half_case(f"sear_600_pins_{tag}", N_ns, N_st, hp), where="winder", timeout_s=1800.0)
        rows.append({"density": tag, "h_pins_mm": hp, "side": "+y", **extract_plus_y(rp)})
        gc.collect()
    res["pin_density_study"] = {
        "rows": rows,
        "change_pct": {k: _chg(rows[0], rows[1], k) for k in ("sear_pin_vm", "sear_pin_tie_edge_vm", "nose_dowel_vm", "roller_axle_vm")},
    }
    # The cheek passes (h_global 1.40 -> 1.50) never refined the pins, so the 600_mu030 flag is re-derived: sear body
    # spots from the cheek passes, pin / dowel / axle spots from this pin study (each must be within 5 %).
    sm = res["cases"]["600_mu030"]
    body_keys = ("sear_upper_converged", "sear_center_plate_smooth", "sear_fork_lug")
    pin_chg = res["pin_density_study"]["change_pct"]
    sm["converged"] = (all(abs(sm["spot_convergence_pct"][k]) <= 5.0 for k in body_keys)
                       and all(abs(pin_chg[k]) <= 5.0 for k in ("sear_pin_vm", "nose_dowel_vm", "roller_axle_vm")))
    sm["converged_basis"] = ("sear body spots from the cheek passes (" + ", ".join(body_keys) + "); pins from pin_density_study "
                             "(sear_pin_vm, nose_dowel_vm, roller_axle_vm), because the cheek passes do not refine the pins")
    _save()
    print("pin study", json.dumps(res["pin_density_study"]["change_pct"]), flush=True)
    print("Wrote", OUT)


if __name__ == "__main__":
    if "--rebase-bore" in sys.argv:
        rebase_bore_study()
    else:
        main()
