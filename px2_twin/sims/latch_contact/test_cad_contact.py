"""TRIG-INSERT: the latch sim's trigger and sear outlines, and its exact sear-trigger contact features, are the CAD's.

Checked against the CAD export (data/meshes/<set>/px2.glb, the mesh set the twin draws) within 0.05 mm:
- the committed outlines (p2_pick_latch_spec.json, used by p2_pick, p2_pick_strbal and p2_sized) equal a fresh
  extraction from the export;
- every vertex of the export's TriggerReleaseBlock and SearRoller (placed in the sim frames the twin draws them in)
  lies on or inside the committed outlines, and the outline does not stand more than 0.05 mm proud of them where they
  form the contact (an independent check: raw mesh vertices, no fitting);
- the exact contact features lie on the outlines (the sim keeps them) and carry the read-back radii.
"""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from px2_twin.sims.latch_contact import cad_contact as CC

SPEC = CC.REPO / "data" / "twin" / "builds" / "p2_pick_latch_spec.json"


@pytest.fixture(scope="module")
def spec():
    return json.loads(SPEC.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def fresh(spec):
    return CC.extract(spec["cad_contact"]["mesh_set"], pivots_B=spec["pivots_B"])


def test_spec_outlines_equal_cad_export(spec, fresh):
    import hashlib

    glb = CC.REPO / "data" / "meshes" / spec["cad_contact"]["mesh_set"] / "px2.glb"
    assert hashlib.sha256(glb.read_bytes()).hexdigest() == spec["cad_contact"]["glb_sha256"]
    for part in ("trigger", "sear"):
        d = CC.outline_deviation(spec["profiles_rel_B"][part], fresh["profiles_rel_B"][part])
        assert d <= CC.TOL_MM, f"{part} outline {d:.4f} mm from the CAD export"


def _place(P, origin, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return (np.asarray(P, float) - origin) @ R.T


@pytest.mark.parametrize("part,node,ref_key", [("trigger", CC.BLOCK_NODE, "trigger_ref_deg"),
                                               ("sear", CC.ROLLER_NODE, "sear_ref_deg")])
def test_contact_parts_vertices_on_outline(spec, part, node, ref_key):
    from shapely.geometry import Point, Polygon

    sc = CC._scene(spec["cad_contact"]["mesh_set"])
    m = CC._mesh(sc, node)
    origin = np.asarray(spec["pivots_B"][part], float)
    V = _place(np.unique(np.round(m.vertices[:, [0, 2]], 6), axis=0), origin, -spec["cad_contact"][ref_key])
    poly = Polygon(spec["profiles_rel_B"][part])
    outside = [poly.exterior.distance(Point(v)) for v in V if not poly.contains(Point(v))]
    assert max(outside, default=0.0) <= CC.TOL_MM
    # where the part is the contact surface, the outline IS the part (not a bigger or smaller shape beside it): the raw
    # vertices on the block's contact arcs (face, release arc), and on the roller within 25 deg of the latch contact
    # normal (the rest of its rim facing the block is behind the sear arm), lie on the
    # outline's boundary within 0.05 mm
    rb = spec["cad_contact"]["readback"]
    VB = np.unique(np.round(m.vertices[:, [0, 2]], 6), axis=0)
    if part == "trigger":
        on = np.zeros(len(VB), bool)
        for arc in (rb["block"]["face"], rb["block"]["release"]):
            on |= np.abs(np.hypot(*(VB - np.asarray(arc["c_B"])).T) - arc["r"]) < 1e-3
    else:
        c = np.asarray(rb["roller"]["c_B"])
        towards = np.asarray(rb["block"]["face"]["c_B"]) - c          # the contact normal at latch (centre line)
        u = (VB - c) / np.hypot(*(VB - c).T)[:, None]
        on = (np.abs(np.hypot(*(VB - c).T) - CC.ROLLER_R_MM) < 0.02) & (u @ (towards / np.hypot(*towards)) > 0.9)
    assert on.sum() >= 4, "no contact-surface vertices selected"
    W = _place(VB[on], origin, -spec["cad_contact"][ref_key])
    assert max(poly.exterior.distance(Point(v)) for v in W) <= CC.TOL_MM


def test_exact_features_are_cads_and_kept(spec):
    from px2_twin.sims.latch_contact import sim as S
    from px2_twin.twin.build import build_design, load_definition

    st = spec["cad_contact"]["sear_trigger"]
    assert st["dowel"]["r"] == pytest.approx(3.5)                    # SearRoller OD 7 (SolidWorks read-back)
    assert [c.get("r") for c in st["blade"]["chain_rel_trigger_B"][:2]] == [6.0, 1.5]
    rb = spec["cad_contact"]["readback"]["block"]
    assert rb["face"]["fit_residual_mm"] < 0.005 and rb["release"]["fit_residual_mm"] < 0.005
    for build in ("p2_sized", "p2_pick"):
        ex = S._resolve_st_exact(build_design(load_definition(build)))
        assert ex is not None and len(ex["chain"]) == 3, f"{build}: the exact sear-trigger contact was dropped"
        assert ex["r"] == pytest.approx(3.5)
