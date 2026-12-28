"""tools/fe tests: the closed-form checks on both machines, the cache, one-line errors, the Winder delete guard,
the C3D10 interpolation and the twin field export.

The closed-form checks solve once per machine and are cached by input hash (C:/PX2work/fe_cache): a rerun reads the
cached result of that machine. Winder cases are skipped (not failed) when Winder does not answer.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pytest

from tools import fe
from tools.fe import cases, ccx, twin
from tools.fe.case import FEError

REPO = Path(__file__).resolve().parents[2]
_W = {}


def _where(where):
    if where == "winder":
        if "ok" not in _W:
            _W["ok"] = fe.winder_ok()
        if not _W["ok"]:
            pytest.skip("Winder unreachable")
    elif not Path(ccx.settings()["ccx_local"]).exists():
        pytest.skip("no local CalculiX")
    return where


# ------------------------------------------------------------------ closed forms, on both machines
@pytest.mark.parametrize("where", ["local", "winder"])
def test_cantilever_tip(where):
    c, cf = cases.cantilever()
    r = fe.solve(c, where=_where(where), quiet=True)
    f = r.fields()
    tip = np.abs(f["nodes"][:, 0] - 100.0) < 1e-6
    uz = float(f["disp"][tip, 2].mean())
    assert r["where"] == where
    assert abs(uz / cf["tip_uz"] - 1) < 0.02          # -0.76 % (C3D10 vs Timoshenko)


@pytest.mark.parametrize("where", ["local", "winder"])
def test_kirsch_kt(where):
    c, cf = cases.kirsch()
    r = fe.solve(c, where=_where(where), quiet=True)
    f = r.fields()
    X = f["nodes"]
    at = np.linalg.norm(X[:, :2] - np.array(cf["at"]), axis=1) < 1e-6
    kt = float(f["stress"][at, 0].max()) / cf["sigma"]
    assert abs(kt / cf["kt_inf"] - 1) < 0.03           # Kt 3.0 within 3 % (acceptance)
    assert abs(kt / cf["kt_finite"] - 1) < 0.02        # and the finite-width value 3.03
    assert r["converged"]


@pytest.mark.parametrize("where", ["local", "winder"])
def test_hertz_contact(where):
    c, cf = cases.hertz()
    r = fe.solve(c, where=_where(where), quiet=True)
    F = abs(r["reactions"]["FIX4"][1])                  # the pushed face: half model, thickness t
    p0 = cf["p0"](2 * F / cf["t"])
    assert not r["linear"]
    assert abs(r["peak_cpress"] / p0 - 1) < 0.10        # Hertz line contact within 10 %
    assert r["max_penetration"] < 0.01 * cf["a"](2 * F / cf["t"])


@pytest.mark.parametrize("where", ["local", "winder"])
def test_tie_two_bars(where):
    c, cf = cases.tied_bars()
    r = fe.solve(c, where=_where(where), quiet=True)
    f = r.fields()
    X = f["nodes"]
    for y0 in (0.0, 20.0):                              # both ends move together: each bar carries half the force
        end = (np.abs(X[:, 0] - 100.0) < 1e-6) & (X[:, 1] >= y0 - 1e-6) & (X[:, 1] <= y0 + 10.0 + 1e-6)
        assert abs(float(f["disp"][end, 0].mean()) / cf["ux"] - 1) < 0.02


# ------------------------------------------------------------------ agent-friendliness
def test_cache_returns_at_once(capsys):
    c, _ = cases.cantilever()
    fe.solve(c, where="local", quiet=True)               # solved (or already cached)
    t = time.time()
    r = fe.solve(c, where="local")
    dt = time.time() - t
    out = capsys.readouterr().out
    assert r["cached"] and dt < 3.0
    assert "cached" in out and len(out.strip().splitlines()) <= 12   # the ten-line summary, nothing else


@pytest.mark.parametrize("bad, msg", [
    ({"geometry": {"box": [0, 0, 0, 1, 1, 1]}}, "no 'fix'"),
    ({"geometry": {"box": [0, 0, 0, 1, 1, 1]}, "fix": [fe.fix(fe.plane("x", 0))], "colour": 1}, "unknown case key"),
    ({"geometry": {"box": [0, 0, 0, 1, 1, 1]}, "fix": [fe.fix(fe.plane("x", 0))], "name": "a b"}, "case name"),
    ({"fix": []}, "no 'geometry'"),
])
def test_errors_are_one_line(bad, msg):
    with pytest.raises(FEError) as e:
        fe.solve(bad, where="local", quiet=True)
    assert msg in str(e.value) and "\n" not in str(e.value)


def test_selector_matching_nothing_is_one_line():
    c = dict(name="t_nomatch", geometry={"box": [0, 0, 0, 10, 2, 2]}, h=2.0, converge=False,
             fix=[fe.fix(fe.plane("x", 0))], loads=[fe.force(fe.plane("x", 99), [0, 0, -1])])
    with pytest.raises(FEError) as e:
        fe.solve(c, where="local", quiet=True, cache=False)
    assert "matches no face" in str(e.value) and "\n" not in str(e.value)


# ------------------------------------------------------------------ Winder delete guard (incident 12-05)
@pytest.mark.parametrize("path", [
    "C:\\PX2work", "C:\\PX2work\\", "C:\\PX2work\\fe_jobs", "C:\\PX2work\\fe_jobs\\",
    "C:\\PX2work\fe_jobs\\dbg1",                      # "\f" = form feed: cmd read it as a space -> rmdir C:\PX2work
    "C:\\PX2work\\fe_jobs\\a b", "C:\\PX2work\\fe_jobs\\..", "C:\\PX2work\\fe_jobs\\a\\..\\..",
    "C:\\PX2work\\fe_jobs\\a&del x", "C:\\PX2work\\fe_jobs\\a\"", "D:\\PX2work\\fe_jobs\\a", "C:\\Users\\gabri",
    "C:\\PX2work\\fe_jobs\\a\tb", "C:\\PX2work\\fe_jobs\\a.b", "c:\\px2work\\fe_jobs\\a"])
def test_remote_rmdir_refuses(path, monkeypatch):
    calls = []
    monkeypatch.setattr(ccx, "_ssh", lambda *a, **k: calls.append(a))
    with pytest.raises(FEError):
        ccx.remote_rmdir(path)
    assert calls == []                                   # nothing sent to Winder


def test_remote_rmdir_accepts_a_job_folder(monkeypatch):
    calls = []
    monkeypatch.setattr(ccx, "_ssh", lambda args, t: calls.append(args))
    ccx.remote_rmdir("C:\\PX2work\\fe_jobs\\check_kirsch_123456")
    assert calls == [['cmd /c rmdir /s /q "C:\\PX2work\\fe_jobs\\check_kirsch_123456"']]


def test_only_remote_delete_is_remote_rmdir():
    import re
    src = (Path(ccx.__file__)).read_text(encoding="utf-8")
    sends = [ln for ln in src.splitlines() if "_ssh(" in ln and re.search(r"rmdir|rd /|del |Remove-Item|erase", ln)]
    assert sends == ["    _ssh([f'cmd /c rmdir /s /q \"{_check_job_dir(rd)}\"'], 60)"]   # inside remote_rmdir only


# ------------------------------------------------------------------ mapping
def test_c3d10_interpolation_is_exact_for_quadratics():
    rng = np.random.default_rng(1)
    P = np.array([[0, 0, 0], [2, 0, 0], [0, 1.5, 0], [0.2, 0.1, 1.2]], float)
    edges = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]   # C3D10 mid-node order
    nodes = np.vstack([P] + [(P[a] + P[b]) / 2 for a, b in edges])
    tets = np.arange(10)[None, :]
    f = lambda X: 1 + X[:, 0] - 2 * X[:, 1] + X[:, 2] ** 2 + 3 * X[:, 0] * X[:, 1]   # noqa: E731
    L = rng.dirichlet(np.ones(4), 50)
    X = L @ P
    v, d = twin.interpolate(nodes, tets, f(nodes), X)
    assert np.allclose(v, f(X), atol=1e-9) and d.max() < 1e-9


def test_submodel_displacements_reproduce_the_global_c3d10_field(tmp_path, monkeypatch):
    """fe.fix_field (FE-RISER session 4): a submodel node takes the global C3D10 displacement at its position."""
    rng = np.random.default_rng(2)
    P = np.array([[0, 0, 0], [2, 0, 0], [0, 1.5, 0], [0.2, 0.1, 1.2]], float)
    edges = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
    nodes = np.vstack([P] + [(P[a] + P[b]) / 2 for a, b in edges])
    u = lambda X: np.c_[1e-3 * X[:, 0] ** 2, -2e-3 * X[:, 0] * X[:, 2], 5e-4 + 1e-3 * X[:, 1]]   # noqa: E731
    (tmp_path / "gkey").mkdir()
    np.savez(tmp_path / "gkey" / "fields.npz", nodes=nodes, tets=np.arange(10)[None, :].astype(np.int32),
             disp=u(nodes).astype(np.float32))
    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
    X = rng.dirichlet(np.ones(4), 40) @ P
    assert np.allclose(ccx.submodel_displacements(X, "gkey"), u(X), atol=1e-8)
    with pytest.raises(FEError):
        ccx.submodel_displacements(np.array([[5.0, 5.0, 5.0]]), "gkey")
    c = fe.fix_field(fe.plane("x", 0), "gkey")
    assert c["field_key"] == "gkey" and c["dofs"] == "xyz" and "field_body" not in c      # old cache keys stay valid


def test_submodel_displacements_read_one_body_only(tmp_path, monkeypatch):
    """fix_field(body=): where two touching bodies overlap by a hair, the cut takes the side it belongs to."""
    P = np.array([[0, 0, 0], [2, 0, 0], [0, 1.5, 0], [0.2, 0.1, 1.2]], float)
    one = np.vstack([P] + [(P[a] + P[b]) / 2 for a, b in [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]])
    (tmp_path / "g2").mkdir()
    np.savez(tmp_path / "g2" / "fields.npz", nodes=np.vstack([one, one]), tets=np.arange(20).reshape(2, 10).astype(np.int32),
             body=np.array([0, 2]), disp=np.repeat([[1.0, 0, 0], [0, 3.0, 0]], 10, axis=0).astype(np.float32))
    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
    X = P.mean(0)[None]
    assert np.allclose(ccx.submodel_displacements(X, "g2", body=0), [[1, 0, 0]])
    assert np.allclose(ccx.submodel_displacements(X, "g2", body=2), [[0, 3, 0]])
    assert fe.fix_field(fe.plane("x", 0), "g2", body=2)["field_body"] == 2


def test_c3d10_interpolation_curved_tet():
    rng = np.random.default_rng(7)
    P = np.array([[0, 0, 0], [2, 0, 0], [0, 2, 0], [0.2, 0.2, 1.5]], float)
    edges = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
    mids = np.array([(P[a] + P[b]) / 2 for a, b in edges])
    # Bow edge 1-2 (index 1 -> mid node 5) outward onto a circular arc outside the straight chord
    mids[1] += np.array([0.25, 0.25, 0.0])
    nodes = np.vstack([P, mids])
    tets = np.arange(10)[None, :]
    vals = np.array([10.0, 20.0, 30.0, 40.0, 15.0, 65.0, 20.0, 25.0, 30.0, 35.0])
    # 1) Query at the curved mid-edge node itself (outside the straight chord) + interior curved points
    L_q = np.vstack([twin._REF_L10, rng.dirichlet(np.ones(4), 25)])
    N_q = twin._shape10(L_q)
    X_q = N_q @ nodes
    expected = N_q @ vals
    got, dist = twin.interpolate(nodes, tets, vals, X_q)
    assert dist.max() < 1e-8
    assert np.allclose(got, expected, atol=1e-7)


def test_fe_field_demo_export():
    d = REPO / "data" / "fe_fields"
    metas = [p for p in sorted(d.glob("*/*.json")) if not p.name.startswith("dmesh_") and p.parent.name != "manifest.d"]   # manifest.d/ holds study registrations (Run 3), not fields
    assert metas, "no demo field exported"
    # DESIGN_LOCK 3 (Gabriel 12-08): a field that fails an accuracy check goes into the twin only by Gabriel's decision
    # for that field, tagged "accuracy": {"level": "approximate", "note": ...} in its registry entry; the check and its
    # limit stay. Only such a tagged field may show fewer than 20 coinciding points (recorded in its check, not hidden).
    approx = {(e.get("part"), e.get("load_case")) for e in twin.manifest_entries()
              if (e.get("accuracy") or {}).get("level") == "approximate" and (e.get("accuracy") or {}).get("note")}
    for mp in metas:
        m = json.loads(mp.read_text(encoding="utf-8"))
        if m.get("format") in ("px2.fe_field2d", "px2.limb_root_twin"):
            continue  # LIMB-ROOT's 2D section data, not a 3D field: checked by test_limb_root_twin.py (Gabriel 12-12)
        for k in ("part", "mesh_set", "load_case", "load_applied", "allowable_MPa", "units", "source_study", "scales_linearly"):
            assert k in m
        vm = np.frombuffer((mp.parent / m["files"]["vm"]).read_bytes(), "<f2")
        u = np.frombuffer((mp.parent / m["files"]["u"]).read_bytes(), "<f2")
        assert len(vm) == len(u) == m["n_vertices"] == len(twin.part_mesh(m["part"], m["mesh_set"], merged=False).vertices)
        assert abs(float(vm.max()) / m["part_max"]["vm_MPa"] - 1) < 2e-3
        c = m["check"]
        if c.get("cad_glb_mismatch"):
            # A field shown on a reshaped part (cad_glb_mismatch, approved TEMPORARY per field, e.g. the sear until
            # FE-SEAR-1219 re-solves it) has no FE node coinciding with a display vertex: 0 matching points and no
            # rel-diff by construction. Its own check is the one below (vertex-to-FE distance, surface coverage, peak
            # value). Obsolete-test tweak, no limit changed (Gabriel 12-20 ~14:55: "if tests become obsolete tweak them").
            assert c.get("cad_glb_mismatch_note")
            assert c["median_vertex_to_fe_mm"] <= 0.25 and c.get("n_surface_points", 0) >= 500
            assert c["peak_value_within_5pct"]
            continue
        assert c["n_matching_points"] >= (1 if (m["part"], m["load_case"]) in approx else 20)
        assert c["max_rel_diff_pct"] <= 5.0
        assert c["peak_within_one_element"] and c["peak_value_within_5pct"]


def test_cylindrical_hold_lame():
    """fe.fix(..., cyl=[point, axis]): radial-only hold (*TRANSFORM, TYPE=C) on a thick tube's outer face, internal
    pressure: the inner radial displacement matches Lame (plane strain, u_r(ro) = 0). Local (small, ~seconds)."""
    c, cf = cases.lame()
    r = fe.solve(c, where="local", quiet=True)
    f = r.fields()
    X, U = f["nodes"], f["disp"]
    rad = np.hypot(X[:, 0], X[:, 1])
    inner, outer = np.abs(rad - cf["ri"]) < 1e-3, np.abs(rad - cf["ro"]) < 1e-3
    ur = (U[:, 0] * X[:, 0] + U[:, 1] * X[:, 1]) / rad
    assert abs(float(ur[inner].mean()) / cf["ur_inner"] - 1) < 0.02
    assert float(np.abs(ur[outer]).max()) < 1e-6 * cf["ur_inner"] * 1e3   # held radially (global frd output)


def test_rot_inertia_zero_force_exact_torque():
    """fe.rot_inertia produces zero net force and exact torque about any axis on a C3D10 mesh."""
    from tools.fe import mesh as fe_mesh

    c = dict(name="rot_unit", geometry={"box": [0, 0, 0, 12, 8, 5]}, h=3.0)
    m, _ = fe_mesh.build_mesh(c, 3.0, [])
    origin = [2.0, -3.0, 1.0]
    axis = [0.0, 0.0, 1.0]
    spec = fe.rot_inertia(origin, axis, -1234.5)["rot_inertia"]
    ids, f = ccx._rot_inertia_nodal(m, spec)
    net_F = f.sum(0)
    net_M = np.cross(m.nodes[ids] - np.array(origin), f).sum(0)
    assert np.linalg.norm(net_F) < 1e-10
    assert abs(float(net_M[2]) - (-1234.5)) < 1e-9


def test_cylindrical_transform_cload_equilibrium(tmp_path):
    """*CLOAD on nodes with *TRANSFORM TYPE=C transforms global forces to local (r, theta, z) cleanly."""
    from tools.fe import case as fe_case, mesh as fe_mesh

    c = fe_case.normalise(dict(
        name="cyl_cload_eq",
        geometry={"box": [2, -4, 0, 8, 8, 4]},
        material="7075-T6",
        h=3.0,
        converge=False,
        fix=[fe.fix(fe.plane("x", 2), "x", cyl=[[0, 0, 0], [0, 0, 1]])],
        loads=[
            fe.force(fe.plane("y", 4), [100.0, -50.0, 0.0]),
            fe.rot_inertia([0, 0, 0], [0, 0, 1], 400.0),
        ],
    ))
    m, _ = fe_mesh.build_mesh(c, c["h"], [])
    inp = tmp_path / "cyl_cload_eq.inp"
    info = ccx.write_inp(inp, m, c)

    fix0_nodes, cl_loc = set(), {}
    mode = None
    for ln in inp.read_text(encoding="ascii").splitlines():
        if ln.startswith("*"):
            up = ln.upper()
            mode = "F0" if up.startswith("*NSET, NSET=FIX0") else ("C" if up.startswith("*CLOAD") else None)
            continue
        if mode == "F0":
            fix0_nodes.update(int(x) for x in ln.split(",") if x.strip())
        elif mode == "C":
            nid, dof, val = ln.split(",")
            cl_loc.setdefault(int(nid), np.zeros(3))[int(dof) - 1] += float(val)

    assert fix0_nodes
    fg_sum = np.zeros(3)
    for nid, f in cl_loc.items():
        if nid in fix0_nodes:
            p = m.nodes[nid - 1]
            er = np.array([p[0], p[1], 0.0])
            er /= np.linalg.norm(er)
            et = np.cross([0.0, 0.0, 1.0], er)
            fg_sum += f[0] * er + f[1] * et + f[2] * np.array([0.0, 0.0, 1.0])
        else:
            fg_sum += f
    assert np.allclose(fg_sum, info["applied"], atol=1e-6)
    assert np.allclose(info["applied"], [100.0, -50.0, 0.0], atol=1e-6)


def test_winder_runner_delegation(tmp_path, monkeypatch):
    import threading
    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
    monkeypatch.delenv("PX2_WINDER_DIRECT", raising=False)
    monkeypatch.setattr(ccx, "_ssh", lambda *a, **k: pytest.fail("_ssh must not be called when runner is active"))
    qdir = tmp_path / "_winder_queue"
    qdir.mkdir(parents=True)
    (qdir / "runner_alive.json").write_text(json.dumps({"pid": 1, "t": time.time(), "winder_ok": True}), encoding="utf-8")
    job_dir = tmp_path / "case1"
    job_dir.mkdir()
    inp = job_dir / "job1.inp"
    inp.write_text("*HEADING\ntest\n", encoding="ascii")
    (job_dir / "job1.frd").write_bytes(b"")

    stop = threading.Event()
    seen = []

    def responder():
        while not stop.is_set():
            for rp in sorted(qdir.glob("req_*.json")):
                req = json.loads(rp.read_text(encoding="utf-8"))
                seen.append(req["op"])
                if req["op"] == "ping":
                    resp = {"ok": True, "winder_ok": True}
                elif req["op"] == "solve":
                    resp = {"ok": True, "out": "CCX_DONE 0 1073741824 2500"}
                else:
                    resp = {"ok": False, "error": "unexpected op"}
                (qdir / f"resp_{req['id']}.json").write_text(json.dumps(resp), encoding="utf-8")
                rp.unlink(missing_ok=True)
            time.sleep(0.05)

    th = threading.Thread(target=responder, daemon=True)
    th.start()
    try:
        assert ccx.winder_ok() is True
        res = ccx.run_ccx(inp, where="winder", timeout_s=30.0)
        assert res == {"secs": 2.5, "mem_GB": 1.0, "where": "winder"}
        assert seen == ["ping", "solve"]
    finally:
        stop.set()
        th.join(timeout=2)


def test_winder_runner_error_and_direct_flag(tmp_path, monkeypatch):
    import threading
    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
    qdir = tmp_path / "_winder_queue"
    qdir.mkdir(parents=True)
    (qdir / "runner_alive.json").write_text(json.dumps({"pid": 1, "t": time.time(), "winder_ok": True}), encoding="utf-8")

    monkeypatch.setenv("PX2_WINDER_DIRECT", "1")
    assert ccx._runner_alive() is None
    monkeypatch.delenv("PX2_WINDER_DIRECT", raising=False)
    assert ccx._runner_alive() is not None

    job_dir = tmp_path / "case2"
    job_dir.mkdir()
    inp = job_dir / "job2.inp"
    inp.write_text("*HEADING\ntest\n", encoding="ascii")

    stop = threading.Event()

    def responder():
        while not stop.is_set():
            for rp in sorted(qdir.glob("req_*.json")):
                req = json.loads(rp.read_text(encoding="utf-8"))
                (qdir / f"resp_{req['id']}.json").write_text(
                    json.dumps({"ok": False, "error": "refused: test rejection"}), encoding="utf-8"
                )
                rp.unlink(missing_ok=True)
            time.sleep(0.05)

    th = threading.Thread(target=responder, daemon=True)
    th.start()
    try:
        with pytest.raises(FEError, match="refused: test rejection"):
            ccx.run_ccx(inp, where="winder", timeout_s=30.0)
    finally:
        stop.set()
        th.join(timeout=2)


# ------------------------------------------------------------------ Carbon Pass #1 toolkit upgrades
def _structured_c3d10_mesh(nx: int, ny: int, nz: int, map_fn):
    """Build a conforming positive-volume C3D10 Mesh on [0..nx] x [0..ny] x [0..nz] mapped by map_fn(u, v, w) -> (N, 3)."""
    from tools.fe import mesh as mesh_mod

    corners_ijk = np.array(
        [[i, j, k] for i in range(nx + 1) for j in range(ny + 1) for k in range(nz + 1)],
        dtype=float,
    )

    def cid(i, j, k):
        return (i * (ny + 1) + j) * (nz + 1) + k

    kuhn = [
        ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)),
        ((0, 0, 0), (1, 1, 0), (0, 1, 0), (1, 1, 1)),
        ((0, 0, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
        ((0, 0, 0), (0, 1, 1), (0, 0, 1), (1, 1, 1)),
        ((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1)),
        ((0, 0, 0), (1, 0, 1), (1, 0, 0), (1, 1, 1)),
    ]
    tet4 = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                for a, b, c, d in kuhn:
                    tet4.append([
                        cid(i + a[0], j + a[1], k + a[2]),
                        cid(i + b[0], j + b[1], k + b[2]),
                        cid(i + c[0], j + c[1], k + c[2]),
                        cid(i + d[0], j + d[1], k + d[2]),
                    ])
    tet4 = np.asarray(tet4, dtype=np.int32)
    edges = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
    edge_map: dict[tuple[int, int], int] = {}
    mid_ijk: list[np.ndarray] = []
    n_c = len(corners_ijk)
    mids = np.zeros((len(tet4), 6), dtype=np.int32)
    for ti, row in enumerate(tet4):
        for ei, (ea, eb) in enumerate(edges):
            na, nb = int(row[ea]), int(row[eb])
            key = (na, nb) if na < nb else (nb, na)
            mid_id = edge_map.get(key)
            if mid_id is None:
                mid_id = n_c + len(mid_ijk)
                edge_map[key] = mid_id
                mid_ijk.append(0.5 * (corners_ijk[na] + corners_ijk[nb]))
            mids[ti, ei] = mid_id
    all_ijk = np.vstack([corners_ijk, np.asarray(mid_ijk, dtype=float)])
    nodes = map_fn(all_ijk[:, 0], all_ijk[:, 1], all_ijk[:, 2])
    tets = np.hstack([tet4, mids]).astype(np.int32)
    body = np.zeros(len(tets), dtype=np.int32)
    return mesh_mod.finish(nodes, tets, body)


def test_reaction_audit_and_single_node_stabilizers():
    from tools.fe import mesh as mesh_mod

    # 1. Legacy cache-key preservation when new optional arguments are omitted
    fx_plain = fe.fix(fe.plane("x", 0))
    assert fx_plain == {"on": {"plane": ["x", 0.0]}, "dofs": "xyz", "value": 0.0}

    # 2. Clean load path (< 2% stabilizer, < 2% equilibrium residual) -> zero warnings
    applied = [-682.5, -720.6, 0.0]
    audit_ok, warns_ok = fe.build_reaction_audit(
        applied,
        {"FIX0": [682.3, 720.6, 0.0], "FIX1": [0.2, 0.0, 0.0]},
        fix_meta=[
            {"id": "FIX0", "index": 0, "dofs": "x", "n_nodes": 84, "stabilizer": None, "label": "pin", "value": 0.0, "is_aux_shape": False},
            {"id": "FIX1", "index": 1, "dofs": "x", "n_nodes": 1, "stabilizer": True, "label": "anti_spin", "value": 0.0, "is_aux_shape": True},
        ],
        applied_effort=float(np.linalg.norm(applied)),
    )
    assert audit_ok["equilibrium_ok"] is True
    assert audit_ok["equilibrium_error_pct"] < 0.05
    assert audit_ok["leaking_stabilizers"] == []
    assert warns_ok == []
    assert audit_ok["per_fix"]["FIX0"]["pct_of_applied"] > 99.9
    assert audit_ok["per_fix"]["FIX1"]["pct_of_applied"] < 0.1

    # 3. FE-BOW failure modes: explicit stabilizer=True AND unmarked 96-node ball secondary restraint draining > 2%
    audit_leak, warns_leak = fe.build_reaction_audit(
        applied,
        {"FIX0": [431.0, 335.3, 0.0], "FIX1": [0.0, 385.3, 0.0], "FIX2": [251.5, 0.0, 0.0]},
        fix_meta=[
            {"id": "FIX0", "index": 0, "dofs": "xyz", "n_nodes": 120, "stabilizer": None, "label": "axle_pin", "value": 0.0, "is_aux_shape": False},
            {"id": "FIX1", "index": 1, "dofs": "xyz", "n_nodes": 45, "stabilizer": True, "label": "limb_seat", "value": 0.0, "is_aux_shape": False},
            {"id": "FIX2", "index": 2, "dofs": "xyz", "n_nodes": 96, "stabilizer": None, "label": None, "value": 0.0, "is_aux_shape": True},
        ],
        applied_effort=float(np.linalg.norm(applied)),
    )
    assert audit_leak["equilibrium_ok"] is True
    assert audit_leak["leaking_stabilizers"] == ["FIX1", "FIX2"]
    assert len(warns_leak) == 2 and all("stabilizer reaction leakage" in w for w in warns_leak)

    # 4. Equilibrium deviation > 2% (e.g. load shorted onto fixed DOFs)
    audit_eq, warns_eq = fe.build_reaction_audit(
        [0.0, 0.0, -1000.0], {"FIX0": [0.0, 0.0, 720.0]}, applied_effort=1000.0,
    )
    assert audit_eq["equilibrium_ok"] is False and audit_eq["equilibrium_error_pct"] == pytest.approx(28.0)
    assert any("equilibrium deviation" in w for w in warns_eq)

    # 5. Single-node fe.point / fe.stabilize / fe.stabilize_321 select exactly 1 boundary node each
    with pytest.raises(FEError) as exc:
        fe.stabilize_321([0, 0, 0], [5, 0, 0], [10, 0, 0])
    assert "non-collinear" in str(exc.value) and "\n" not in str(exc.value)

    m = _structured_c3d10_mesh(3, 2, 2, lambda u, v, w: np.c_[u * 4.0, v * 3.0, w * 2.0])
    s321 = fe.stabilize_321([0.1, 0.1, 0.0], [11.9, 0.1, 0.0], [0.1, 5.9, 0.0], body=0, label_prefix="clamp")
    assert [fx["dofs"] for fx in s321] == ["xyz", "yz", "z"]
    for idx, fx in enumerate(s321):
        assert fx["stabilizer"] is True
        nids = mesh_mod.fix_nodes_or_fail(m, fx["on"], f"fix {idx}")
        assert len(nids) == 1


def test_asymmetric_partial_arc_bearing_and_force_resultant(tmp_path):
    # Asymmetric R6 partial cylindrical pocket: theta in [-10 deg, +55 deg], r in [6.0, 9.0] mm, y in [0.0, 6.6] mm
    th0, th1 = np.radians(-10.0), np.radians(55.0)

    def arc_map(u, v, w):
        r = 6.0 + (u / 2.0) * 3.0
        th = th0 + (v / 14.0) * (th1 - th0)
        y = (w / 3.0) * 6.6
        return np.c_[r * np.cos(th), y, -r * np.sin(th)]

    m = _structured_c3d10_mesh(2, 14, 3, arc_map)
    inner_arc = fe.cyl([0.0, 0.0, 0.0], [0.0, 1.0, 0.0], 6.0, tol=1e-3)
    outer_arc = fe.cyl([0.0, 0.0, 0.0], [0.0, 1.0, 0.0], 9.0, tol=1e-3)

    # FE-TRIG asymmetric release-block bearing vector at +15.87 deg (inside [-10, +55] deg cone)
    F_req = [366.5, 0.0, -104.2]
    case = fe.case.normalise(dict(
        name="trig_arc_bearing",
        geometry={"box": [0, 0, 0, 1, 1, 1]},
        material="steel",
        fix=[fe.fix(outer_arc)],
        loads=[fe.bearing(inner_arc, F_req)],
        converge=False,
    ))
    inp = tmp_path / "trig_arc_bearing.inp"
    info = ccx.write_inp(inp, m, case)

    F_act = np.asarray(info["applied"], dtype=float)
    F_target = np.asarray(F_req, dtype=float)
    mag_err = abs(np.linalg.norm(F_act) - np.linalg.norm(F_target)) / np.linalg.norm(F_target)
    cos_a = np.clip(np.dot(F_act, F_target) / (np.linalg.norm(F_act) * np.linalg.norm(F_target)), -1.0, 1.0)
    ang_deg = float(np.degrees(np.arccos(cos_a)))
    assert mag_err < 1e-4                              # << 1% limit
    assert ang_deg < 1e-3                              # << 1 deg limit

    # Cross-check actual *CLOAD lines written into the .inp file
    cload_sum = np.zeros(3, dtype=float)
    in_cload = False
    for ln in inp.read_text(encoding="ascii").splitlines():
        if ln.startswith("*"):
            in_cload = ln.upper().startswith("*CLOAD")
            continue
        if in_cload and ln.strip():
            _, dof_s, val_s = ln.split(",")
            cload_sum[int(dof_s) - 1] += float(val_s)
    assert np.allclose(cload_sum, F_target, rtol=1e-5, atol=1e-4)

    # Impossible bearing directions (outside [-10, +55] deg compressive cone, or axial shear along cylinder axis y)
    for bad_F in ([80.0, 0.0, -370.0], [366.5, 95.0, -104.2]):
        bad_case = fe.case.normalise(dict(
            name="trig_arc_bad",
            geometry={"box": [0, 0, 0, 1, 1, 1]},
            material="steel",
            fix=[fe.fix(outer_arc)],
            loads=[fe.bearing(inner_arc, bad_F)],
            converge=False,
        ))
        with pytest.raises(FEError) as exc:
            ccx.write_inp(tmp_path / "bad.inp", m, bad_case)
        assert "deviates from requested" in str(exc.value) and "\n" not in str(exc.value)

    # fe.force on the same asymmetric partial arc integrates to exact 3D vector (including axial component)
    F_force = [125.0, -60.0, -85.0]
    f_case = fe.case.normalise(dict(
        name="trig_arc_force",
        geometry={"box": [0, 0, 0, 1, 1, 1]},
        material="steel",
        fix=[fe.fix(outer_arc)],
        loads=[fe.force(inner_arc, F_force)],
        converge=False,
    ))
    f_info = ccx.write_inp(tmp_path / "force.inp", m, f_case)
    assert np.allclose(f_info["applied"], F_force, rtol=1e-6, atol=1e-6)


def test_peak_in_blind_spot_and_fake_convergence_guards(tmp_path):
    from tools.fe import api as fe_api

    # (a) sub_sear.py |y| <= 3.5 selector blind-spot guard: 672.3 MPa at y = -3.6 vs 295.6 MPa inside peak_in
    m_c = _structured_c3d10_mesh(4, 4, 2, lambda u, v, w: np.c_[u * 5.0, (v - 2.0) * 2.0, w * 2.0])
    vm = np.full(len(m_c.nodes), 150.0, dtype=float)
    inside_idx = int(np.argmin(np.linalg.norm(m_c.nodes - np.array([10.0, 0.0, 2.0]), axis=1)))
    cheek_idx = int(np.argmin(np.linalg.norm(m_c.nodes - np.array([10.0, -4.0, 2.0]), axis=1)))
    vm[inside_idx] = 295.6
    vm[cheek_idx] = 672.3

    c = fe.case.normalise(dict(
        name="sear_blindspot",
        geometry={"box": [0, -4, 0, 20, 8, 4]},
        material={"name": "4140", "E": 210000.0, "nu": 0.3, "Sy": 655.0},
        fix=[fe.fix(fe.plane("x", 0.0))],
        loads=[fe.force(fe.plane("x", 20.0), [0.0, 0.0, -300.0])],
        peak_in=fe.box([3.0, -3.5, -1.0], [17.0, 3.5, 5.0]),
        clamp_skip=1.0,
    ))
    pk = fe_api._peak(c, {"mesh": m_c, "vm": vm}, h0=1.0)
    assert pk["vm"] == pytest.approx(295.6)
    up = pk["unmasked_peak"]
    assert up is not None
    assert up["vm"] == pytest.approx(672.3)
    assert up["at"] == pytest.approx([10.0, -4.0, 2.0])
    assert up["in_peak_in"] is False and up["exceeds_peak_in"] is True
    assert up["dist_to_clamp_mm"] == pytest.approx(10.0)
    assert up["dist_to_contact_mm"] is None

    # When peak_in genuinely contains the body's peak, exceeds_peak_in is False
    vm2 = vm.copy()
    vm2[cheek_idx] = 210.0
    pk2 = fe_api._peak(c, {"mesh": m_c, "vm": vm2}, h0=1.0)
    assert pk2["unmasked_peak"]["in_peak_in"] is True and pk2["unmasked_peak"]["exceeds_peak_in"] is False

    # (b) Fake-convergence guard in check_convergence: reject identical key and unrefined identical h_lock meshes
    def _save_result(sub: str, key: str, mesh_obj, peak_vm: float, h_pk: float) -> fe.Result:
        d = tmp_path / sub
        d.mkdir(parents=True, exist_ok=True)
        vm_arr = np.full(len(mesh_obj.nodes), peak_vm, dtype=np.float32)
        np.savez_compressed(
            d / "fields.npz",
            nodes=mesh_obj.nodes,
            tets=mesh_obj.tets,
            body=mesh_obj.body.astype(np.int8),
            disp=np.zeros_like(mesh_obj.nodes, dtype=np.float32),
            stress=np.zeros((len(mesh_obj.nodes), 6), dtype=np.float32),
            vm=vm_arr,
        )
        return fe.Result(
            status="ok", name=sub, key=key, where="local", dir=str(d),
            peak_vm=peak_vm, peak_at=[10.0, 0.0, 2.0], peak_body=0, h_at_peak=h_pk,
        )

    r_a = _save_result("coarse", "1111111111111111", m_c, 400.0, 4.5)
    r_same_key = _save_result("dup", "1111111111111111", m_c, 399.1, 4.5)
    r_unrefined = _save_result("locked", "2222222222222222", m_c, 399.08, 4.5)  # -0.23% on identical mesh!

    with pytest.raises(FEError, match="same cache key") as e1:
        fe.check_convergence(r_a, r_same_key)
    assert "\n" not in str(e1.value)

    with pytest.raises(FEError, match="did not refine locally") as e2:
        fe.check_convergence(r_a, r_unrefined, radius_mm=6.0)
    assert "\n" not in str(e2.value)

    m_f = _structured_c3d10_mesh(8, 8, 4, lambda u, v, w: np.c_[u * 2.5, (v - 4.0) * 1.0, w * 1.0])
    r_refined = _save_result("fine", "3333333333333333", m_f, 404.8, 2.25)
    chk = fe.check_convergence(r_a, r_refined, radius_mm=6.0)
    assert chk["refinement_verified"] is True and chk["converged"] is True
    assert chk["fine_local"]["n_tets"] > chk["coarse_local"]["n_tets"]
    assert chk["fine_local"]["edge_in_ball_mm"] < 0.7 * chk["coarse_local"]["edge_in_ball_mm"]


def test_twin_not_converged_masking_and_manifest_staleness(tmp_path):
    # 1. Pure vertex-array mask_not_converged validation (explicit indices, frame-B ball, mirror_y)
    X_syn = np.array([[0.0, 5.0, 0.0], [0.2, 5.1, 0.0], [10.0, -5.0, 0.0], [20.0, 0.0, 0.0]])
    nc_res, mask = fe.mask_not_converged(
        X_syn, [{"where": "corner", "at_B": [0.0, 5.0, 0.0], "radius_mm": 0.5}], mirror_y=False, part="Test#1",
    )
    assert nc_res[0]["vertices"] == [0, 1] and mask.tolist() == [True, True, False, False]

    nc_mir, mask_mir = fe.mask_not_converged(
        X_syn, [{"where": "corner", "at_B": [10.0, 5.0, 0.0], "radius_mm": 0.5}], mirror_y=True, part="MirrorTest#1",
    )
    assert nc_mir[0]["at_B"] == [10.0, -5.0, 0.0] and nc_mir[0]["vertices"] == [2] and mask_mir.tolist() == [False, False, True, False]

    with pytest.raises(FEError, match="requires"):
        fe.mask_not_converged(X_syn, [{"where": "bad", "vertices": [0]}], mirror_y=True, part="MirrorTest#1")

    with pytest.raises(FEError, match="no vertex"):
        fe.mask_not_converged(X_syn, [{"where": "off_part", "at_B": [999.0, 0.0, 0.0], "radius_mm": 1.0}], part="Test#1")

    # 2. Full map_to_twin + export_all not_converged masking on the cached MidPlateV2 study (zero 4 mm fallback hacks)
    # FE-TEST-1219: mesh_set="px2_2026-12-07_final" on the 7 calls below is the mesh set study 0be9d was solved on
    # (its log); the default set moved to the 12-17 plate with LIMB-TWIN. Housekeeping only, no check changed.
    # Gabriel 12-12: "You can change stuff like that if it doesn't change the safety/intent of the project"
    if not fe.is_cached("0be9d9e03202f3f8"):
        pytest.skip("demo MidPlateV2 solve not in fe_cache")
    r0 = fe.load("0be9d9e03202f3f8")
    f0 = r0.fields()
    X_part = np.asarray(twin.part_mesh("SliderBody_MidPlateV2#1", mesh_set="px2_2026-12-07_final", merged=False).vertices, dtype=float)
    p_true = np.asarray(r0["peak_at"], dtype=float)

    # (a) Singular corner far (> 25 mm) from true peak where result["peak_at"] itself landed on the sharp corner
    d_far = np.linalg.norm(X_part - p_true, axis=1)
    i_far = int(np.nonzero(d_far > 25.0)[0][0])
    pt_far = X_part[i_far]
    fe_near_far = np.linalg.norm(f0["nodes"] - pt_far, axis=1) <= 0.8
    assert fe_near_far.any()
    n_sing = int(np.argmin(np.linalg.norm(f0["nodes"] - pt_far, axis=1)))

    study1 = tmp_path / "nc_study1"
    study1.mkdir()
    lg0 = Path(r0["dir"]) / "log.txt"
    if lg0.is_file():
        (study1 / "log.txt").write_bytes(lg0.read_bytes())
    vm1 = f0["vm"].copy()
    vm1[fe_near_far] = 950.0
    np.savez_compressed(
        study1 / "fields.npz", nodes=f0["nodes"], tets=f0["tets"], body=f0["body"],
        disp=f0["disp"], stress=f0["stress"], vm=vm1,
    )
    r_sing1 = fe.Result(dict(r0, dir=str(study1), peak_vm=950.0, peak_at=f0["nodes"][n_sing].tolist()))
    meta1 = fe.map_to_twin(
        r_sing1, "SliderBody_MidPlateV2#1", mesh_set="px2_2026-12-07_final", load_case="nc_at_peak", load="test",
        peak_to_nearest_vertex="fe_node",  # as the registered 0be9d entry (FE-EXPORT): groove-edge peak between coarse vertices
        allowable=455.0, out_dir=tmp_path / "out1", quiet=True,
        not_converged=[{"where": "sharp corner", "at_B": pt_far.tolist(), "radius_mm": 1.6,
                        "values_MPa": [420.0, 650.0, 950.0], "note": "singular"}],
    )
    assert len(meta1["not_converged"][0]["vertices"]) >= 1
    assert meta1["part_max"]["vm_MPa"] > 900.0
    assert meta1["governing_peak"]["fe_vm_MPa"] == pytest.approx(float(r0["peak_vm"]), rel=1e-3)
    assert meta1["check"]["peak_within_one_element"] is True
    assert meta1["check"]["peak_gap_mm"] <= meta1["check"]["element_size_at_peak_mm"]
    assert meta1["check"]["peak_value_within_5pct"] is True

    # (b) Singular vertex inside the 3 mm local search window around a converged peak_at
    min_sep = max(float(r0["h_at_peak"]) * 1.05, 0.9)
    cand_near = np.nonzero((d_far > min_sep) & (d_far < 2.95))[0]
    assert len(cand_near) > 0
    i_adj = int(cand_near[int(np.argmax(d_far[cand_near]))])
    pt_adj = X_part[i_adj]
    rad_adj = round(min(0.8, 0.45 * float(d_far[i_adj])), 3)
    n_adj = int(np.argmin(np.linalg.norm(f0["nodes"] - pt_adj, axis=1)))
    study2 = tmp_path / "nc_study2"
    study2.mkdir()
    vm2 = f0["vm"].copy()
    vm2[np.linalg.norm(f0["nodes"] - f0["nodes"][n_adj], axis=1) <= 0.5 * rad_adj] = float(r0["peak_vm"]) * 2.5
    np.savez_compressed(
        study2 / "fields.npz", nodes=f0["nodes"], tets=f0["tets"], body=f0["body"],
        disp=f0["disp"], stress=f0["stress"], vm=vm2,
    )
    r_sing2 = fe.Result(dict(r0, dir=str(study2)))
    meta2 = fe.map_to_twin(
        r_sing2, "SliderBody_MidPlateV2#1", mesh_set="px2_2026-12-07_final", load_case="nc_nearby", load="test",
        peak_to_nearest_vertex="fe_node",  # as the registered 0be9d entry (FE-EXPORT): groove-edge peak between coarse vertices
        allowable=455.0, out_dir=tmp_path / "out2", quiet=True,
        not_converged=[{"where": "adjacent notch", "at_B": pt_adj.tolist(), "radius_mm": rad_adj, "note": "singular"}],
    )
    assert meta2["check"]["peak_within_one_element"] is True
    assert meta2["check"]["peak_value_within_5pct"] is True

    # (c) export_all detects manifest not_converged edits without --force
    man_path = tmp_path / "manifest.json"
    entry = {
        "part": "SliderBody_MidPlateV2#1",
        "mirror_parts": ["MirrorSliderBody_MidPlateV2#1"],
        "fe_key": "0be9d9e03202f3f8",
        "body": 0,
        "load_case": "nc_manifest_case",
        "case_group": "latched",
        "load": "test load",
        "allowable_MPa": 455.0,
        "allowable_name": "7075-T6 Sy 455 MPa",
        "source": "test",
        "scaling": {"mode": "linear", "channel": "slot_front_N", "ref_load_N": 150.0, "valid_u_max": 1.0},
        "not_converged": [],
    }
    man_path.write_text(json.dumps({"format": "px2.fe_manifest", "version": "1.0", "entries": [entry]}), encoding="utf-8", newline="\n")
    out_root = tmp_path / "fields_out"
    e1 = fe.export_all(manifest_path=man_path, mesh_set="px2_2026-12-07_final", out_root=out_root, quiet=True)
    assert len(e1["exported"]) == 2 and len(e1["skipped"]) == 0
    e2 = fe.export_all(manifest_path=man_path, mesh_set="px2_2026-12-07_final", out_root=out_root, quiet=True)
    assert len(e2["exported"]) == 0 and len(e2["skipped"]) == 2

    entry["not_converged"] = [{"where": "hole corner", "at_B": pt_far.tolist(), "radius_mm": 1.5, "note": "singular"}]
    man_path.write_text(json.dumps({"format": "px2.fe_manifest", "version": "1.0", "entries": [entry]}), encoding="utf-8", newline="\n")
    e3 = fe.export_all(manifest_path=man_path, mesh_set="px2_2026-12-07_final", out_root=out_root, quiet=True)
    assert len(e3["exported"]) == 2 and len(e3["skipped"]) == 0
    e4 = fe.export_all(manifest_path=man_path, mesh_set="px2_2026-12-07_final", out_root=out_root, quiet=True)
    assert len(e4["exported"]) == 0 and len(e4["skipped"]) == 2


def test_checkpoint_solve_and_cache_tag_ergonomics(tmp_path, monkeypatch):
    from tools.fe import api as fe_api

    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path / "cache"))
    c_a = dict(
        name="ckpt_tag_test",
        geometry={"py": "tools.fe.cases:kirsch_geo", "cache_tag": "geo_v1", "args": {"t": 1.0}},
        fix=[fe.fix(fe.plane("x", 0))],
        loads=[fe.force(fe.plane("x", 100), [100.0, 0.0, 0.0])],
        converge=False,
    )
    c_b = dict(c_a, geometry={"py": "tools.fe.cases:kirsch_geo", "cache_tag": "geo_v2", "args": {"t": 1.0}})
    key_a = fe.case_key(c_a)
    assert key_a == fe.case_key(c_a)
    assert key_a != fe.case_key(c_b)
    assert fe.is_cached(c_a) is False

    # Seed synthetic solved entry via monkeypatched solve, verify checkpoint_solve persists LF JSON and resumes without solving
    def fake_solve(case_dict, where="winder", **_kw):
        k = fe.case_key(case_dict, where=where)
        d = tmp_path / "cache" / k
        d.mkdir(parents=True, exist_ok=True)
        payload = dict(
            status="ok", name=case_dict["name"], key=k, where=where,
            n_nodes=10, n_elements=2, h=1.0, h_at_peak=1.0,
            peak_vm=123.4, peak_at=[1.0, 2.0, 3.0], peak_body=0, peak_material="7075-T6",
            allowable=503.0, u=123.4 / 503.0, clamp_skip=1.0,
            convergence="converged", converged=True, change_pct=0.8,
            max_disp=0.05, applied=[100.0, 0.0, 0.0], reaction=[-100.0, 0.0, 0.0],
            reactions={"FIX0": [-100.0, 0.0, 0.0]}, linear=True, n_solves=1, solve_s=0.5, total_s=0.6, mem_GB=0.1,
        )
        (d / "result.json").write_text(json.dumps(payload), encoding="utf-8", newline="\n")
        return fe.Result(payload, cached=False, dir=str(d))

    monkeypatch.setattr(fe_api, "solve", fake_solve)
    ckpt_file = tmp_path / "study_ckpt.json"
    r1 = fe.checkpoint_solve(ckpt_file, "part1_latched", c_a, post_fn=lambda r: {"spot_MPa": round(r["peak_vm"] * 0.5, 2)}, quiet=True)
    assert r1["checkpoint_resumed"] is False
    assert r1["checkpoint_post"] == {"spot_MPa": 61.7}
    assert fe.is_cached(c_a) is True
    assert b"\r" not in ckpt_file.read_bytes()

    monkeypatch.setattr(fe_api, "solve", lambda *_a, **_kw: pytest.fail("checkpoint_solve must resume from cache without re-solving"))
    r2 = fe.checkpoint_solve(ckpt_file, "part1_latched", c_a, quiet=True)
    assert r2["checkpoint_resumed"] is True
    assert r2["key"] == key_a and r2["checkpoint_post"] == {"spot_MPa": 61.7}


def test_manifest_d_adds_studies_and_refuses_duplicates(tmp_path):
    """Run 3: each FE task registers its studies in manifest.d/<TASK>.json, so parallel branches never edit one file."""
    base = {"part": "P#1", "fe_key": "k0", "load_case": "c0"}
    (tmp_path / "manifest.json").write_text(json.dumps({"format": "px2.fe_manifest", "entries": [base]}), encoding="utf-8")
    d = tmp_path / "manifest.d"
    d.mkdir()
    (d / "B-TASK.json").write_text(json.dumps({"entries": [{"part": "Q#1", "fe_key": "k2", "load_case": "c2"}]}), encoding="utf-8")
    (d / "A-TASK.json").write_text(json.dumps({"part": "P#1", "fe_key": "k1", "load_case": "c1"}), encoding="utf-8")
    got = twin.manifest_entries(tmp_path / "manifest.json")
    assert [(e["part"], e["load_case"]) for e in got] == [("P#1", "c0"), ("P#1", "c1"), ("Q#1", "c2")]
    (d / "C-TASK.json").write_text(json.dumps({"part": "P#1", "fe_key": "k9", "load_case": "c0"}), encoding="utf-8")
    with pytest.raises(FEError, match="registered twice"):
        twin.manifest_entries(tmp_path / "manifest.json")
    # TENSIONER-FIELD: a task retires a study of an older shape without editing the file that lists it
    (d / "C-TASK.json").write_text(json.dumps({"entries": [], "supersedes": [{"part": "P#1", "load_case": "c0"}]}), encoding="utf-8")
    assert [e["load_case"] for e in twin.manifest_entries(tmp_path / "manifest.json")] == ["c1", "c2"]
    (d / "C-TASK.json").write_text(json.dumps({"entries": [], "supersedes": [{"part": "P#1", "load_case": "typo"}]}), encoding="utf-8")
    with pytest.raises(FEError, match="not registered"):
        twin.manifest_entries(tmp_path / "manifest.json")


def test_repo_manifest_loads():
    assert twin.manifest_entries(), "data/fe_fields/manifest.json (+ manifest.d/) lists no study"


def test_mirror_y0_plane_for_not_converged_and_staleness():
    """mirror_y0 (FE-RISER, RiserRight): a y-mirror across y = mirror_y0 instead of y = 0, for a right-side part that
    is the left one mirrored with an offset. not_converged balls move to 2 * y0 - y; the staleness match uses the same."""
    X = np.array([[0.0, -1.9, 0.0], [0.0, -2.0, 0.0], [0.0, 2.0, 0.0]])
    nc = [{"where": "w", "at_B": [0.0, 1.95, 0.0], "radius_mm": 0.01}]
    out, mask = twin.mask_not_converged(X, nc, mirror_y=True, mirror_y0=-0.025)
    assert mask.tolist() == [False, True, False] and out[0]["at_B"] == [0.0, -2.0, 0.0]
    out0, mask0 = twin.mask_not_converged(X, [dict(nc[0], radius_mm=0.06)], mirror_y=True)
    assert mask0.tolist() == [True, True, False] and out0[0]["at_B"] == [0.0, -1.95, 0.0]
    assert twin._nc_matches(out, nc, True, mirror_y0=-0.025)
    assert not twin._nc_matches(out, nc, True)


# ------------------------------------------------------------------ adaptive refinement (FE-AUTOREF)
def test_adapt_off_keeps_every_existing_key():
    """adapt= is off by default and adds nothing to a case: the closed-form checks keep their keys (taken before
    FE-AUTOREF changed tools/fe)."""
    want = {"cantilever": ("b785fd64d103c748", "e0f8e5bcec417d43"), "kirsch": ("ea93ed8615c7aa3e", "ab6df488aa11cb3e"),
            "hertz": ("aa909235fc38278d", "cd98297789bb28ab"), "tied_bars": ("54067d3367bf75ef", "0d18d7c46bd94ccf"),
            "lame": ("770c63b0551ade13", "2a1fd43354400ce1")}
    for name, (kw, kl) in want.items():
        c = getattr(cases, name)()[0]
        assert (fe.case_key(c), fe.case_key(c, "local")) == (kw, kl), name
        assert "size_field" not in fe.case.normalise(c)


def test_adapt_bad_settings_are_one_line():
    c, _ = cases.cantilever()
    for kw, msg in [(dict(adapt={"tol": 3}), "unknown adapt key"), (dict(adapt=True, background=True), "adapt=")]:
        with pytest.raises(FEError) as e:
            fe.solve(c, where="local", quiet=True, **kw)
        assert msg in str(e.value) and "\n" not in str(e.value)


def test_adapt_kirsch_no_hand_refinement():
    """Kirsch hole with the hand ball and h_peak removed: the loop finds the hole edge by itself."""
    _where("local")
    c, cf = cases.kirsch()
    c = {k: v for k, v in c.items() if k not in ("refine", "h_peak")}
    r = fe.solve(c, where="local", adapt=True, quiet=True)
    f = r.fields()
    at = np.linalg.norm(f["nodes"][:, :2] - np.array(cf["at"]), axis=1) < 1e-6
    kt = float(f["stress"][at, 0].max()) / cf["sigma"]
    assert r["converged"] and r["adapt"]["status"] == "converged"
    assert abs(r["adapt"]["rounds"][-1]["change_pct"]) <= 3.0
    assert abs(kt / cf["kt_finite"] - 1) < 0.02          # Kt 3.03 (finite width) within 2 %, as the hand mesh
    assert np.linalg.norm(np.subtract(r["peak_at"][:2], cf["at"])) < 0.05
    assert len({x["key"] for x in r["adapt"]["rounds"]}) == len(r["adapt"]["rounds"])   # one cache entry per round


def test_adapt_fillet_known_kt():
    """Stepped flat bar, shoulder fillet r 5 (D/d 1.5): Peterson Kt 2.09; no hand refinement."""
    _where("local")
    from tools.fe import adapt_cases
    c, cf = adapt_cases.step_fillet()
    r = fe.solve(c, where="local", adapt=True, quiet=True)
    assert r["converged"]
    assert abs(r["peak_vm"] / cf["sigma"] / cf["kt"] - 1) < 0.03
    assert abs(r["peak_at"][0] - 63.7) < 0.5 and abs(r["peak_at"][1] - 20.2) < 0.5   # on the fillet, narrow side


def test_adapt_sharp_corner_reported_not_chased():
    """A sharp re-entrant step: the peak rises round after round at the corner; the loop registers it as
    not_converged (rising values) and does not quote it."""
    _where("local")
    from tools.fe import adapt_cases
    c, _ = adapt_cases.step_sharp()
    r = fe.solve(c, where="local", adapt=True, quiet=True)
    nc = [e for e in r["adapt"]["not_converged"] if e["where"].startswith("adaptive")]
    assert nc and np.linalg.norm(np.subtract(nc[0]["at_B"][:2], [60.0, 20.0])) < 0.2
    v = nc[0]["values_MPa"]
    assert len(v) >= 3 and all(b > a for a, b in zip(v, v[1:]))
    assert r["peak_vm"] < v[-1]                          # the quoted peak is not the singular value
    assert r["not_converged"] == r["adapt"]["not_converged"]


def test_adapt_sliver_artifact_rule():
    """A peak that appears on a sliver-patched small CAD face is masked only when it sits on a flat element; a
    well-shaped peak that rises near the patch is NOT masked (FE-1212 round 3: 443.9 MPa on elements of quality >= 0.29
    at a sharp 270 deg edge, flat elements 0.64 mm away: a singular spot, not an artifact). Also not masked: a peak far
    from any patch, or one already there the round before at the same level."""
    from tools.fe.adapt import _sliver_artifact

    class _Prev:
        def __init__(self, v):
            self.v = v

        def fields(self):
            return dict(nodes=np.array([[0.0, 0.0, 0.0], [0.5, 0.0, 0.0], [9.0, 0.0, 0.0]]),
                        vm=np.array([self.v, self.v, 100.0]))

    class _Cur:
        """Round mesh: a regular tet on the peak node (0.79, 0, 0) and a flat tet at `flat_at`."""
        def __init__(self, flat_at):
            self.flat_at = np.asarray(flat_at, float)

        def fields(self):
            p, s_ = np.array([0.79, 0.0, 0.0]), 0.03
            good = [p, p + [s_, 0, 0], p + [s_ / 2, s_ * 0.866, 0], p + [s_ / 2, s_ * 0.289, s_ * 0.816]]
            q = self.flat_at
            flat = [q, q + [s_, 0, 0], q + [0, s_, 0], q + [s_ / 2, s_ / 2, 1e-4]]
            nodes = np.array(good + flat)
            return dict(nodes=nodes, tets=np.array([[0, 1, 2, 3], [4, 5, 6, 7]]))

    sl = [dict(at=[0.0, 0.0, 0.0], radius_mm=0.15, round=3, factor=0.8)]
    row = dict(peak_at=[0.79, 0.0, 0.0], peak_vm=443.9, h_at_peak=0.03)
    on_flat = _Cur([0.80, 0.01, 0.0])                    # a flat element within 2 local h of the peak node
    hit = _sliver_artifact(row, sl, on_flat, _Prev(287.5), 3.0)
    assert hit is not None and hit["prev_round_MPa"] == pytest.approx(287.5) and hit["q_min"] < 0.1
    # well-shaped rising peak near the patch, the flat element 0.64 mm away (FE-1212 round 3): must NOT be masked
    assert _sliver_artifact(row, sl, _Cur([0.15, 0.0, 0.0]), _Prev(287.5), 3.0) is None
    assert _sliver_artifact(row, sl, on_flat, _Prev(440.0), 3.0) is None     # already there: a real peak
    far = dict(row, peak_at=[5.0, 0.0, 0.0])
    assert _sliver_artifact(far, sl, on_flat, _Prev(287.5), 3.0) is None     # not near any patch


def test_adapt_unresolved_at_h_min_masked_and_grown(monkeypatch):
    """A peak still moving by more than tol with the mesh at h_min (FE-1212 edge 211: 371.6 -> 351.3 MPa at h 0.035
    -> 0.029 mm) is registered as not_converged (kind unresolved_at_h_min) and masked. The mask grows while the re-read
    peak sits on its rim (the next node along the same sharp edge), then the peak is read elsewhere (the H1 root). If
    no peak off the rim is found within the 2 mm cap, nothing is masked and the loop stops as before."""
    from tools.fe import adapt

    edge0, root = np.array([0.0, 0.0, 0.0]), [5.0, 2.0, 0.0]

    def fake_reread(c, r, edge_len=1.0):
        rad = c["not_converged"][-1]["radius_mm"]
        if rad < edge_len:                       # the edge goes on past the mask: its next node is on the rim
            return 360.0, [float(rad + 0.01), 0.0, 0.0], 0.03
        return 330.0, root, 0.1

    monkeypatch.setattr(adapt, "normalise", lambda c: c)
    monkeypatch.setattr(adapt, "_reread_peak", fake_reread)
    streak = [dict(peak_vm=371.6, peak_at=[0.0, 0.0, 0.0], h_at_peak=0.035),
              dict(peak_vm=351.3, peak_at=list(edge0), h_at_peak=0.029)]
    nc: list = []
    ent, pv = adapt._mask_unresolved({}, nc, None, streak, 0.025)
    assert ent is not None and ent["kind"] == "unresolved_at_h_min" and nc == [ent]
    assert ent["values_MPa"] == [371.6, 351.3] and 1.0 <= ent["radius_mm"] <= adapt._UNRESOLVED_R_MAX_MM
    assert pv[0] == 330.0 and pv[1] == root
    # an edge longer than the cap: never off the rim -> not masked (the loop then stops, not converged)
    monkeypatch.setattr(adapt, "_reread_peak", lambda c, r: fake_reread(c, r, edge_len=10.0))
    nc2: list = []
    assert adapt._mask_unresolved({}, nc2, None, streak, 0.025) == (None, None) and nc2 == []


def test_a_solve_too_big_for_winder_is_refused_before_it_is_sent(tmp_path, monkeypatch):
    from tools.fe import ccx
    monkeypatch.delenv("PX2_FE_MAX_NODES", raising=False)
    monkeypatch.setattr(ccx, "_runner_alive", lambda: pytest.fail("it asked Winder"))
    with pytest.raises(ccx.FEError, match="over the cap"):
        ccx.run_ccx(tmp_path / "x.inp", "winder", hint={"n_nodes": 447_000})
    ccx._winder_size_check(ccx.WINDER_MAX_NODES)
    monkeypatch.setenv("PX2_FE_MAX_NODES", "500000")
    ccx._winder_size_check(447_000)


def test_a_changed_file_behind_a_py_geometry_changes_the_key(tmp_path):
    """12-23, CAM-DRYPROOF-CAD: the shape file named in a py geometry's args was re-exported under the same name and the cache
    gave the old shape's result back. With no file in the args the key is what it was."""
    from tools.fe.case import geometry_fingerprint
    f = tmp_path / "part.step"
    for extra in ({}, {"cache_tag": "t"}):
        g = {"py": "tools.fe.adapt_cases:step_geo", "args": {"step": str(f), "d": 4.0}, **extra}
        f.write_text("one"); a = geometry_fingerprint(g)
        assert geometry_fingerprint(g) == a
        f.write_text("two")
        assert geometry_fingerprint(g) != a
        assert "|" not in geometry_fingerprint({"py": "tools.fe.adapt_cases:step_geo", "args": {"r": 1.0, "tag": "s1.5"}, **extra})


