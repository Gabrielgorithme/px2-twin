"""TRIG-INSERT: the latch sim's trigger and sear outlines, and its exact sear-trigger contact features, are the CAD's.

Checked against the CAD export (data/latch_export/<set>/px2.glb, the latch parts as saved today) within 0.05 mm:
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

    glb = CC.glb_path(spec["cad_contact"]["mesh_set"])
    assert hashlib.sha256(glb.read_bytes()).hexdigest() == spec["cad_contact"]["glb_sha256"]
    for part in ("trigger", "sear"):
        d = CC.outline_deviation(spec["profiles_rel_B"][part], fresh["profiles_rel_B"][part])
        assert d <= CC.TOL_MM, f"{part} outline {d:.4f} mm from the CAD export"


def _place(P, origin, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return (np.asarray(P, float) - origin) @ R.T


def _least_to_block(sc, point, roller_c, pivots_B):
    """Least distance (mm) of a point of the roller's rim (CAD pose) to the release block, within the roller's width, over the
    states the parts can reach: sear from 2.5 deg past the CAD pose to 45 deg open, trigger 0 to 21.6 deg pulled, roller
    not inside the trigger group (0.03 mm: the facets). Computed from the meshes (docs/cad/CAD-RESYNC-NEXT/rim_point.py)."""
    from shapely import affinity
    from shapely.geometry import Point
    from shapely.ops import unary_union

    S, T = tuple(pivots_B["sear"]), tuple(pivots_B["trigger"])
    ys = (-2.9, 0.001, 2.9)
    meshes = {n: CC._mesh(sc, n) for n in CC.TRIGGER_NODES}
    cuts = {y: {n: CC._cut_y(m, y) for n, m in meshes.items() if m.bounds[0][1] < y < m.bounds[1][1]} for y in ys}
    block = [cuts[y][CC.BLOCK_NODE] for y in ys]
    group = [unary_union(list(cuts[y].values())) for y in ys]
    opens = np.concatenate([np.arange(-2.5, 8.0, 0.5), np.arange(8.0, 45.1, 2.0)])
    assert 0.0 in opens
    least, latch = math.inf, False
    for t in np.arange(0.0, 21.61, 1.0):
        gs, bs = ([affinity.rotate(g, -t, origin=T) for g in q] for q in (group, block))        # pull: clockwise in B (x, z)
        for op in opens:
            c, p = (affinity.rotate(Point(q), op, origin=S) for q in (roller_c, point))         # the sear opens the other way
            if min(g.distance(c) for g in gs) - CC.ROLLER_R_MM > -0.03:
                latch |= bool(op == 0.0 and t == 0.0)
                least = min(least, *(b.distance(p) for b in bs))
    assert latch, "the latched pose is not among the states checked"
    return least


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
        # Gabriel 2026-12-22 (ROLLER-CHECK-2): "Yes: leave that point out, and check instead that the trigger block stays
        # at least 0.5 mm away from it". The point is bare roller rim beside the sear's arm; the sim outline is the side
        # view, where the arm (|y| 3.4 to 5.2) covers it. Chosen from the CAD mesh of the Sear, never from the outline.
        sear = CC._mesh(sc, "Sear#1")
        beside_arm = on & np.array([all(CC._cut_y(sear, y).contains(Point(v)) for y in (-4.0, 4.0)) for v in VB])
        assert beside_arm.sum() == 1, f"{beside_arm.sum()} rim vertices beside the arm, not the one Gabriel left out"
        assert _least_to_block(sc, VB[beside_arm][0], c, spec["pivots_B"]) >= 0.5
        on &= ~beside_arm
    assert on.sum() >= 4, "no contact-surface vertices selected"
    W = _place(VB[on], origin, -spec["cad_contact"][ref_key])
    assert max(poly.exterior.distance(Point(v)) for v in W) <= CC.TOL_MM


def test_exact_features_are_cads_and_kept(spec):
    from px2_twin.sims.latch_contact import sim as S
    from px2_twin.twin.build import build_design, load_definition

    st = spec["cad_contact"]["sear_trigger"]
    assert st["dowel"]["r"] == pytest.approx(3.5)                    # SearRoller OD 7 (SolidWorks read-back)
    assert [c.get("r") for c in st["blade"]["chain_rel_trigger_B"][:2]] == [4.0, 1.5]
    rb = spec["cad_contact"]["readback"]["block"]
    assert rb["face"]["fit_residual_mm"] < 0.005 and rb["release"]["fit_residual_mm"] < 0.005
    for build in ("p2_sized", "p2_pick"):
        ex = S._resolve_st_exact(build_design(load_definition(build)))
        assert ex is not None and len(ex["chain"]) == 3, f"{build}: the exact sear-trigger contact was dropped"
        assert ex["r"] == pytest.approx(3.5)


def _level(sc, build):
    """The export (stowed) to the sim's level carriage and to the lever with the carriage at the stop, frame B: point -> point.
    From the drawn pins alone, nothing of closer_parts."""
    cg, lv = build.carriage, build.lever
    r, f = (np.array(CC._pin_centre(sc, n)) for n in (CC.REAR_DOWEL, CC.FRONT_DOWEL))
    turn = math.degrees(math.atan2(cg.zF - cg.zR, cg.dx) - math.atan2(*(f - r)[::-1]))
    return lambda P, x_rear: _place(P, r, turn) + (x_rear, cg.zR)


def _closer_mesh_points(sc):
    """The collar of the drawn bushing, the only part of it that reaches the nut: its free face's corners (B x, z)."""
    V = CC._mesh(sc, CC.CLOSER_BUSH).vertices
    return V[V[:, 1] < CC.Y_BUSH][:, [0, 2]]


