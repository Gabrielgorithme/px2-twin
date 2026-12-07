"""FE-TRIG Sub-model (a2): High-resolution 3D nut-sear line contact and tilt sensitivity (0, 0.69, 1.3 mrad).

Compares CalculiX surface-to-surface CPRESS against analytic Hertz (1778-1968 MPa at 0 mrad;
2484 MPa at 0.69 mrad; 2862 MPa at 1.3 mrad) and the 3000 MPa >= 58 HRC contact allowable.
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
from docs.fe.trig import geom, loads  # noqa: E402

OUT = Path(__file__).resolve().parent / "contact_results.json"


def geo_contact(gmsh, tilt_mrad: float = 0.0):
    geom.add_contact_nose_block(gmsh, edge_break=0.10)  # body 0: 6.625 mm wide with 0.10x45 edge breaks
    geom.add_nose_dowel(gmsh, tilt_mrad=tilt_mrad)       # body 1: 3x10 Dowel.step
    gmsh.model.occ.synchronize()


def build_case(name: str, tilt_mrad: float, mu: float, delta_z: float, h_c: float = 0.04,
               slip_x: float = -0.005, k_mult: float = 20.0) -> dict:
    # Block base fixed xyz (bottom face around n_ns = -2.8 mm -> z < 11.4, normal pointing -n_ns)
    blk_base = {
        "box": [[-194.0, -3.4, 10.5], [-189.8, 3.4, 11.6]],
        "normal": [0.0428, 0.0, -0.9991],
        "body": 0,
    }
    blk_catch = {
        "box": [[-193.2, -3.35, 13.55], [-190.3, 3.35, 13.86]],
        "normal": [-0.0428, 0.0, 0.9991],
        "body": 0,
    }
    dowel_contact = {
        "box": [[-192.65, -3.45, 13.58], [-191.45, 3.45, 13.98]],
        "normal": [0.0428, 0.0, -0.9991],
        "body": 1,
    }
    dowel_ends = [
        {"box": [[-194.0, 3.5, 13.0], [-190.0, 5.1, 17.0]], "body": 1},
        {"box": [[-194.0, -5.1, 13.0], [-190.0, -3.5, 17.0]], "body": 1},
    ]

    return dict(
        name=name,
        geometry={"py": "docs.fe.trig.sub_contact:geo_contact", "args": {"tilt_mrad": float(tilt_mrad)}},
        material=[
            {"name": "D2_steel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1000.0},
            {"name": "ISO8734_dowel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
        ],
        h=0.90,
        curvature=6,
        fields=[
            # Tight refinement strictly along the contact line (-192.068, y, 13.692);
            # for nonzero tilt, focus the finest h_c on the loaded +y end (y in [1.2, 3.35]).
            *(
                [f"Min(0.90, {h_c} + 0.55*Max(0, Sqrt((x+192.068)^2 + (z-13.692)^2 + Max(0, Abs(y)-3.35)^2) - 0.06))"]
                if tilt_mrad == 0.0 else
                [
                    f"Min(0.90, {h_c} + 0.55*Max(0, Sqrt((x+192.068)^2 + (z-13.692)^2 + Max(0, Max(1.2-y, y-3.35))^2) - 0.06))",
                    "Min(0.90, 0.15 + 0.55*Max(0, Sqrt((x+192.068)^2 + (z-13.692)^2 + Max(0, Abs(y)-3.35)^2) - 0.08))",
                ]
            ),
        ],
        fix=[
            fe.fix(blk_base, "xyz"),
            fe.fix(dowel_ends, "y"),
            fe.fix(dowel_ends, "x", value=slip_x) if abs(slip_x) > 0 else fe.fix(dowel_ends, "x"),
            fe.fix(dowel_ends, "z", value=-float(delta_z)),
        ],
        contacts=[fe.contact(dowel_contact, blk_catch, mu=mu, k=k_mult * loads.STEEL_E)],
        first_inc=0.5,
        peak_in={"box": [[-193.5, -3.5, 13.4], [-190.5, 3.5, 16.8]], "body": 1},
        clamp_skip=0.0,
        allowable=1200.0,
        converge=False,
    )


def summarize(r: dict, target_N: float, tilt_mrad: float, mu: float) -> dict:
    f = r.fields()
    X, cp, co = f["nodes"], f["cpress"], f["copen"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    reac_blk = np.array(r["reactions"]["FIX0"], float)
    reac_dowel = np.array(r["reactions"]["FIX1"], float)  # FIX1/2/3 share the exact dowel_ends node set
    net = reac_blk + reac_dowel
    eq_err_pct = 100.0 * float(np.linalg.norm(net)) / max(float(np.linalg.norm(reac_blk)), 1.0)
    N_fe = abs(float(reac_blk[0] * loads.N_NS_XZ[0] + reac_blk[2] * loads.N_NS_XZ[1]))

    on = np.isfinite(cp) & (cp > 1.0)
    mid = on & (np.abs(X[:, 1]) <= 2.5)
    y30 = on & (np.abs(X[:, 1]) <= 3.00)
    y31 = on & (np.abs(X[:, 1]) <= 3.10)
    p_full = float(cp[on].max()) if on.any() else 0.0
    p_mid = float(cp[mid].max()) if mid.any() else 0.0
    p_y30 = float(cp[y30].max()) if y30.any() else 0.0
    p_y31 = float(cp[y31].max()) if y31.any() else 0.0
    if on.any():
        imax = int(np.nanargmax(np.where(on, cp, -1.0)))
        at_full = [round(float(v), 3) for v in X[imax]]
        y_active = [round(float(X[on, 1].min()), 3), round(float(X[on, 1].max()), 3)]
        x_span = float(X[on, 0].max() - X[on, 0].min())
    else:
        at_full, y_active, x_span = None, None, 0.0

    # Dowel bending stress inside |y| <= 3.5 (away from end clamps)
    dm = (nb == 1) & (np.abs(X[:, 1]) <= 3.5)
    vm_dowel = float(f["vm"][dm].max()) if dm.any() else 0.0

    hertz_anal = loads.hertz_tilted(N_fe, tilt_mrad)
    hertz_target = loads.hertz_tilted(target_N, tilt_mrad)
    # Scaled FE pressure to exact target N_ns (p ~ sqrt(N) for 0 mrad; linear/sublinear check for tilt)
    scale_p = float(np.sqrt(target_N / N_fe)) if (N_fe > 0 and tilt_mrad == 0.0) else float(target_N / N_fe) ** 0.65

    return {
        "key": r["key"],
        "tilt_mrad": tilt_mrad,
        "mu": mu,
        "target_N_ns_N": target_N,
        "N_ns_fe_N": round(N_fe, 1),
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 5),
        "equilibrium": {
            "reaction_blk_N": [round(float(x), 2) for x in reac_blk],
            "reaction_dowel_N": [round(float(x), 2) for x in reac_dowel],
            "net_residual_N": [round(float(x), 3) for x in net],
            "rel_error_pct": round(eq_err_pct, 4),
        },
        "max_penetration_mm": round(float(r["max_penetration"]), 5) if r.get("max_penetration") is not None else None,
        "contact_y_span_mm": y_active,
        "contact_x_width_mm": round(x_span, 4),
        "peak_cpress_full_MPa": round(p_full, 1),
        "peak_cpress_mid_MPa": round(p_mid, 1),
        "peak_cpress_y30_MPa": round(p_y30, 1),
        "peak_cpress_y31_MPa": round(p_y31, 1),
        "peak_cpress_at_B": at_full,
        "peak_cpress_at_target_N_MPa": round(p_full * scale_p, 1),
        "peak_cpress_mid_at_target_N_MPa": round(p_mid * scale_p, 1),
        "peak_cpress_y30_at_target_N_MPa": round(p_y30 * scale_p, 1),
        "peak_cpress_y31_at_target_N_MPa": round(p_y31 * scale_p, 1),
        "analytic_hertz_at_N_fe_MPa": round(hertz_anal, 1),
        "analytic_hertz_at_target_MPa": round(hertz_target, 1),
        "margin_vs_3000_MPa": round(3000.0 / (p_full * scale_p), 3) if p_full > 0 else None,
        "dowel_vm_mid_MPa": round(vm_dowel, 1),
    }


def solve_to_target_N(base_name: str, target_N: float, tilt_mrad: float, mu: float,
                      h_c: float, delta_guess: float) -> dict:
    """Solve once at delta_guess, then calibrate delta_z until |N_fe - target_N| <= 2.5%."""
    c1 = build_case(f"{base_name}_g", tilt_mrad, mu, delta_guess, h_c=h_c)
    r1 = fe.solve(c1, where="winder", timeout_s=1800.0)
    s1 = summarize(r1, target_N, tilt_mrad, mu)
    if abs(s1["N_ns_fe_N"] - target_N) / target_N <= 0.025:
        return s1
    delta2 = delta_guess * (target_N / max(s1["N_ns_fe_N"], 50.0)) ** 0.85
    c2 = build_case(base_name, tilt_mrad, mu, round(delta2, 5), h_c=h_c)
    r2 = fe.solve(c2, where="winder", timeout_s=1800.0)
    s2 = summarize(r2, target_N, tilt_mrad, mu)
    if abs(s2["N_ns_fe_N"] - target_N) / target_N <= 0.03:
        return s2
    # Secant refinement if still off by > 3%
    n1, n2 = s1["N_ns_fe_N"], s2["N_ns_fe_N"]
    if abs(n2 - n1) > 1.0:
        delta3 = delta2 + (target_N - n2) * (delta2 - delta_guess) / (n2 - n1)
        delta3 = max(0.002, min(0.10, delta3))
        c3 = build_case(f"{base_name}_s", tilt_mrad, mu, round(delta3, 5), h_c=h_c)
        r3 = fe.solve(c3, where="winder", timeout_s=1800.0)
        return summarize(r3, target_N, tilt_mrad, mu)
    return s2


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "mesh":
        from tools.fe.case import normalise
        from tools.fe.mesh import build_mesh
        for tag, tilt, hc in (("0_c", 0.0, 0.065), ("0_f", 0.0, 0.040), ("1p3_c", 1.3, 0.060), ("1p3_f", 1.3, 0.035)):
            c = normalise(build_case(f"m_{tag}", tilt, 0.30, 0.02, h_c=hc))
            m, _ = build_mesh(c, c["h"], c["refine"])
            print(f"{tag} h_c={hc}: nodes={len(m.nodes)}, tets={len(m.tets)}")
        return

    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"allowable_MPa": 3000.0, "cases": {}}
    res.setdefault("allowable_MPa", 3000.0)
    res.setdefault("cases", {})

    if mode == "reextract":
        for cname, old in list(res["cases"].items()):
            r = fe.load(old["key"])
            res["cases"][cname] = summarize(r, old["target_N_ns_N"], old["tilt_mrad"], old["mu"])
            gc.collect()
    else:
        def _save():
            OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

        # 1. Two-density convergence check at 600 N mu 0.30, 0 mrad: h_c = 0.065 -> 0.040
        if "600_mu030_0mrad_coarse" not in res["cases"]:
            res["cases"]["600_mu030_0mrad_coarse"] = solve_to_target_N("ct_600_mu030_0_c", 1012.4, 0.0, 0.30, 0.065, 0.0065)
            _save()
            gc.collect()
        # Calibrated 0-mrad normal compression for 1012.4 N is ~0.0065 mm
        d_fine = 0.0065 * (1012.4 / res["cases"]["600_mu030_0mrad_coarse"]["N_ns_fe_N"]) ** 0.85
        if "600_mu030_0mrad_fine" not in res["cases"]:
            res["cases"]["600_mu030_0mrad_fine"] = solve_to_target_N("ct_600_mu030_0_f", 1012.4, 0.0, 0.30, 0.040, d_fine)
            _save()
            gc.collect()

        # 2. 600 N mu 0.15, 517 N mu 0.30, 517 N mu 0.15 (0 mrad)
        for cname, tN, mu, mult in (
            ("600_mu015_0mrad", 959.3, 0.15, 0.95),
            ("517_mu030_0mrad", 872.3, 0.30, 0.88),
            ("517_mu015_0mrad", 826.6, 0.15, 0.84),
        ):
            if cname not in res["cases"]:
                res["cases"][cname] = solve_to_target_N(f"ct_{cname.replace('_0mrad', '_0')}", tN, 0.0, mu, 0.040, d_fine * mult)
                _save()
                gc.collect()

        # 3. Tilt sensitivity at 600 N mu 0.30: 0.69 mrad (TRIG-HW chain) and 1.3 mrad (TRIG-FIX chain, two-density)
        for cname, tN, tilt, hc, mult in (
            ("600_mu030_0p69mrad", 1012.4, 0.69, 0.035, 1.10),
            ("600_mu030_1p3mrad_coarse", 1012.4, 1.30, 0.060, 1.18),
            ("600_mu030_1p3mrad", 1012.4, 1.30, 0.035, 1.18),
            ("517_mu030_1p3mrad", 872.3, 1.30, 0.035, 1.05),
        ):
            if cname not in res["cases"]:
                tag = cname.replace("mrad", "").replace("_coarse", "_c")
                res["cases"][cname] = solve_to_target_N(f"ct_{tag}", tN, tilt, 0.30, hc, d_fine * mult)
                _save()
                gc.collect()

    def _pct(c_key, f_key, field):
        pc = res["cases"][c_key][field]
        pf = res["cases"][f_key][field]
        return round(100.0 * (pf - pc) / pf, 2) if pf else None

    res["convergence_mid_pct"] = _pct("600_mu030_0mrad_coarse", "600_mu030_0mrad_fine", "peak_cpress_mid_MPa")
    res["convergence_full_pct"] = _pct("600_mu030_0mrad_coarse", "600_mu030_0mrad_fine", "peak_cpress_full_MPa")
    res["convergence_1p3_pct"] = _pct("600_mu030_1p3mrad_coarse", "600_mu030_1p3mrad", "peak_cpress_full_MPa")
    res["convergence_0mrad_y30_pct"] = _pct("600_mu030_0mrad_coarse", "600_mu030_0mrad_fine", "peak_cpress_y30_at_target_N_MPa")
    res["convergence_0mrad_y31_pct"] = _pct("600_mu030_0mrad_coarse", "600_mu030_0mrad_fine", "peak_cpress_y31_at_target_N_MPa")
    res["convergence_1p3mrad_y30_pct"] = _pct("600_mu030_1p3mrad_coarse", "600_mu030_1p3mrad", "peak_cpress_y30_at_target_N_MPa")
    res["convergence_1p3mrad_y31_pct"] = _pct("600_mu030_1p3mrad_coarse", "600_mu030_1p3mrad", "peak_cpress_y31_at_target_N_MPa")

    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