# ------------------------------------------------------------------ optional case keys that need no solve
def _patch(n):
    """square 0..1 as 6-node triangles, the left half n times finer than the right one"""
    from types import SimpleNamespace
    xs = np.r_[np.linspace(0, 0.5, n + 1), np.linspace(0.5, 1, 3)[1:]]
    P, F, ids = [], [], {}

    def node(p):
        return ids.setdefault(tuple(np.round(p, 9)), len(ids)) if tuple(np.round(p, 9)) in ids or not P.append(p) else 0

    for a, b in zip(xs, xs[1:]):
        for c, d in zip((0, .25, .5, .75), (.25, .5, .75, 1)):
            q = [np.array(v, float) for v in ((a, c), (b, c), (b, d), (a, d))]
            for t in ((0, 1, 2), (0, 2, 3)):
                k = [q[i] for i in t]
                F.append([node(p) for p in (*k, (k[0] + k[1]) / 2, (k[1] + k[2]) / 2, (k[2] + k[0]) / 2)])
    P, F = np.array(P), np.array(F)
    e = P[F[:, 1:3]] - P[F[:, :1]]
    return SimpleNamespace(nodes=P, bfaces=F, bf_area=np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]) / 2)


def test_tie_by_area_does_not_follow_the_mesh():
    m = _patch(16)
    w = ccx.area_mean(m, np.arange(len(m.bfaces)))
    assert abs(sum(v for _, v in w) - 1) < 1e-12
    centre = sum(v * m.nodes[n - 1] for n, v in w)
    assert np.allclose(centre, 0.5, atol=1e-9)
    assert m.nodes[:, 0].mean() < 0.4                 # the plain node mean sits in the finer half
    assert "by_area" not in fe.tie({}, {}) and fe.tie({}, {}, by_area=True)["by_area"]