@pytest.mark.parametrize("build", ["p2_sized", "p2_pick"])
def test_the_sims_closer_is_the_cads(spec, fresh, build):
    """CLOSER-IN-SIM: the closer pin, its bushing and the midarm the sim runs on are the export's within 0.05 mm (the pin was
    0.49 mm away until then, with an older bushing). Red when either side moves."""
    from shapely import affinity
    from shapely.geometry import Point, Polygon

    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_pts_to_b
    from px2_twin.sims.latch_contact import sim as S
    from px2_twin.twin.build import build_design, load_definition

    kept, now = spec["cad_contact"]["closer"], fresh["closer"]
    assert math.dist(kept["pin_rel_pins"], now["pin_rel_pins"]) <= CC.TOL_MM
    assert abs(kept["midarm_joint_mm"] - now["midarm_joint_mm"]) <= CC.TOL_MM
    for k in ("bush_rel_pin", "midarm_rel_eye"):
        assert CC.outline_deviation(kept[k], now[k]) <= CC.TOL_MM, k

    # and where the sim puts them, against the raw mesh
    design = build_design(load_definition(build))
    sim = S._LatchSim(S._build_latch_cfg(design, load_snapshot()))
    sim.t = 0.0
    sim.set_pose()
    sc, at = CC._scene(spec["cad_contact"]["mesh_set"]), design.carriage.rear_stop_x_B
    to_b = lambda q: n_pts_to_b(np.array([S._to_world(sim.pose, p) for p in q]), nut_origin_b=DEFAULT_NUT_ORIGIN_B)  # noqa: E731
    level = _level(sc, design)
    pin = level([CC._pin_centre(sc, CC.CLOSER_DOWEL)], at)[0]
    assert math.dist(to_b([sim.cfg["slider"]["pins"][2]["p"]])[0], pin) <= CC.TOL_MM
    assert math.dist(design.carriage.closer_rod_C, pin - (at, design.carriage.zR)) <= CC.TOL_MM     # the twin's drawn closer pin

    def world(b):
        q = b.g.poly
        return Polygon(n_pts_to_b(np.c_[b.px + q[:, 0] * b.c - q[:, 1] * b.s, b.py + q[:, 0] * b.s + q[:, 1] * b.c],
                                  nut_origin_b=DEFAULT_NUT_ORIGIN_B))

    bush = world(sim.bush[0])
    V = level(_closer_mesh_points(sc), at)
    V = V[np.hypot(*(V - pin).T) > 2.0]        # its rim, not its bore; the collar is round, so how it is turned does not matter
    off = lambda dx: max(bush.exterior.distance(Point(v + (dx, 0.0))) for v in V)  # noqa: E731
    assert len(V) >= 12 and off(0.0) <= CC.TOL_MM < off(0.08)
    arm = world(sim.midarm)
    e0, j0 = np.array(CC._pin_centre(sc, CC.REAR_DOWEL)), CC.midarm_joint(sc)
    from px2_twin.core.cycle_adapters import lever_joint

    lv, eye = design.lever, (at, design.carriage.zR)
    j = np.array(lever_joint(lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, eye))
    turn = math.degrees(math.atan2(*(j - eye)[::-1]) - math.atan2(*(j0 - e0)[::-1]))
    cad = affinity.translate(affinity.rotate(CC._cut_y(CC._mesh(sc, CC.MIDARM), 1.5), turn, origin=tuple(e0)), *(np.array(eye) - e0))
    near = Point(eye).buffer(20.0)      # the end of the arm the nut can meet
    assert arm.intersection(near).hausdorff_distance(Polygon(cad.exterior).intersection(near)) <= CC.TOL_MM


