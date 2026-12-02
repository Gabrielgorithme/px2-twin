"""TRIG-03 final candidate on v3b16 (CAD NutV2-1 outline about CAD bore B(-185.9867, 16.0)):
1.25 mm pre-hardened ground insert / 0.45 mm rebate / 0.80 mm tip, root r 0.12-0.13 (F2 3-station key gauge),
DTI-measured milled root notch (F1; nothing in pocket filed), inboard blade extension s_in = 3.90 mm,
epoxy-only retention at end of release (s > 0.90 mm, Gabriel 2026-12-02; TRIG-CHK2 owns peel stress).

Writes (LF line endings):
  docs/trigger_v3/trigger_v3_trig03_final_spec.json   (full profile spec for TwinEngine / CAD handoff)
  docs/trigger_v3/trig03_final_tables.json            (geometry, R11, R9c, R9b, latch runs, converged h=0.001 FE, Frame B primitives)

Usage:
  python docs/trigger_v3/trig03_final.py fast [procs]   (everything except full FE: ~20s)
  python docs/trigger_v3/trig03_final.py all  [procs]   (fast + full h=0.001 FE combo sweeps: ~2-3 min)
"""
from __future__ import annotations

import copy
import json
import math
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

V3B16_SPEC_PATH = HERE / "nut_pivot_v3b16_spec.json"
FINAL_OVER_PATH = HERE / "trig03_v3b16_final_params.json"
OUT_SPEC = HERE / "trigger_v3_trig03_final_spec.json"
OUT_TABLES = HERE / "trig03_final_tables.json"

MU = 0.30
# Simulated nut-sear normal forces (v3b16, nut_pivot.md & TwinEngine verified) + TRIG-12 reference
N_NS_CASES = {
    "517_v3b16_nom": 863.8,
    "517_v3b16_env": 871.6,
    "600_v3b16_nom": 1002.5,
    "600_v3b16_env": 1011.5,
    "517_T12_ref": 847.7,
    "600_T12_ref": 985.3,
}
N_NS_ALL_MU = {
    (517, 0.05): {"nom": 791.2, "env": 796.6},
    (517, 0.15): {"nom": 818.7, "env": 825.0},
    (517, 0.30): {"nom": 863.8, "env": 871.6},
    (600, 0.05): {"nom": 918.3, "env": 924.5},
    (600, 0.15): {"nom": 950.2, "env": 957.4},
    (600, 0.30): {"nom": 1002.5, "env": 1011.5},
}
WIDTHS = (6.6, 6.5, 6.4)
LIM = {
    "R9b": 250.0,
    "R9c": 10.0,
    "static_600": 1000.0,
    "fatigue_517_ground": 763.5,
    "R5": 1.0,
    "R11_blade": 1.5,
    "7075_Sy": 503.0,
    "7075_Sut": 572.0,
    "7075_Ssy": 331.0,
}

# Tolerance stack for R9b (all at worst, MPa <= 250)
REBATE = (0.44, 0.45, 0.46)
B_BAND = (0.02, 0.05, 0.08)
CD_LAND = (0.11, 0.12, 0.13)
E_HEEL = (0.0, 0.01, 0.02)
R_SPEC = (0.12, 0.125, 0.13)

FE_LOADS = (-0.015, 0.3, 0.6, 0.94, 1.2, 1.345)


def load_full_params(extra: dict | None = None) -> tuple[dict, dict]:
    v3b = json.loads(V3B16_SPEC_PATH.read_text(encoding="utf-8"))
    over = json.loads(FINAL_OVER_PATH.read_text(encoding="utf-8"))
    p = copy.deepcopy(v3b["parameters"])
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(p.get(k), dict):
            p[k] = {**p[k], **v}
        else:
            p[k] = copy.deepcopy(v)
    if extra:
        for k, v in extra.items():
            if isinstance(v, dict) and isinstance(p.get(k), dict):
                p[k] = {**p[k], **v}
            else:
                p[k] = copy.deepcopy(v)
    return v3b, p