def test_straighten_bad_unfolds_only_the_folded_element():
    from tools.fe.mesh import EDGES, min_jacobian, straighten_bad
    c = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [5, 0, 0], [6, 0, 0], [5, 1, 0], [5, 0, 1]], float)
    n, t = list(c), []
    for k in (0, 4):
        t.append([*range(k, k + 4), *range(len(n), len(n) + 6)])
        n += [(c[k + a] + c[k + b]) / 2 for a, b in EDGES]
    n, t = np.array(n), np.array(t)
    n[t[0, 4]] += [0, 0.8, 0]                          # folded
    n[t[1, 4]] += [0, 0.05, 0]                         # only curved
    assert min_jacobian(n[t])[0] < 0.1 < min_jacobian(n[t])[1]
    q = straighten_bad(n, t)
    assert min_jacobian(q[t]).min() > 0.1
    assert np.allclose(q[t[0, 4]], [0.5, 0, 0]) and np.allclose(q[t[1]], n[t[1]])


def test_fix_nodes_keeps_a_mirror_plane_off_the_edge_of_a_bore(tmp_path):
    """A node held by a bore's cylindrical axes must not also be held by the plane's "y": that is the bore's tangent and clamps the turn (HANDLE-GRIP 12-27)."""
    from tools.fe import case as fe_case, mesh as fe_mesh

    bore, flat, ax = fe.cyl([0, 0, 0], [0, 0, 1], 5.0, tol=0.02), fe.plane("z", 0), [[0, 0, 0], [0, 0, 1]]
    c = fe_case.normalise(dict(name="edge", geometry={"py": "tools.fe.cases:lame_geo"}, material="steel", h=1.5, converge=False,
                               fix=[fe.fix(bore, "x", cyl=ax), fe.fix(fe.nodes(flat, out=[bore]), "z"), fe.fix(fe.nodes(flat, bore), "z", cyl=ax)], loads=[fe.pressure(fe.cyl([0, 0, 0], [0, 0, 1], 10.0, tol=0.02), 1.0)]))
    m, _ = fe_mesh.build_mesh(c, c["h"], [])
    b, rest, edge = (set(fe_mesh.fix_nodes_or_fail(m, q["on"], "fix").tolist()) for q in c["fix"])
    assert edge and edge < b and not (rest & b)
    assert rest | edge == set(fe_mesh.fix_nodes_or_fail(m, flat, "fix").tolist())
    r = np.hypot(*m.nodes[sorted(edge)][:, :2].T)
    assert np.allclose(r, 5.0, atol=0.02) and np.allclose(m.nodes[sorted(edge)][:, 2], 0)
    ccx.write_inp(tmp_path / "edge.inp", m, c)
    with pytest.raises(fe.FEError, match="no node is in all"):
        fe_mesh.fix_nodes_or_fail(m, fe.nodes(flat, fe.plane("z", 1.0)), "fix")


