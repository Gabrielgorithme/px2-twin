"""TRIG-11: the nut-sear contact of the pull statics is exact (the sear nose cross dowel as a true circle on the nut
catch blade's true face line, catch edge break and insert end), so the break, the latched contact and the pull do not
depend on how the exported outlines facet the dowel."""
import copy
import json
import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.paths import SNAPSHOTS_DIR
from px2_twin.sims.latch_contact import sim as S
from px2_twin.sims.latch_contact import trigger_v3 as G

PRESET = "trigger_v3_candidate"

# As-built instance mc777_55 of the reviewer's Monte Carlo (seed 777), deviations as drawn by
# docs/trigger_v2/gate3_tolerance.sample (r14.jsonl). With the faceted nose dowel its break at mu 0.15 moved
# 3.7051 -> 3.6965 deg when every internal increment was quartered (convergence.md section 4, TRIG-01).
MC777_55 = {"tol_ns_face_mm": -0.030697022969810014, "tol_st_face_mm": -0.05230917277572571,
            "tol_nose_dowel_B": [-0.008149875862439515, -0.00908680428048558],
            "tol_tail_dowel_B": [0.005662726486191195, 0.010339804887214005],
            "tol_offset_mm": {"nut": 0.01636755047567588, "sear": -0.0033586817893036837, "trigger": 0.015057007748357786},
            "edge_break_mm": 0.19112519706289677,
            "_piv": {"nut": [-0.0013708916103494597, -0.021263719446542362],
                     "sear": [0.015428707925219286, 0.03167507290961016],
                     "trigger": [-0.02316053037850342, 0.01593166390292931]}}
INTERNAL = ("HOLD_SCAN_DEG", "PULL_SCAN_DEG", "PULL_DIFF_DEG", "PULL_PROBE_DEG", "PULL_ANGLE_TOL_DEG", "BREAK_LATTICE_DEG")


def _instance(dev: dict, tmp_path, mu: float):
    """Design for one as-built instance, built the way gate3_tolerance.run_case builds it."""
    d = load_preset(PRESET)
    raw = json.loads((SNAPSHOTS_DIR / d.latch.profile_spec_file).read_text(encoding="utf-8"))
    params = {**raw["parameters"], **{k: v for k, v in dev.items() if not k.startswith("_")}}
    spec = {**raw, **copy.deepcopy(G.generate(params)), "parameters": params}
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    p = tmp_path / f"inst_{abs(hash(json.dumps(dev, sort_keys=True)))}.json"
    p.write_text(json.dumps(spec))
    d.latch.profile_spec_file = str(p)
    d.latch.nut_pivot_B = (d.latch.nut_pivot_B[0] + piv["nut"][0], d.latch.nut_pivot_B[1] + piv["nut"][1])
    d.latch.mu = mu
    d.solver.latch_convergence_check = False
    return d


def _latched(d):
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    sim.reset()
    sim.move_to(0.0, "approach", None, travel_step=0.05)
    sim.relax(60)
    sim.move_to(sim.tMax, "pull_away", None, travel_step=0.05)
    sim.relax(60)
    assert sim.captured()
    sim.t = min(sim.kin.tAvail, 120.0)
    sim.set_pose()
    sim.fired = True
    return sim


def test_preset_resolves_the_exact_nut_sear_features():
    d = load_preset(PRESET)
    ex = S._resolve_ns_exact(d)
    assert ex is not None
    assert [c["name"] for c in ex["chain"]] == ["catch_face", "catch_edge_break", "insert_outer_end"]
    assert ex["r"] == pytest.approx(1.5)
    assert S._resolve_ns_exact(load_preset("cad_baseline")) is None


def test_exact_nut_pose_on_the_faceted_outlines():
    """At every pull pose the exact contact is used, the dowel touches the true face (gap 0), the faceted outlines
    (inscribed in the true dowel) do not overlap, and the nut angle differs from the faceted contact's by no more
    than the dowel's chord sag."""
    d = load_preset(PRESET)
    d.latch.mu = 0.15
    sim = _latched(d)
    assert sim.ns_exact is not None
    ref = sim._pose_ref()
    for deg in (0.0, 1.0, 2.0, 3.0, 3.7):
        assert sim._pull_pose(deg, ref) and sim._ns_mode == "exact", deg
        ref = sim._pose_ref()
        n_exact = sim.nut.deg
        e = sim.ns_exact.eval(sim.searB, sim.nut)
        assert abs(e["gap"]) < 1e-9 and e["feature"] == "catch_face"
        ct = S._deepest(sim.nut, sim.searB)
        assert ct is None or ct["depth"] <= sim.ST_GUARD_MM
        n_poly = sim._first_contact(sim.nut, sim.searB, True, 1.0, ref["nut"])
        sim.nut.set(n_exact)
        arm = math.hypot(e["x"] - sim.nut.px, e["y"] - sim.nut.py)
        # chord sag of the exported dowel: r (1 - cos(3.75 deg / 2)) = 0.0008 mm, plus the 0.003 simplify tolerance
        assert abs(n_poly - n_exact) * S.DEG * arm < 0.004, (deg, n_poly, n_exact)
    assert sim.ns_fallback_poses == 0


