"""TRIG-03 rework 2 (audit TRIG-03.2): nut catch insert, variant A4 (Gabriel's option A: insert 1.0, tip 0.65 under a
0.35 rebate; shoulder moved inboard of the contact path; s_in 3.4).

F1: the step never adds 7075 outside the released nut outline (it was a tab beyond R_p in the dowel's path).
F2: the rebate root lies inboard of the whole contact path, so its bending stays far below the hardened-steel
    allowable even for a sharp corner (docs/trigger_v3/trig03_tip_root.py).
F3: the shoulder flat carries all the drag within R9b at the top of the stated bands.
F4: R9c bond alone on the bonded floors as generated, at the narrowest credible width.
F5: one seating geometry: drawn seated (rebate = step), the text gives the fit band and nothing else.
F6: generated files in LF.
Loads `simulated` (true runs); stresses `assumed` hand calcs.
"""
import json
import math
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import LineString, Point

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

DOCS = Path(__file__).resolve().parents[3] / "docs" / "trigger_v3"
VARIANTS = ("trig03_step_params.json", "trig03_optA_params.json", "trig03_optA2_params.json",
            "trig03_optA4_params.json")
CHOSEN = "trig03_optA4_params.json"
N_NS_MAX = {517: 823.8, 600: 956.0}       # N, simulated, mu 0.30 (r9c_runs.py; identical on every variant)
CONTACT_PATH = (-0.015, 1.345)            # latched creep inward .. end of the release slide (s, mm)


def _cand():
    return json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]


def _over(f):
    return json.loads((DOCS / f).read_text(encoding="utf-8"))


def _nut(params):
    p = {**G.DEFAULTS, **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, L["C_ns"] - L["N"]) < 0:
        t = -t
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(L["C_ns"] - L["N"])) - 0.05
    return p, L, nut, feats, d, t, out_len