def _nut_metrics(params: dict, base_nut) -> dict:
    from shapely.geometry import LineString, Point, Polygon
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G

    p = {**G.DEFAULTS, **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, G._nut_base_rel(p, L["N"], load_snapshot().latch.nut_poly_rel))
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t

    floor = wall = 0.0
    coords = list(blade.exterior.coords)
    for a, b in zip(coords[:-1], coords[1:]):
        seg = LineString([a, b])
        if seg.length < 1e-9:
            continue
        m = np.array(seg.interpolate(0.5, normalized=True).coords[0])
        if body.distance(Point(*m)) > 1e-4:
            continue
        u = (np.array(b) - np.array(a)) / seg.length
        if abs(np.dot(u, t)) > 0.98:
            floor += seg.length
        elif abs(np.dot(u, d)) > 0.98:
            wall += seg.length

    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])
    proud = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
    s_in = p["ns_blade_len_in_mm"]

    # Lip check along blade face band
    strip = Polygon([
        C - t * s_in - d * (proud - 0.01),
        C + t * out_len - d * (proud - 0.01),
        C + t * out_len + d * 0.6,
        C - t * s_in + d * 0.6,
    ])
    lip_area = float(body.intersection(strip).area)

    # Max distance outside base v3b16 outline
    inside = base_nut.buffer(1e-9)
    out_dist = max((float(base_nut.exterior.distance(Point(*c))) for c in nut.exterior.coords if not inside.contains(Point(*c))), default=0.0)

    # R5 section probe (milled floor behind deep heel, skipping 0.1 mm at inboard chamfer/corner)
    import trig03_rework4 as RW4
    import trig03_rework6 as RW6
    g = RW4.sections(p)
    g["gap"] = RW6.gap_patch(g, "d", L=0.14)
    heel = (g["s"] < g["s_sh"] - 0.05) & (g["s"] > -g["s_in"] + 0.1)
    sub_h = g["sub"][heel]
    pos = sub_h > 0
    r5_min = float(sub_h[pos].min()) if pos.any() else 0.0
    r5_s = float(g["s"][heel][pos][np.argmin(sub_h[pos])]) if pos.any() else None

    h_ = g["s"][1] - g["s"][0]
    strict = np.isfinite(g["gap"]) & (g["gap"] <= 0.05 + 1e-6)
    L_station = float(strict.sum() * h_)

    r11_nut = float(nut.exterior.distance(Point(*N)) - 1.525)
    r11_blade = float(blade.exterior.distance(Point(*N)) - 1.525)
    return {
        "insert_t_mm": tb,
        "s_in_mm": s_in,
        "out_len_mm": round(out_len, 4),
        "bonded_floors_segment_mm": round(floor, 4),
        "bonded_len_station_dL0.14_mm": round(L_station, 4),
        "walls_on_7075_mm": round(wall, 4),
        "R11_nut_body_mm": round(r11_nut, 4),
        "R11_blade_to_bore_mm": round(r11_blade, 4),
        "R5_backing_heel_min_mm": round(r5_min, 3),
        "R5_at_s_mm": round(r5_s, 3) if r5_s is not None else None,
        "lip_on_face_mm2": round(lip_area, 6),
        "max_outside_v3b16_mm": round(out_dist, 6),
        "nut_area_mm2": round(float(nut.area), 5),
        "feats": feats,
    }