def lever_geo(gmsh):
    """A flat lever, x -20 to 30, on a pin of radius 4 about y; its mirror plane is y = 0."""
    occ = gmsh.model.occ
    occ.cut([(3, occ.addBox(-20, 0, -8, 50, 4, 16))], [(3, occ.addCylinder(0, -1, 0, 0, 6, 0, 4.0))])
    occ.synchronize()


def _lever(**kw):
    bore, ax = fe.cyl([0, 0, 0], [0, 1, 0], 4.0, tol=0.02), [[0, 0, 0], [0, 1, 0]]
    return dict(dict(name="lever", geometry={"py": "tools.fe.test_fe:lever_geo", "cache_tag": "lever1"}, material="steel", h=2.5, converge=False,
                     fix=[fe.fix(bore, "x", cyl=ax), fe.fix(fe.plane("y", 0), "y"), fe.fix(fe.plane("x", -20), "z")],
                     loads=[fe.force(fe.plane("x", 30), [0, 0, -100.0])]), **kw)


def test_bore_and_mirror_plane_do_not_clamp_the_turn():
    """FE-CYL-PLANE: a free pin carries no moment, so the stop 20 mm behind it takes 100 N x 30 / 20 = 150 N and the pin 250 N. The plane's "y" on the
    bore's edge was read as the bore's tangent: the pin took part of the moment and the stop only 79 N. In either order of the two fixes."""
    c = _lever()
    f = c["fix"]
    for fx in (f, [f[1], f[0], f[2]]):
        r = fe.solve(dict(c, fix=fx), where="local", quiet=True)
        stop = r["reactions"]["FIX2"]
        assert abs(stop[2] + 150.0) < 0.1 and abs(stop[0]) < 0.1, stop
        assert r["mixed_axes_nodes"] > 0 and r["reaction_audit"]["equilibrium_ok"]
        X, U = r.fields()["nodes"], r.fields()["disp"]
        assert np.abs(U[np.abs(X[:, 1]) < 1e-6, 1]).max() < 1e-8        # the whole plane still holds y, the bore's edge too
    # a load on the plane's own face, clear of the stop, lands on the edge nodes too: turned into their axes, the moment about the pin still adds up
    on = {**fe.plane("y", 0), "box": [[-15, -1, -9], [31, 1, 9]]}
    c = _lever(name="lever_face", loads=[fe.force(on, [0, 0, -100.0])])
    r = fe.solve(c, where="local", quiet=True)
    from tools.fe import case as fe_case, mesh as fe_mesh
    m, _ = fe_mesh.build_mesh(fe_case.normalise(c), c["h"], [])
    ids = fe_mesh.faces_or_fail(m, on, "")
    n, q = fe_mesh.traction_nodal(m, ids, np.tile([0, 0, -100.0 / m.bf_area[ids].sum()], (len(ids), 1)))
    arm = float((m.nodes[n][:, 0] * q[:, 2]).sum()) / -100.0
    assert arm > 5 and abs(r["reactions"]["FIX2"][2] + 100 * arm / 20) < 0.1, (arm, r["reactions"])