def test_no_force_step_where_the_faceted_dowel_changed_vertex(tmp_path):
    """mc777_55 at mu 0.15: with the faceted nose dowel the bearing vertex changed at 3.688 deg (0.01 deg probe) or
    3.702 deg (0.0025 deg probe): N_ns 760.3 -> 747.6 N, +0.19 N on the finger. With the exact contact the finger
    force is smooth across 3.6875 .. 3.7070 deg (2^-9 deg spacing)."""
    d = _instance(MC777_55, tmp_path, 0.15)
    sim = _latched(d)
    ref = sim._pose_ref()
    for deg in (1.0, 2.0, 3.0, 3.6):
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
    q, f, nns = 2.0 ** -9, [], []
    for j in range(round(3.6875 / q), round(3.7070 / q) + 1):
        assert sim._pull_pose(j * q, ref) and sim._ns_mode == "exact"
        ref = sim._pose_ref()
        tau, i = sim._finger_torque(j * q, 517.0, 0.15, d.latch)
        f.append(tau * i["tg"] / d.latch.trigger_finger_radius_mm)
        nns.append(i["N_ns"])
    # the force falls at about 24 N/deg (0.047 N per point); a vertex change would add a 0.19 N jump on top
    d2 = [abs(c - 2.0 * b + a) for a, b, c in zip(f, f[1:], f[2:])]
    assert max(d2) < 0.01, (d2, f)
    assert all(b < a for a, b in zip(f, f[1:])), f
    d2n = [abs(c - 2.0 * b + a) for a, b, c in zip(nns, nns[1:], nns[2:])]
    assert max(d2n) < 0.5, (d2n, nns)                      # the faceted dowel stepped N_ns by 12.7 N here


def test_mc777_55_break_independent_of_internal_increments(tmp_path, monkeypatch):
    """The one (case, mu) that TRIG-01 left unconverged: every internal increment of the pull statics quartered
    moves the break by at most one coarse break-lattice step (2^-12 deg)."""
    d = _instance(MC777_55, tmp_path, 0.15)
    a = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    for k in INTERNAL:
        monkeypatch.setattr(S._LatchSim, k, getattr(S._LatchSim, k) / 4.0)
    b = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    assert a["ns_contact_model"] == "exact" and a["ns_fallback_poses"] == 0
    assert b["ns_contact_model"] == "exact" and b["ns_fallback_poses"] == 0
    assert abs(a["sear_break_deg"] - b["sear_break_deg"]) <= 2.0 ** -12 + 1e-12
    assert a["trigger_neutral_angle_deg"] == b["trigger_neutral_angle_deg"]


# Convergence tolerances stated in docs/trigger_v3/convergence.md 8.3 (from the smallest rule margins, not from the
# results): break 0.001 deg, R1 / R3 / R4 0.001 mm.
TOL_BREAK_DEG = 0.001
TOL_CORNER_MM = 0.001
MC777_102 = {"tol_ns_face_mm": 0.005384757595378001, "tol_st_face_mm": -0.06878684790613011,
             "tol_nose_dowel_B": [-0.010478478447156938, -0.013633383951194232],
             "tol_tail_dowel_B": [-0.012628077770337032, -0.01794642899725336],
             "tol_offset_mm": {"nut": 0.011492591523119568, "sear": 0.009957984146132089, "trigger": 0.01882605149530636},
             "edge_break_mm": 0.19353783659046325,
             "_piv": {"nut": [0.006389611108054607, -0.020839684229350664],
                      "sear": [0.020440035007899607, 0.036052261939203134],
                      "trigger": [0.0003791048808143519, -0.013872431698705289]}}


def _r4(res):
    return next(c.value for c in res.checks if c.id == "latch_corner_contact")


def test_exact_contact_does_not_depend_on_the_facets(tmp_path, monkeypatch):
    """Nominal at mu 0.30: the export at k = 1 (the committed spec's resolution) and k = 4 give the same break to
    the stated 0.001 deg (it moved by up to 0.29 deg with both contacts faceted)."""
    d = _instance({}, tmp_path, 0.30)
    monkeypatch.setattr(S, "EXPORT_FACET_K", 1)
    a = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    monkeypatch.setattr(S, "EXPORT_FACET_K", 4)
    b = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    assert (a["export_facet_k"], b["export_facet_k"]) == (1, 4)
    assert a["ns_contact_model"] == b["ns_contact_model"] == "exact"
    assert a["st_contact_model"] == b["st_contact_model"] == "exact"
    assert abs(a["sear_break_deg"] - b["sear_break_deg"]) <= TOL_BREAK_DEG
    assert abs(a["latched_N_ns_N"] - b["latched_N_ns_N"]) <= 0.5