def geometry_and_r11() -> dict:
    from shapely.geometry import Point
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G

    v3b, p_final = load_full_params()
    snap = load_snapshot()
    p_base = {**G.DEFAULTS, **v3b["parameters"]}
    L_base = G.derive(p_base)
    nut_base, _ = G._nut(p_base, L_base, G._nut_base_rel(p_base, L_base["N"], snap.latch.nut_poly_rel))

    # A7n on v3b16 (s_in=3.4, tb=1.20) for direct comparison
    a7n = json.loads((HERE / "trig03_optA7n_params.json").read_text(encoding="utf-8"))
    p_a7n = {**v3b["parameters"], **a7n}
    m_a7n = _nut_metrics(p_a7n, nut_base)
    m_a7n.pop("feats")

    m_fin = _nut_metrics(p_final, nut_base)
    m_fin.pop("feats")

    # Top of end-back chamfer band (0.30 mm) for worst bonded length check
    p_ch30 = copy.deepcopy(p_final)
    p_ch30["ns_blade_end_step"]["end_back_chamfer_mm"] = 0.30
    m_ch30 = _nut_metrics(p_ch30, nut_base)
    m_ch30.pop("feats")

    base_r11 = round(float(nut_base.exterior.distance(Point(*L_base["N"])) - 1.525), 4)

    # 7075-T6 bore ligament stress check (assumed hand calculation, conservative)
    # Worst axial drag inboard (creep in) = 0.30 * 1011.5 N = 303.45 N across W_min = 6.4 mm.
    # Two load paths on the inboard pocket corner toward the O3.05 mm pivot bore:
    # 1) Minimum pocket-floor-corner-to-bore radial thickness = R11_blade_to_bore_mm (1.5732 mm).
    # 2) Outer notch-relief-to-bore minimum wall = R11_nut_body_mm (1.1268 mm).
    drag_max = MU * N_NS_CASES["600_v3b16_env"]  # 303.45 N
    w_min = 6.4
    t_lig = m_fin["R11_nut_body_mm"]
    t_blade_wall = m_fin["R11_blade_to_bore_mm"]
    # Shear tear-out across two shear planes of thickness t_blade_wall * W vs net-section compression/bending
    # Conservative single-plane direct shear across thinnest wall t_lig * w_min:
    tau_single = drag_max / (t_lig * w_min)
    # Two-plane shear tear-out across t_blade_wall * w_min:
    tau_double_tearout = drag_max / (2.0 * t_blade_wall * w_min)
    # Bearing on inboard pocket wall (deep wall depth = tb - proud = 1.25 - 0.15 = 1.10 mm; even over 0.65 mm min):
    sigma_bear_inboard = drag_max / (0.65 * w_min)
    # Hoop / net ligament stress around O3 bore from N_ns = 1011.5 N (spread across 6.6 mm thickness, worst 6.4):
    # Outer lug on string side is far thicker; min 1.1268 mm is on unload/relieved notch corner side, not string lug.
    sig_lig_direct = N_NS_CASES["600_v3b16_env"] / (t_lig * w_min)

    return {
        "v3b16_baseline": {"R11_nut_body_mm": base_r11, "pivot_B": v3b["pivots_B"]["nut"]},
        "a7n_on_v3b16_s3.4_t1.20": m_a7n,
        "final_v3b16_s3.9_t1.25_ch0.25": m_fin,
        "final_top_chamfer_ch0.30": {
            "bonded_floors_segment_mm": m_ch30["bonded_floors_segment_mm"],
            "bonded_len_station_dL0.14_mm": m_ch30["bonded_len_station_dL0.14_mm"],
        },
        "ligament_7075_T6_hand_check": {
            "provenance": "assumed hand calc on simulated 600 N envelope N_ns=1011.5 N, drag=303.45 N, w=6.4 mm",
            "old_R11_nut_mm": m_a7n["R11_nut_body_mm"],
            "new_R11_nut_mm": t_lig,
            "new_R11_blade_wall_mm": t_blade_wall,
            "tau_single_ligament_MPa": round(tau_single, 1),
            "tau_double_tearout_MPa": round(tau_double_tearout, 1),
            "SF_shear_vs_331MPa": round(LIM["7075_Ssy"] / tau_single, 2),
            "bearing_inboard_wall_MPa": round(sigma_bear_inboard, 1),
            "SF_bearing_vs_503MPa": round(LIM["7075_Sy"] / sigma_bear_inboard, 2),
            "note": (
                "R11 protected the 7075 wall around the O3.05 mm pivot bore on the catch-face side (baseline 1.703 mm). "
                "Extending the pocket floor inboard from 3.40 to 3.90 mm reduces the closest pocket-wall-to-bore "
                "thickness to 1.573 mm (>= 1.50 mm) and the outer land-relief corner distance to the bore to 1.127 mm. "
                "No load acts tension-wise across that 1.127 mm corner; worst inboard drag (303.5 N) gives 42.1 MPa "
                "single-plane shear (SF 7.9 vs 331 MPa) and 72.9 MPa pocket-wall bearing (SF 6.9 vs 503 MPa). "
                "String & sear bore loads are carried by the thick lug and rear wall, not this corner."
            ),
        },
    }


def r9c_tables(geo: dict) -> dict:
    fin = geo["final_v3b16_s3.9_t1.25_ch0.25"]
    ch30 = geo["final_top_chamfer_ch0.30"]
    lengths = {
        "segment_ch0.25": fin["bonded_floors_segment_mm"],
        "segment_ch0.30_worst": ch30["bonded_floors_segment_mm"],
        "station_dL0.14": fin["bonded_len_station_dL0.14_mm"],
    }
    by_case = {}
    for label, Ln in lengths.items():
        rows = {}
        for nm, Pn in N_NS_CASES.items():
            drag = MU * Pn
            rows[nm] = {"N_ns": Pn, "drag_N": round(drag, 2),
                        **{f"w{w}": round(drag / (Ln * w), 2) for w in WIDTHS}}
        rows_all_mu = {}
        for (F, mu), dpair in N_NS_ALL_MU.items():
            for kind, Pn in dpair.items():
                drag = mu * Pn
                rows_all_mu[f"{F}N_mu{mu:.2f}_{kind}"] = {
                    "N_ns": Pn, "drag_N": round(drag, 2),
                    **{f"w{w}": round(drag / (Ln * w), 2) for w in WIDTHS}
                }
        worst_w64 = max(v["w6.4"] for v in rows.values())
        by_case[label] = {
            "bonded_len_mm": Ln,
            "mu0.30_summary": rows,
            "all_mu": rows_all_mu,
            "worst_w6.4_MPa": worst_w64,
            "pass_10MPa": bool(worst_w64 <= LIM["R9c"]),
        }
    return by_case