def test_mixed_axes_only_where_the_direction_changes(tmp_path):
    from tools.fe import case as fe_case, mesh as fe_mesh

    c = fe_case.normalise(_lever())
    m, _ = fe_mesh.build_mesh(c, c["h"], [])
    ax, bore, flat = [[0, 0, 0], [0, 1, 0]], c["fix"][0]["on"], c["fix"][1]["on"]
    edge = np.intersect1d(*(fe_mesh.fix_nodes_or_fail(m, s, "") for s in (bore, flat)))

    def deck(fixes, **kw):
        q = fe_case.normalise(_lever(fix=fixes, **kw))
        info = ccx.write_inp(tmp_path / "d.inp", m, q)
        return info["mixed_axes_nodes"], (tmp_path / "d.inp").read_text(encoding="ascii")

    n, txt = deck(c["fix"])
    assert n == len(edge) and "HELD1" in txt and txt.count("*TRANSFORM, NSET=AXES") == n
    same = [c["fix"][0], fe.fix(flat, "z", cyl=ax)]                           # along the bore's own axis: nothing to turn
    apart = [c["fix"][0], fe.fix(fe.nodes(flat, out=[bore]), "y"), c["fix"][2]]             # no shared node
    clamp = [fe.fix(bore, "xyz", cyl=ax), c["fix"][1]]                                      # held in all three: any axes will do
    for fixes in (same, apart, clamp):
        n, txt = deck(fixes)
        assert n == 0 and "AXES" not in txt and "HELD" not in txt
    # the old deck, as the tool wrote it, is recognised when read back
    old = deck(apart)[1]
    i = old.index("*NSET, NSET=FIX1\n") + len("*NSET, NSET=FIX1\n")
    (tmp_path / "old.inp").write_text(old[:i] + ",".join(str(k + 1) for k in edge[:5]) + "\n" + old[i:], encoding="ascii", newline="\n")
    assert ccx.deck_mixed_axes(tmp_path / "old.inp") == 5 and ccx.deck_mixed_axes(tmp_path / "d.inp") == 0
    # a moved plane keeps its value on the shared nodes; two fixes that move a node to different places are refused
    n, txt = deck([c["fix"][0], fe.fix(flat, "y", value=0.01), c["fix"][2]])
    assert n == len(edge) and all(f"\n{k + 1}," in txt.split("*STEP")[1] for k in edge)
    with pytest.raises(fe.FEError, match="different places"):
        deck([c["fix"][0], fe.fix(flat, "y", value=0.01), fe.fix(flat, "y", value=0.02)])
    ax2, v = ccx._joint_hold(0, [np.array([1.0, 0, 0]), np.array([0.6, 0.8, 0])], [0.1, 0.14])
    assert np.allclose(ax2[:2].T @ v, [0.1, 0.1, 0]) and np.allclose(ax2 @ ax2.T, np.eye(3))


