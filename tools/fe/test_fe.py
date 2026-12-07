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


def test_fe_field_demo_export():
    d = REPO / "data" / "fe_fields"
    metas = sorted(d.glob("*/*.json"))
    assert metas, "no demo field exported"
    for mp in metas:
        m = json.loads(mp.read_text(encoding="utf-8"))
        for k in ("part", "mesh_set", "load_case", "load_applied", "allowable_MPa", "units", "source_study", "scales_linearly"):
            assert k in m
        vm = np.frombuffer((mp.parent / m["files"]["vm"]).read_bytes(), "<f2")
        u = np.frombuffer((mp.parent / m["files"]["u"]).read_bytes(), "<f2")
        assert len(vm) == len(u) == m["n_vertices"] == len(twin.part_mesh(m["part"], m["mesh_set"], merged=False).vertices)
        assert abs(float(vm.max()) / m["part_max"]["vm_MPa"] - 1) < 2e-3
        c = m["check"]
        assert c["peak_within_one_element"] and c["peak_value_within_5pct"]
        assert c["n_matching_points"] >= 20 and c["max_rel_diff_pct"] <= 5.0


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