def r9b_table() -> dict:
    drags = {
        "600_v3b16_env": MU * N_NS_CASES["600_v3b16_env"],   # 303.45 N
        "600_v3b16_nom": MU * N_NS_CASES["600_v3b16_nom"],   # 300.75 N
        "517_v3b16_env": MU * N_NS_CASES["517_v3b16_env"],   # 261.48 N
        "600_T12_ref": MU * N_NS_CASES["600_T12_ref"],       # 295.59 N
    }
    w = 6.4
    rows = []
    for reb in REBATE:
        for b in B_BAND:
            for cd in CD_LAND:
                for e in E_HEEL:
                    for r in R_SPEC:
                        fouls = cd + b < r - 1e-9
                        fl = min(reb - b - cd - e, reb - r - e)
                        rows.append({
                            "rebate": reb, "b": b, "c_plus_d": cd, "e": e, "r": r, "fouls": fouls,
                            "flat_mm": round(fl, 4),
                            **{k: round(P / (w * fl), 1) for k, P in drags.items()},
                        })
    adm = [r for r in rows if not r["fouls"]]
    worst = min(adm, key=lambda r: r["flat_mm"])
    nom = [r for r in adm if r["rebate"] == 0.45 and r["b"] == 0.05 and r["c_plus_d"] == 0.12 and r["e"] == 0.01 and r["r"] == 0.12][0]
    return {
        "n_cases": len(rows),
        "n_foul": len(rows) - len(adm),
        "fouls_possible": len(rows) != len(adm),
        "worst": worst,
        "nominal": nom,
        "pass_250MPa": bool(worst["600_v3b16_env"] <= LIM["R9b"]),
    }