def test_closer_nut_and_midarm_never_clash(spec):
    """In every frame of the sim's cycle (what the animation plays): the nut is never more than 0.01 mm inside the closer's
    bushing, its pin, or the drawn midarm. The solve leaves up to 0.004 mm at a contact."""
    from shapely import affinity
    from shapely.geometry import Point, Polygon

    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.cycle_adapters import lever_joint
    from px2_twin.sims.latch_contact import sim as S
    from px2_twin.twin.build import build_design, load_definition

    design = build_design(load_definition("p2_sized"))
    sim = S._LatchSim(S._build_latch_cfg(design, load_snapshot()))
    res, frames, _ = sim.auto_test(travel_step=0.05, f_string=369.0, lt_spec=design.latch, trigger_step_deg=0.25)
    assert res["ok"] and res["maxInterf"] == 0.0 and 0.0 < res["minMidarmGap"] < 0.05
    sc, N = CC._scene(spec["cad_contact"]["mesh_set"]), tuple(design.latch.nut_pivot_B)
    core = affinity.translate(Polygon(spec["profiles_rel_B"]["nut"]).buffer(-0.01), *N)
    cuts = [CC._cut_y(CC._mesh(sc, CC.MIDARM), y) for y in CC.Y_MIDARM]
    e0, j0 = np.array(CC._pin_centre(sc, CC.REAR_DOWEL)), CC.midarm_joint(sc)
    lv, met, closed = design.lever, 0, 0
    for f in frames:
        nut, eye = affinity.rotate(core, -f.nut_deg, origin=N), np.array(f.rear_pin_B)
        j = np.array(lever_joint(lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, tuple(eye)))
        turn = math.degrees(math.atan2(*(j - eye)[::-1]) - math.atan2(*(j0 - e0)[::-1]))
        bush = Polygon(f.bushings_B[0])
        pin = Point(eye + design.carriage.closer_rod_C).buffer(1.5)
        assert not nut.intersects(bush) and not nut.intersects(pin), (f.phase, f.t_mm)
        for c in cuts:
            assert not nut.intersects(affinity.translate(affinity.rotate(c, turn, origin=tuple(e0)), *(eye - e0))), (f.phase, f.t_mm)
        met += nut.distance(bush) < 0.02
        closed = min(closed, f.nut_deg)
    assert len(frames) > 150 and met > 50 and closed < -7.0      # it did see the closer push the nut home


def test_open_stops_are_where_the_drawn_parts_meet(spec, fresh):
    """TWIN-TRUTH-FIX: the nut's open stop was 51.6 deg, a pin the bow no longer has, and the sear went 2.8 deg into its soft
    block. Both are read from the CAD export: the nut on its drawn sleeve (the raw nut mesh against the raw sleeve mesh says
    the same), the sear lug on the drawn 98A block."""
    from shapely import affinity
    from shapely.geometry import Polygon

    rb = spec["cad_contact"]["readback"]["open_stops"]
    now = fresh["readback"]["open_stops"]
    for k in ("nut_open_deg", "sear_block_open_deg"):
        assert rb[k] == pytest.approx(now[k], abs=0.01), k
    assert spec["cad_contact"]["stops_deg"]["nut_open"] == rb["nut_open_deg"]
    sc, N, S = CC._scene(spec["cad_contact"]["mesh_set"]), np.array(spec["pivots_B"]["nut"]), np.array(spec["pivots_B"]["sear"])
    nut, sleeve = CC._silhouette(CC._mesh(sc, "NutV2#1")), CC._silhouette(CC._mesh(sc, CC.SLEEVE_NODE))
    turn = CC._first_touch(nut, sleeve, N, -1.0, 10.0, 70.0)
    sim = affinity.translate(Polygon(spec["profiles_rel_B"]["nut"]), *N)
    drawn = min(np.arange(-6.0, 6.0, 0.05), key=lambda a: affinity.rotate(sim, a, origin=tuple(N)).symmetric_difference(nut).area)
    assert turn - drawn == pytest.approx(rb["nut_open_deg"], abs=0.15)      # the outline's pose is fitted on a 0.05 deg grid
    # the sear, put where the sim puts it at its stop, just meets the block; at the old 33.4 deg it was 1.4 mm2 inside
    blk = CC._mesh(sc, CC.STOP_BLOCK_NODE)
    y = float(blk.bounds[:, 1].mean())
    lug, block = CC._cut_y(CC._mesh(sc, CC.SEAR_NODES[0]), y), CC._cut_y(blk, y)
    inside = lambda open_deg: affinity.rotate(lug, open_deg - spec["cad_contact"]["sear_ref_deg"], origin=tuple(S)).intersection(block).area  # noqa: E731
    assert inside(rb["sear_block_open_deg"]) < 0.01 and inside(33.4) > 1.0