def _contacts_equal_but_face_inner_end(cand, over):
    """Every exact contact feature equal, except the nut-sear catch-face line's inboard start (TRIG-11, merged): it
    follows ns_blade_len_in_mm, i.e. the insert's own inboard end, far from the contact path (s -0.015 .. 1.345).
    That point must sit exactly at the insert's inboard end plus the edge break, along the face."""
    import copy
    c0, c1 = G.contact_features(cand), G.contact_features({**cand, **over})
    p = {**G.DEFAULTS, **cand, **over}
    L = G.derive(p)
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, L["C_ns"] - L["N"]) > 0 else -t
    want = L["C_ns"] - t * (p["ns_blade_len_in_mm"] - p["edge_break_mm"]) + d * p["tol_ns_face_mm"] - L["N"]
    got = np.asarray(c1["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"])
    assert np.allclose(got, want, atol=1e-9)
    a, b = copy.deepcopy(c0), copy.deepcopy(c1)
    a["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = b["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = None
    assert a == b


def _r_max_near_catch_edge(nut, L):
    N, C = L["N"], L["C_ns"]
    phi = math.degrees(math.atan2(C[1] - N[1], C[0] - N[0]))
    zone = nut.intersection(G._sector(N, 20.0, phi - 1.0, phi + 8.0))
    return max(float(np.linalg.norm(np.asarray(xy) - N)) for g in getattr(zone, "geoms", [zone])
               for xy in g.exterior.coords)


@pytest.mark.parametrize("f", VARIANTS)
@pytest.mark.parametrize("tol_face", [-0.08, 0.0, 0.08])
def test_F1_no_7075_outside_the_released_outline(f, tol_face):
    cand = _cand()
    _, L0, nut0, _, _, _, _ = _nut({**cand, "tol_ns_face_mm": tol_face})
    _, L1, nut1, _, _, _, _ = _nut({**cand, **_over(f), "tol_ns_face_mm": tol_face})
    added = nut1.difference(nut0).difference(L1["_nut_blade"].buffer(1e-3))
    assert added.area < 1e-4
    assert _r_max_near_catch_edge(nut1, L1) <= _r_max_near_catch_edge(nut0, L0) + 1e-3


def test_F1_the_check_sees_the_tab_when_the_clip_is_off():
    cand = _cand()
    over = _over("trig03_optA2_params.json")
    over = {**over, "ns_blade_end_step": {**over["ns_blade_end_step"], "clip_to_periphery": False}}
    _, L0, nut0, _, _, _, _ = _nut(cand)
    _, L1, nut1, _, _, _, _ = _nut({**cand, **over})
    assert nut1.difference(nut0).difference(L1["_nut_blade"].buffer(1e-3)).area > 0.04
    assert _r_max_near_catch_edge(nut1, L1) > _r_max_near_catch_edge(nut0, L0) + 0.1


def test_F2_root_inboard_of_the_contact_path():
    p, L, nut, feats, d, t, out = _nut({**_cand(), **_over(CHOSEN)})
    st = p["ns_blade_end_step"]
    s_sh = out - st["len_mm"]
    # half a characteristic length of the stiffest credible foundation (E_a 3 GPa, line 0.02: 1/lambda 0.47) and more
    assert s_sh <= CONTACT_PATH[0] - 0.5
    f = next(x for x in feats if x["feature"] == "catch_blade_outboard_step")
    assert f["shoulder_from_latched_contact_mm"] == pytest.approx(s_sh, abs=1e-3)


def test_F2_root_bending_below_allowable_even_sharp():
    import importlib.util
    spec = importlib.util.spec_from_file_location("tr", DOCS / "trig03_tip_root.py")
    tr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tr)
    g = tr.geometry(_over(CHOSEN))
    loads = np.arange(CONTACT_PATH[0], CONTACT_PATH[1] + 1e-9, 0.02)
    Z = 6.6 * (g["tb"] - g["h"]) ** 2 / 6.0
    kt = tr.kt_sharp_bound(g["h"], 0.01)
    assert kt > 12.0
    for F, P in N_NS_MAX.items():
        worst = 0.0
        for case in ("drawn", "no_wedge", "soft3"):
            for E_a, ln, fit in ((3.0, 0.02, 0.0), (2.0, 0.08, 0.02)):
                r = tr.solve(g, P, loads, E_a, ln, fit, case)
                worst = max(worst, float(r["M_root"].max()) / Z)
        limit = tr.STATIC_600 if F == 600 else tr.FAT_INF
        assert kt * worst <= limit


def test_F3_shoulder_flat_within_R9b_at_the_band_corners():
    import importlib.util
    spec = importlib.util.spec_from_file_location("tr", DOCS / "trig03_tip_root.py")
    tr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tr)
    st = _over(CHOSEN)["ns_blade_end_step"]
    rows = tr.shoulder(st)
    assert min(r["h"] for r in rows) == pytest.approx(st["h_mm"] - 0.04)
    assert all(r["MPa_all_drag_600"] is not None and r["MPa_all_drag_600"] <= 250.0 for r in rows)
    # the drawn geometry has that flat: insert and 7075 both on the shoulder line between the breaks
    p, L, nut, feats, d, t, out = _nut({**_cand(), **_over(CHOSEN)})
    body = nut.difference(L["_nut_blade"])
    s_sh = out - st["len_mm"]
    tb = p["ns_blade_t_mm"]
    for z in np.linspace(tb - st["h_mm"] + st["top_break_mm"] + 0.01, tb - st["shoulder_break_mm"] - 0.01, 6):
        q = L["C_ns"] + t * s_sh - d * z
        assert L["_nut_blade"].distance(Point(*(q - t * 0.002))) < 1e-6
        assert body.distance(Point(*(q + t * 0.002))) < 1e-6