def write_spec_and_run_latch(full_params: dict) -> tuple[dict, list[dict]]:
    from px2_twin.sims.latch_contact import trigger_v3 as G
    import nut_pivot_cases as C

    gen = G.generate(full_params)
    spec = {
        "generator": "px2_twin.sims.latch_contact.trigger_v3:generate",
        "name": "trigger_v3_trig03_final",
        "note": (
            "TRIG-03 final candidate on v3b16 (CAD NutV2-1 outline, bore B(-185.9867, 16.0)): "
            "1.25/0.45/0.80 pre-hardened ground insert, root r 0.12-0.13, DTI-read milled notch (F1), "
            "s_in 3.90 mm, epoxy-only retention at end of release (Gabriel 2026-12-02). Do not edit by hand."
        ),
        "parameters": full_params,
        **gen,
    }
    OUT_SPEC.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8", newline="\n")

    # Contact feature comparison vs v3b16 baseline
    v3b_params = json.loads(V3B16_SPEC_PATH.read_text(encoding="utf-8"))["parameters"]
    cf_base = G.contact_features(v3b_params)
    cf_fin = G.contact_features(full_params)
    a = copy.deepcopy(cf_base)
    b = copy.deepcopy(cf_fin)
    a["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = None
    b["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = None
    contacts_identical_except_inboard_end = (a == b)

    # Run true latch simulations (nominal v3b16 spec with final insert)
    piv = tuple(spec["pivots_B"]["nut"])
    runs = []
    for F in (517.0, 600.0):
        for mu in (0.05, 0.15, 0.30):
            d = C.design_for("v3b16_final", mu, spec=spec, nut_pivot=piv)
            res, seen = C.run_design(d, force_N=F)
            row = C.row_of(res, d, f"final_{int(F)}N_mu{mu:.2f}", {"F_draw_N": seen.get("F_draw")})
            row.pop("latched_frame", None)
            row.pop("force_envelope", None)
            runs.append(row)

    latch_summary = {
        "contacts_identical_to_v3b16_except_inboard_p0": contacts_identical_except_inboard_end,
        "all_captured": all(r["captured"] for r in runs),
        "all_released": all(r["released"] for r in runs),
        "max_interf_mm": max(r["max_interf_mm"] for r in runs),
        "min_push_deg": min(r["min_push_deg"] for r in runs),
        "runs": runs,
    }
    return spec, latch_summary


def _fe_worker(job):
    h_mm, root_r_mm, h_root = job
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(HERE))
    import trig03_rework6 as RW6
    import trig03_root_fe as FE

    RW6._patched_sections("d", 0.14)
    _, p = load_full_params({
        "ns_blade_end_step": {"h_mm": h_mm, "root_r_mm": root_r_mm}
    })
    g, loc = FE.local_insert(p)
    st = g["step"]
    r = float(st["root_r_mm"])
    tb, reb = g["tb"], float(st["h_mm"])
    s_sh = g["s_sh"]
    rc = (s_sh + r, tb - reb + r)
    P, tri, _ = FE.mesh(loc, rc[0], rc[1], h_root, r_arc=r)
    K0, B, D, A = FE.assemble(P, tri)
    dist = np.linalg.norm(P - np.array(rc), axis=1)
    near_root = dist < r + 0.12

    combos = [
        (m, case, ea, ln, gt, k, c, e)
        for m in ("lost", "intact")
        for case in ("drawn", "no_wedge")
        for ea, ln in ((3.0, 0.02), (2.0, 0.08))
        for gt in (0.02, 0.10)
        for k in (3e3 / 0.05, 1e7)
        for c in (0.08, 0.13)
        if not (c < r - gt - 1e-12)
        for e in (0.0, 0.02)
    ]

    rows = []
    tipping = set()
    for (mode, case, E_a, ln, g_tip, k_sh, c, e) in combos:
        band = (tb - reb + g_tip + c, tb - e)
        best = {"root": 0.0, "tip_away": 0.0, "elsewhere": 0.0, "where_root": None, "where_tip": None, "shoulder_N_per_kN": None}
        for s_c in FE_LOADS:
            u, shf, it = FE.solve_case(P, tri, K0, g, s_c, 1000.0, mode, case, E_a, ln, 0.0, band, k_sh)
            if np.abs(u).max() > 0.5 or it >= 19:
                tipping.add((mode, case, s_c, "runaway" if np.abs(u).max() > 0.5 else "active_set_not_settled"))
                continue
            _, s1n = FE.stresses(P, tri, B, D, A, u)
            patch = np.abs(P[:, 0] - s_c) <= 0.25
            away = ~patch & ~near_root & (P[:, 0] > s_sh)
            v = float(s1n[near_root].max())
            if v > best["root"]:
                i = int(np.argmax(np.where(near_root, s1n, -1e9)))
                best["where_root"] = {
                    "s": round(float(P[i, 0]), 4), "z": round(float(P[i, 1]), 4),
                    "on_root_radius": bool(abs(dist[i] - r) < 0.003), "s_c": s_c,
                }
                best["shoulder_N_per_kN"] = round(shf, 1)
            vt = float(s1n[away].max())
            if vt > best["tip_away"]:
                j = int(np.argmax(np.where(away, s1n, -1e9)))
                best["where_tip"] = {"s": round(float(P[j, 0]), 4), "z": round(float(P[j, 1]), 4), "s_c": s_c}
            best["root"] = max(best["root"], v)
            best["tip_away"] = max(best["tip_away"], vt)
            best["elsewhere"] = max(best["elsewhere"], float(s1n[~patch & ~near_root].max()))
        rows.append({
            "mode": mode, "case": case, "E_a": E_a, "line": ln, "g_tip": g_tip, "k_sh": k_sh,
            "c": c, "e": e, "band": [round(band[0], 3), round(band[1], 3)],
            **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in best.items()},
        })

    out = {"h_mm": h_mm, "tip_mm": round(tb - h_mm, 2), "root_r_mm": root_r_mm, "h_root": h_root, "nodes": int(len(P)), "n_combos": len(rows)}
    for mode in ("lost", "intact"):
        sub = [r_ for r_ in rows if r_["mode"] == mode]
        wr = max(sub, key=lambda x: x["root"])
        wt = max(sub, key=lambda x: x["tip_away"])
        out[f"root_{mode}_per_kN"] = wr["root"]
        out[f"root_{mode}_worst_combo"] = {k: wr[k] for k in ("case", "E_a", "line", "g_tip", "k_sh", "c", "e", "band", "where_root", "shoulder_N_per_kN")}
        out[f"tip_away_{mode}_per_kN"] = wt["tip_away"]
        out[f"tip_away_{mode}_worst_combo"] = {k: wt[k] for k in ("case", "E_a", "line", "g_tip", "c", "e", "where_tip")}
        out[f"elsewhere_{mode}_per_kN"] = max(x["elsewhere"] for x in sub)

    out["MPa_W6.6"] = {}
    out["MPa_W6.4_scaled"] = {}
    keys_kN = ("root_lost", "root_intact", "tip_away_lost", "tip_away_intact", "elsewhere_lost", "elsewhere_intact")
    for nm, Pn in N_NS_CASES.items():
        f66 = Pn / 1000.0
        f64 = f66 * (6.6 / 6.4)
        out["MPa_W6.6"][nm] = {k: round(out[f"{k}_per_kN"] * f66, 1) for k in keys_kN}
        out["MPa_W6.4_scaled"][nm] = {k: round(out[f"{k}_per_kN"] * f64, 1) for k in keys_kN}

    w517 = max(out["MPa_W6.6"]["517_v3b16_env"].values())
    w517_64 = max(out["MPa_W6.4_scaled"]["517_v3b16_env"].values())
    w600 = max(out["MPa_W6.6"]["600_v3b16_env"].values())
    w600_64 = max(out["MPa_W6.4_scaled"]["600_v3b16_env"].values())
    out["verdict"] = {
        "worst_517_env_W6.6": w517,
        "worst_517_env_W6.4": w517_64,
        "limit_517": LIM["fatigue_517_ground"],
        "worst_600_env_W6.6": w600,
        "worst_600_env_W6.4": w600_64,
        "limit_600": LIM["static_600"],
        "pass_W6.6": bool(w517 <= LIM["fatigue_517_ground"] and w600 <= LIM["static_600"]),
        "pass_W6.4": bool(w517_64 <= LIM["fatigue_517_ground"] and w600_64 <= LIM["static_600"]),
    }
    out["tipping_no_bond"] = sorted(tipping)
    return out