def test_play_stops_the_nut_and_the_sear_at_the_drawn_stops(spec):
    """The release in Play and on the timeline uses those same stops, the nut on its printed sleeve's own law."""
    from px2_twin.toy import toy_trigger as T

    M = T._release_module()
    kw = T.sear_stop_setup(M)["kw"]
    rb = spec["cad_contact"]["readback"]["open_stops"]
    assert kw["sear_stop"][0] == rb["sear_block_open_deg"]
    law = json.loads(T.SLEEVE_LAW_FILE.read_text(encoding="utf-8"))["laws"]["nut"]
    d = 0.5
    F = law["C"] * d ** 1.5
    assert kw["curve_nut"]((d + F / law["k_bend_N_per_mm"]) * 1e-3) == pytest.approx(F, rel=1e-3)


def test_latch_reads_only_the_parts_of_its_export(monkeypatch):
    """Coordinator 12-24: the latch export (data/latch_export) holds every CAD part latch_contact reads, each with the hash of
    the file it was read from, and latch_contact's governing row (data/cad_sync/derived.json) is that export. A part read without being in it fails."""
    import re

    from px2_twin import cad_stale as CS
    from px2_twin.sims.latch_contact import latch_margin as LM
    from px2_twin.sims.latch_contact import mesh_clearance as MC
    from px2_twin.twin.build import build_design, load_definition

    seen, real = set(), CC._mesh
    monkeypatch.setattr(CC, "_mesh", lambda sc, node: (seen.add(node), real(sc, node))[1])
    CC.extract()
    design = build_design(load_definition("p2_sized"))
    LM.pinch(design, LM.drawn_closer(design))
    MC.Meshes()
    # and what the code only names: any "<part>#<n>" in a module of the package, tests included
    here = CC.Path(CC.__file__).parent
    named = {n for f in here.glob("*.py") for n in re.findall(r'"([^"#\n]+#\d+)"', f.read_text(encoding="utf-8"))}
    assert seen <= named <= set(CC.LATCH_NODES)
    assert set(CC._scene(CC.MESH_SET).graph.nodes_geometry) == set(CC.LATCH_NODES)
    with pytest.raises(KeyError, match="LATCH_NODES"):
        real(CC._scene(CC.MESH_SET), "LeftCam" + "#1")
    parts = json.loads((CC.glb_path(CC.MESH_SET).parent / "parts.json").read_text(encoding="utf-8"))
    rows = [r for r in CS.load_manifest()["rows"] if any("latch_contact" in g for g in r.get("governing") or [])]
    assert [r["derived"] for r in rows] == [f"data/latch_export/{CC.MESH_SET}"]
    src = {s["cad"]: s["sha256"] for s in rows[0]["sources"]}
    assert {p["node"] for p in parts["parts"]} == set(CC.LATCH_NODES)
    assert all(src[p["cad"]] == p["sha256"] for p in parts["parts"])
    assert {"Assemblies/PX2.SLDASM", "Assemblies/A. Slider.SLDASM", "Assemblies/A. Arm.SLDASM"} <= set(src)      # the positions


def test_spec_pivots_are_the_drawn_pins(spec, fresh):
    """The pivots the sim turns its parts about are the drawn pins' (was held by the searbush read-back alone)."""
    rb = fresh["readback"]
    for part in ("trigger", "sear"):
        assert math.dist(rb[f"{part}_pivot_pin_B"], spec["pivots_B"][part]) <= CC.TOL_MM, part
    n = rb["nose_dowel"]
    assert n["nose_radius_cad_mm"] == pytest.approx(n["nose_radius_sim_mm"], abs=CC.TOL_MM)