def test_F4_bond_alone_on_the_generated_floors():
    p, L, nut, feats, d, t, out = _nut({**_cand(), **_over(CHOSEN)})
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    floor = 0.0
    c = list(blade.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        seg = LineString([a, b])
        if seg.length < 1e-9:
            continue
        m = np.array(seg.interpolate(0.5, normalized=True).coords[0])
        u = (np.array(b) - np.array(a)) / seg.length
        if body.distance(Point(*m)) <= 1e-4 and abs(np.dot(u, t)) > 0.98:
            floor += seg.length
    assert floor < p["ns_blade_len_in_mm"] + out                     # less than the nominal footprint
    for F, Nn in N_NS_MAX.items():
        assert 0.30 * Nn / (floor * 6.4) <= 10.0                       # 6.4 = back edges stoned 0.1 (brief 2.1)


def test_A4_R11_R5_no_lip():
    p, L, nut, feats, d, t, out = _nut({**_cand(), **_over(CHOSEN)})
    N, C = L["N"], L["C_ns"]
    body = nut.difference(L["_nut_blade"])
    assert nut.exterior.distance(Point(*N)) - 1.525 >= 1.5                # R11
    tb, st = p["ns_blade_t_mm"], p["ns_blade_end_step"]
    s_sh = out - st["len_mm"]
    for s in np.linspace(-p["ns_blade_len_in_mm"] + 0.06, s_sh - 0.06, 12):
        q0 = C + t * s - d * (tb + 1e-3)
        assert LineString([q0, q0 - d * 1.0]).intersection(body).length >= 1.0 - 1e-3     # R5 behind the heel
    for s in np.linspace(s_sh + 0.1, 0.3, 6):                              # R5 under the latched contact (tip)
        q0 = C + t * s - d * (tb - st["h_mm"] + 1e-3)
        assert LineString([q0, q0 - d * 1.0]).intersection(body).length >= 1.0 - 1e-3
    proud = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
    from shapely.geometry import Polygon
    strip = Polygon([C - t * p["ns_blade_len_in_mm"] - d * (proud - 0.01), C + t * out - d * (proud - 0.01),
                     C + t * out + d * 0.6, C - t * p["ns_blade_len_in_mm"] + d * 0.6])
    assert body.intersection(strip).area < 1e-6


def test_A4_contacts_and_other_parts_unchanged():
    cand = _cand()
    g0, g1 = G.generate(cand), G.generate({**cand, **_over(CHOSEN)})
    for k in ("sear", "trigger", "sear_vs_nut"):
        assert g0["profiles_rel_B"][k] == g1["profiles_rel_B"][k]
    assert g0["pivots_B"] == g1["pivots_B"]
    _contacts_equal_but_face_inner_end(cand, _over(CHOSEN))


def test_F5_one_seating_geometry():
    p, L, nut, feats, d, t, out = _nut({**_cand(), **_over(CHOSEN)})
    st = p["ns_blade_end_step"]
    tb = p["ns_blade_t_mm"]
    body = nut.difference(L["_nut_blade"])
    s_mid = out - st["len_mm"] + 0.6
    q = L["C_ns"] + t * s_mid - d * (tb - st["h_mm"])                    # tip back = step top (drawn seated)
    assert L["_nut_blade"].distance(Point(*(q + d * 0.002))) < 1e-6
    assert body.distance(Point(*(q - d * 0.002))) < 1e-6
    f = next(x for x in feats if x["feature"] == "catch_blade_outboard_step")
    assert "drawn seated" in f["seat"] and "0.00 to +0.02" in f["seat"]
    assert "0.03 deeper" not in json.dumps(f)


def test_F6_generated_files_are_LF():
    for name in ("trigger_v31_nut_optA4_spec.json", "trigger_v31_nut_optA2_spec.json", "trigger_v31_nut_optA_spec.json",
                 "trigger_v31_nut_step_spec.json", "trig03_optA_tables.json", "trig03_tip_root_tables.json",
                 "trig03_bond_asbuilt_tables.json", "trig03_dowel_path_tables.json"):
        assert b"\r" not in (DOCS / name).read_bytes(), name