def extract_frame_b_geometry(full_params: dict, spec: dict) -> dict:
    """Extract clean Frame-B lines/arcs/centres directly from generator outputs for docs/handoffs/TRIG-03.md."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G

    p = {**G.DEFAULTS, **full_params}
    L = G.derive(p)
    snap = load_snapshot().latch
    nut, f_n = G._nut(p, L, G._nut_base_rel(p, L["N"], snap.nut_poly_rel))
    sear, _, f_s = G._sear(p, L)
    trig, f_t = G._trigger(p, L, snap.trigger_poly_rel, L["_sear_no_tail_dowel"])
    cf = G.contact_features(p)

    N = L["N"]
    S = L["S"]
    T = L["T"]
    C_ns = L["C_ns"]
    d_ns = L["d_ns"]
    t_out = np.array([-d_ns[1], d_ns[0]])
    t_out = t_out if np.dot(t_out, C_ns - N) > 0 else -t_out
    d_in = -d_ns  # into nut body
    t_in = -t_out

    def pt(s: float, z: float) -> list[float]:
        q = C_ns + t_out * s + d_in * z
        return [round(float(q[0]), 4), round(float(q[1]), 4)]

    st = p["ns_blade_end_step"]
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C_ns - N)) - 0.05
    s_sh = out_len - st["len_mm"]
    tb = float(p["ns_blade_t_mm"])
    reb = float(st["h_mm"])
    r_root = float(st["root_r_mm"])
    ch = float(st["end_back_chamfer_mm"])
    s_in = float(p["ns_blade_len_in_mm"])
    nt = st["root_notch"]

    # Convert relative chains in contact_features to absolute Frame B
    def abs_chain(chain, piv):
        out = []
        for item in chain:
            d_ = dict(item)
            for k in ("p0", "p1", "c"):
                if k in d_:
                    d_[k] = [round(d_[k][0] + piv[0], 4), round(d_[k][1] + piv[1], 4)]
            out.append(d_)
        return out

    return {
        "pivots_B": {
            "nut": [round(float(N[0]), 4), round(float(N[1]), 4)],
            "sear": [round(float(S[0]), 4), round(float(S[1]), 4)],
            "trigger": [round(float(T[0]), 4), round(float(T[1]), 4)],
        },
        "key_points_B": {
            "C_ns": [round(float(C_ns[0]), 4), round(float(C_ns[1]), 4)],
            "d_ns_out_normal": [round(float(d_ns[0]), 6), round(float(d_ns[1]), 6)],
            "t_ns_outboard": [round(float(t_out[0]), 6), round(float(t_out[1]), 6)],
            "P_n_nose_dowel": [round(float(L["P_n"][0]), 4), round(float(L["P_n"][1]), 4)],
            "P_t_tail_dowel": [round(float(L["P_t"][0]), 4), round(float(L["P_t"][1]), 4)],
            "C_st": [round(float(L["C_st"][0]), 4), round(float(L["C_st"][1]), 4)],
            "d_st_normal": [round(float(L["d_t"][0]), 6), round(float(L["d_t"][1]), 6)],
            "sear_lock_pin_B": [round(float(L["_sear_lock_pin"][0]), 4), round(float(L["_sear_lock_pin"][1]), 4)],
        },
        "nut_catch_insert_B": {
            "material": "pre-hardened ground tool steel (assumed Sut >= 2000 MPa, no HT/milling)",
            "width_y_mm": "6.50..6.60 nominal (6.40 stoned floor)",
            "s_in_mm": s_in,
            "out_len_mm": round(out_len, 4),
            "s_shoulder_mm": round(s_sh, 4),
            "loops_B": {
                "face_inboard_corner": pt(-s_in, 0.0),
                "face_contact_C_ns": pt(0.0, 0.0),
                "face_outboard_corner": pt(out_len, 0.0),
                "outboard_back_chamfer_end": pt(out_len, tb - reb - ch),
                "outboard_back_chamfer_start": pt(out_len - ch, tb - reb),
                "tip_back_root_tangent": pt(s_sh + r_root, tb - reb),
                "root_arc_center": pt(s_sh + r_root, tb - reb + r_root),
                "root_arc_radius_mm": r_root,
                "shoulder_face_root_tangent": pt(s_sh, tb - reb + r_root),
                "heel_bottom_corner": pt(s_sh, tb),
                "inboard_back_corner": pt(-s_in, tb),
            },
        },
        "nut_7075_pocket_B": {
            "material": "7075-T6",
            "width_y_mm": "6.60 (+/-0.05 CAD plate)",
            "pivot_bore_B": {"c": [round(float(N[0]), 4), round(float(N[1]), 4)], "d_mm": 3.0, "tol": "H7 (+0.010/-0.000), max 3.05"},
            "periphery_arc_B": {"c": [round(float(N[0]), 4), round(float(N[1]), 4)], "r_mm": p["ns_R_periphery_mm"]},
            "closer_face_trim_mm": p["ns_closer_face_trim_mm"],
            "deep_floor_inboard_end": pt(-s_in, tb),
            "deep_floor_shoulder_corner": pt(s_sh, tb),
            "step_face_bottom": pt(s_sh, tb),
            "step_face_notch_land_bottom": pt(s_sh, tb - reb + nt["depth_mm"]),
            "notch_land_corner": pt(s_sh + nt["len_mm"], tb - reb + nt["depth_mm"]),
            "notch_riser_top": pt(s_sh + nt["len_mm"], tb - reb),
            "step_top_outboard": pt(out_len, tb - reb),
            "land_relief_inboard_end": pt(-(s_in + p["ns_land_relief_clear_mm"]), p["blade_t_mm"] - p["blade_pocket_depth_mm"]),
        },
        "contact_chains_B": {
            "nut_sear_blade_B": abs_chain(cf["nut_sear"]["blade"]["chain_rel_nut_B"], spec["pivots_B"]["nut"]),
            "nut_sear_dowel_B": {
                "c": [round(cf["nut_sear"]["dowel"]["c_rel_sear_B"][0] + spec["pivots_B"]["sear"][0], 4),
                      round(cf["nut_sear"]["dowel"]["c_rel_sear_B"][1] + spec["pivots_B"]["sear"][1], 4)],
                "r": cf["nut_sear"]["dowel"]["r"],
            },
            "sear_trigger_blade_B": abs_chain(cf["sear_trigger"]["blade"]["chain_rel_trigger_B"], spec["pivots_B"]["trigger"]),
            "sear_trigger_dowel_B": {
                "c": [round(cf["sear_trigger"]["dowel"]["c_rel_sear_B"][0] + spec["pivots_B"]["sear"][0], 4),
                      round(cf["sear_trigger"]["dowel"]["c_rel_sear_B"][1] + spec["pivots_B"]["sear"][1], 4)],
                "r": cf["sear_trigger"]["dowel"]["r"],
            },
        },
        "sear_summary": {
            "material": "4140 steel (heat-treated per DESIGN_LOCK)",
            "pivot_bore_B": {"c": [round(float(S[0]), 4), round(float(S[1]), 4)], "d_mm": 3.0, "boss_r_mm": p["boss_r_mm"]},
            "front_arc_B": p["sear_front_arc"],
            "lock_pin_B": {"c": [round(float(L["_sear_lock_pin"][0]), 4), round(float(L["_sear_lock_pin"][1]), 4)], "d_mm": p["sear_lock_pin"]["d"]},
            "step_x_B": p["step_x_B"],
            "features": f_s,
        },
        "trigger_halves_summary": {
            "material": "7075-T6 twin halves (2.0 mm gap between halves, CAD TriggerLeft-1 / TriggerRight-1) + hardened catch blade insert",
            "pivot_bore_B": {"c": [round(float(T[0]), 4), round(float(T[1]), 4)], "boss": "per CAD TriggerLeft-1"},
            "blade_t_mm": p["blade_t_mm"],
            "engagement_mm": p["st_engagement_mm"],
            "hold_deg": p["st_hold_deg"],
            "pad_cut_line": p["trigger_pad_cut_line"],
            "web": p["trigger_web"],
            "features": f_t,
        },
        "nut_features": f_n,
    }


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "fast"
    procs = min(int(sys.argv[2]) if len(sys.argv) > 2 else 2, 4)

    _, full_params = load_full_params()
    old = json.loads(OUT_TABLES.read_text(encoding="utf-8")) if OUT_TABLES.exists() else {}
    old["provenance"] = (
        "Loads `simulated` (2D latch twin, v3b16 nominal & envelope N_ns, and TRIG-12 ref); "
        "CAD outline & pivots `from CAD` (nut_base=cad_nutv2, z=16.0); stresses `assumed` (hand calc + 2D CST FE); "
        "insert steel grade `assumed` (pre-hardened ground flat stock, Sut >= 2000 MPa); nothing physically validated."
    )
    old["limits"] = LIM
    old["params_override_file"] = "docs/trigger_v3/trig03_v3b16_final_params.json"
    old["spec_file"] = "docs/trigger_v3/trigger_v3_trig03_final_spec.json"
    old["gabriel_decisions_2026_12_02"] = {
        "retention": "Epoxy-only at end of release (s > 0.90 mm); no geometric hold-down. TRIG-CHK2 owns peel stress.",
        "pivot_z": 16.0,
        "route": "v3b16 (CAD NutV2-1 outline about B(-185.9867, 16.0))",
        "length_extension": "Inboard s_in 3.40 -> 3.90 mm (preserves outer nut profile, catch face, sear & closer)",
        "insert_thickness_update": "1.20 -> 1.25 mm (tip 0.75 -> 0.80, chamfer 0.20 -> 0.25) so v3b16 517 N fatigue tip stress passes <= 763.5 MPa without weakening limits.",
    }

    if mode in ("fast", "all"):
        geo = geometry_and_r11()
        old["geometry"] = geo
        old["R9c"] = r9c_tables(geo)
        old["R9b"] = r9b_table()
        spec, latch = write_spec_and_run_latch(full_params)
        old["latch"] = latch
        old["frame_b_geometry"] = extract_frame_b_geometry(full_params, spec)
        print("Geo/R11:", geo["final_v3b16_s3.9_t1.25_ch0.25"])
        print("R9c segment w6.4 @ 1002.5 / 1011.5:", old["R9c"]["segment_ch0.25"]["mu0.30_summary"]["600_v3b16_nom"]["w6.4"], old["R9c"]["segment_ch0.25"]["mu0.30_summary"]["600_v3b16_env"]["w6.4"])
        print("R9c station d_L0.14 w6.4 @ 1002.5 / 1011.5:", old["R9c"]["station_dL0.14"]["mu0.30_summary"]["600_v3b16_nom"]["w6.4"], old["R9c"]["station_dL0.14"]["mu0.30_summary"]["600_v3b16_env"]["w6.4"])
        print("R9b worst @ 303.45N w6.4:", old["R9b"]["worst"]["600_v3b16_env"], "pass:", old["R9b"]["pass_250MPa"])
        print("Latch all ok:", latch["all_captured"], latch["all_released"], "interf:", latch["max_interf_mm"], "min_push:", latch["min_push_deg"])

    if mode in ("fe", "all"):
        jobs = [
            (0.46, 0.12, 0.001),  # thinnest tip 0.79, min spec root r 0.12, converged h=0.001
            (0.45, 0.12, 0.001),  # nominal tip 0.80, min spec root r 0.12, converged h=0.001
        ]
        with mp.get_context("spawn").Pool(min(procs, len(jobs))) as pool:
            fe_res = pool.map(_fe_worker, jobs)
        old["fe_h0.001"] = {f"h{r['h_mm']}_tip{r['tip_mm']}_r{r['root_r_mm']}": r for r in fe_res}
        for k, v in old["fe_h0.001"].items():
            print("FE", k, "W6.6:", v["MPa_W6.6"]["517_v3b16_env"], v["MPa_W6.6"]["600_v3b16_env"], v["verdict"])

    OUT_TABLES.write_text(json.dumps(old, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT_SPEC.name, "and", OUT_TABLES.name)


if __name__ == "__main__":
    main()