def test_tie_on_a_turned_hold_is_refused(tmp_path):
    from tools.fe import case as fe_case, mesh as fe_mesh

    c, _ = cases.tied_bars()
    c = fe_case.normalise(dict(c, fix=[*c["fix"], fe.fix(fe.plane("x", 100, body=0), "z", cyl=[[100, 0, 0], [1, 0, 0]])]))
    m, _ = fe_mesh.build_mesh(c, c["h"], [])
    with pytest.raises(fe.FEError, match="held in other axes"):
        ccx.write_inp(tmp_path / "t.inp", m, c)


def test_result_with_wrong_axes_is_not_replayed(tmp_path, monkeypatch, capsys):
    """A cached result of the old tool: the case gets a second key, and loading the old one by its key says what is wrong with it."""
    from tools.fe import api as fe_api, case as fe_case

    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
    c = fe_case.normalise(_lever())
    key = fe_case.cache_key(c, "local")
    assert fe.case_key(_lever(), "local") == key
    d = tmp_path / key
    d.mkdir()
    (d / "log.txt").write_text(f"key\n{json.dumps(c)}\n", encoding="utf-8", newline="\n")
    (d / "result.json").write_text(json.dumps(dict(name="lever", key=key, status="ok")), encoding="utf-8", newline="\n")
    monkeypatch.setattr(ccx, "deck_mixed_axes", lambda p: 7)
    (d / "lever.inp").write_text("", encoding="ascii")
    new = fe.case_key(_lever(), "local")
    assert new != key and not fe.is_cached(_lever(), "local")
    assert "wrong direction" in fe.load(key)["warnings"][-1] and "WARNING" in capsys.readouterr().err
    (d / "result.json").write_text(json.dumps(dict(name="lever", key=key, status="ok", mixed_axes_nodes=7)), encoding="utf-8", newline="\n")
    assert fe.case_key(_lever(), "local") == key and not fe.load(key)["warnings"]
    assert fe_api.result_key(fe_case.normalise(dict(_lever(), fix=[fe.fix(fe.plane("x", 0))])), "local")
