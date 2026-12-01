"""TRIG-03 option A (Gabriel 2026-12-01, review B3): nut catch insert 1.0 thick with a 0.35 tip step, longer blade,
filed land relief over its inboard end.

The geometry must: keep the catch face where it was (the latch contact is unchanged); back the insert with 7075 in
both drag directions (outboard: the step shoulder, inboard: the pocket end wall); leave no 7075 on the blade face
(no lip, no closed slot); keep R11 (bore wall >= 1.5) and R5 (>= 1.0 of 7075 behind the insert under the contact);
and give enough bond area that the bond alone stays <= 10 MPa at 600 N, mu 0.30 (R9c) for the chosen variant.
"""
import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import LineString, Point, Polygon

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

DOCS = Path(__file__).resolve().parents[3] / "docs" / "trigger_v3"
VARIANTS = {"A": "trig03_optA_params.json", "A2": "trig03_optA2_params.json"}
CHOSEN = "A2"
N_NS_MAX_600_MU030 = 956.0      # N, simulated (r9c_runs.py, TRIG-03 runs, identical for A and A2 and as released)


def _cand():
    return json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]


def _over(v):
    return json.loads((DOCS / VARIANTS[v]).read_text(encoding="utf-8"))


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


def _nut(params):
    p = {**G.DEFAULTS, **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, L["C_ns"] - L["N"]) < 0:
        t = -t                                          # + = outboard
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(L["C_ns"] - L["N"])) - 0.05
    return p, L, nut, nut.difference(L["_nut_blade"]), d, t, out_len


def test_defaults_off_and_candidate_unchanged():
    assert G.DEFAULTS["ns_blade_t_mm"] is None and G.DEFAULTS["ns_land_relief"] is False
    cand = _cand()
    committed = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))
    assert G.generate(cand)["profiles_rel_B"] == committed["profiles_rel_B"]


@pytest.mark.parametrize("v", sorted(VARIANTS))
@pytest.mark.parametrize("tol_face", [-0.08, 0.0, 0.08])
def test_insert_backed_both_ways(v, tol_face):
    p, L, nut, body, d, t, out = _nut({**_cand(), **_over(v), "tol_ns_face_mm": tol_face})
    blade, C = L["_nut_blade"], L["C_ns"] + d * tol_face
    tb, h = p["ns_blade_t_mm"], p["ns_blade_end_step"]["h_mm"]
    assert tb >= 1.0 and abs((tb - h) - 0.65) < 1e-9                     # Gabriel: >= 1.0 insert, 0.65 tip
    s_sh = out - p["ns_blade_end_step"]["len_mm"]
    # full 1.0 section under the contact, 0.65 tip beyond the shoulder with 7075 (the step) under it
    assert blade.contains(Point(*(C - d * (tb - 0.06))))
    assert blade.contains(Point(*(C + t * (s_sh + 0.3) - d * (tb - h - 0.06))))
    assert body.contains(Point(*(C + t * (s_sh + 0.3) - d * (tb - h + 0.06))))
    # outboard: 7075 directly outboard of the shoulder over the step height
    z = -(tb - h / 2)
    assert blade.contains(Point(*(C + t * (s_sh - 0.1) + d * z)))
    assert body.contains(Point(*(C + t * (s_sh + 0.1) + d * z)))
    # inboard: 7075 directly inboard of the blade end over the deep part of the pocket
    a = C - t * p["ns_blade_len_in_mm"]
    for depth in (0.3, 0.5, 0.8):
        assert body.contains(Point(*(a - t * 0.1 - d * depth)))


@pytest.mark.parametrize("v", sorted(VARIANTS))
def test_no_7075_on_the_blade_face(v):
    p, L, nut, body, d, t, out = _nut({**_cand(), **_over(v)})
    C, proud = L["C_ns"], p["blade_t_mm"] - p["blade_pocket_depth_mm"]
    s_in = p["ns_blade_len_in_mm"]
    strip = Polygon([C - t * s_in - d * (proud - 0.01), C + t * out - d * (proud - 0.01),
                     C + t * out + d * 0.6, C - t * s_in + d * 0.6])
    assert body.intersection(strip).area < 1e-6


def test_relief_is_needed_without_it_a_lip_buries_the_blade():
    p, L, nut, body, d, t, out = _nut({**_cand(), **_over("A"), "ns_land_relief": False})
    C, s_in = L["C_ns"], p["ns_blade_len_in_mm"]
    strip = Polygon([C - t * s_in, C + t * out, C + t * out + d * 0.6, C - t * s_in + d * 0.6])
    assert body.intersection(strip).area > 0.05


@pytest.mark.parametrize("v", sorted(VARIANTS))
def test_R11_and_R5(v):
    p, L, nut, body, d, t, out = _nut({**_cand(), **_over(v)})
    N, C = L["N"], L["C_ns"]
    assert nut.exterior.distance(Point(*N)) - 1.525 >= 1.5                # R11
    assert L["_nut_blade"].distance(Point(*N)) - 1.525 >= 1.5
    tb = p["ns_blade_t_mm"]
    for s in np.linspace(-p["ns_blade_len_in_mm"] + 0.06, 0.3, 12):         # deep section, contact zone included
        q0 = C + t * s - d * (tb + 1e-3)
        x = LineString([q0, q0 - d * 1.0]).intersection(body)
        assert x.length >= 1.0 - 1e-3                                        # R5: >= 1.0 of 7075 behind the insert


@pytest.mark.parametrize("v", sorted(VARIANTS))
def test_other_parts_and_contacts_unchanged(v):
    cand = _cand()
    g0, g1 = G.generate(cand), G.generate({**cand, **_over(v)})
    for k in ("sear", "trigger", "sear_vs_nut"):
        assert g0["profiles_rel_B"][k] == g1["profiles_rel_B"][k]
    assert g0["pivots_B"] == g1["pivots_B"]
    _contacts_equal_but_face_inner_end(cand, _over(v))
    # the nut outline changes only at the catch blade (face over the contact path untouched)
    p, L, nut, body, d, t, out = _nut({**cand, **_over(v)})
    for s in np.linspace(-0.5, out - 0.15, 10):
        assert L["_nut_blade"].contains(Point(*(L["C_ns"] + t * s - d * 0.01)))


def test_chosen_variant_bond_alone_within_R9c():
    p = {**G.DEFAULTS, **_cand(), **_over(CHOSEN)}
    L = G.derive(p)
    out = p["ns_R_periphery_mm"] - float(np.linalg.norm(L["C_ns"] - L["N"])) - 0.05
    area = (p["ns_blade_len_in_mm"] + out) * 6.6
    assert 0.30 * N_NS_MAX_600_MU030 / area <= 10.0