def test_corner_measure_converged_on_the_delivered_export(tmp_path, monkeypatch):
    """TRIG-11 rework (audit #1 finding 1): the corner measure of R1 / R3 / R4 is read on the generator's export at
    CORNER_EXPORT_K (chord tolerance / k^2), where it has stopped moving. mc777_55 at mu 0.15 jumped most with the
    1/k chord tolerance (R4 0.2974 / 0.2990 / 0.2904 / 0.2904 mm at k = 1 / 8 / 16 / 32, R3 by 0.0086 mm): at the
    delivered export R1, R3, R4 match the export refined twice more (k = 64) within the stated 0.001 mm, and the
    break within 0.001 deg. At k = 32 this instance is one of the six (case, mu) that miss the 0.001 mm tolerance
    (R3 / R4 +0.0012 mm, a residual that reverses at k = 64; convergence.md 8.7 point 3): that observed value is
    pinned here so that a regression past it fails, it is not a tolerance."""
    # TRIG-20 (Gabriel's decision A, 2026-12-01): corner_R* now carry the true-feature figure of the same rules and
    # limits (R4 0.2914 here), which does not depend on CORNER_EXPORT_K; the vertex figures are corner_vertex_*.
    d = _instance(MC777_55, tmp_path, 0.15)
    assert S.CORNER_EXPORT_K == 16 and S.EXPORT_FACET_K == 1
    ra = TwinEngine().run(d, targets=["latch_contact"])
    runs = {}
    for k in (32, 64):
        monkeypatch.setattr(S, "CORNER_EXPORT_K", k)
        runs[k] = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    a, b, c = ra.sims["latch_contact"], runs[64], runs[32]
    assert (a["corner_export_facet_k"], c["corner_export_facet_k"], b["corner_export_facet_k"]) == (16, 32, 64)
    assert a["corner_export_source"].startswith("generator ")
    assert abs(a["sear_break_deg"] - b["sear_break_deg"]) <= TOL_BREAK_DEG
    for key in ("corner_R4_mm", "corner_R3_latch_mm", "corner_R1_latch_mm", "corner_R1_window_mm"):
        assert abs(a[key] - b[key]) <= TOL_CORNER_MM, key
        assert abs(a[key] - c[key]) <= 0.0012 + 1e-5, key           # observed miss at k = 32, see docstring
    assert a["corner_R4_mm"] < 0.3                                  # FAIL of R4 >= 0.3 at every k >= 16
    assert round(a["corner_R4_mm"], 3) == _r4(ra)                  # the check reads the same value


def test_corner_points_identical_to_all_pairs():
    """The searchsorted version of convex_corner_points returns exactly what the O(n^2) version returns, on the CAD
    polygons and on the candidate's exports at k = 1, 8 and the corner export, at several placements."""
    raw = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))
    lc = load_snapshot().latch
    polys = [lc.nut_poly_rel, lc.sear_poly_rel, lc.trigger_poly_rel]
    for k, sd in ((1, 1), (8, 8), (S.CORNER_EXPORT_K, S.CORNER_EXPORT_K ** 2)):
        g = G.generate(raw["parameters"], facet_k=k, simplify_div=sd)["profiles_rel_B"]
        polys += [g["nut"], g["sear"], g["trigger"]] + g["sear_vs_nut"]
    for poly in polys:
        for ang in (0.0, 13.7, -41.2):
            q = S._place_b((-200.0, 10.0), poly, ang)
            a, b = S.convex_corner_points(q), S._convex_corner_points_all_pairs(q)
            assert a.shape == b.shape and (a == b).all()


def test_spec_whose_outlines_are_not_the_generators_is_not_refined(tmp_path):
    """A generator-backed spec whose committed outlines differ from the generator's k = 1 export is run on its own
    outlines (no silent substitution)."""
    d = _instance({}, tmp_path, 0.15)
    p = S.resolve_profile_spec_path(d.latch.profile_spec_file)
    raw = json.loads(p.read_text(encoding="utf-8"))
    raw["profiles_rel_B"]["sear"][0][0] += 0.01
    q = tmp_path / "edited.json"
    q.write_text(json.dumps(raw))
    got, info = S._spec_geometry(str(q), 16, 256)
    assert info["facet_k"] == 1 and got["profiles_rel_B"] == raw["profiles_rel_B"]
    got, info = S._spec_geometry(str(p), 16, 256)
    assert info["facet_k"] == 16 and info["simplify_div"] == 256
    assert len(got["profiles_rel_B"]["trigger"]) > len(raw["profiles_rel_B"]["trigger"])
    assert got["pivots_B"] == raw["pivots_B"]


def test_oversize_nut_body_keeps_the_exact_catch_face(tmp_path):
    """Nut 7075 milled oversize and the insert seated deep: the resolver keeps the catch face and its edge break
    (or the polygon contact if they are not the surface), never features that are not on the outline."""
    for dev in ({"tol_offset_mm": {"nut": 0.02, "sear": 0.0, "trigger": 0.0}, "tol_ns_face_mm": -0.08},
                {"tol_offset_mm": {"nut": -0.02, "sear": 0.0, "trigger": 0.0}, "tol_ns_face_mm": 0.08}):
        d = _instance(dev, tmp_path, 0.15)
        ex = S._resolve_ns_exact(d)
        assert ex is not None
        assert [c["name"] for c in ex["chain"]][:2] == ["catch_face", "catch_edge_break"]
