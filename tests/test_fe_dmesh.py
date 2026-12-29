"""FE-DMESH backend tests: display-mesh export, idempotency, self-checks, shared mesh keys,
exact node values, u32 indices, Range prefix downloads, and legacy v1.1 fallback.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from tools import fe
from tools.fe import api as fe_api
from tools.fe import twin
from tools.fe.case import FEError


def _open_edges(tri: np.ndarray) -> int:
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    return int((cnt != 2).sum())


def _edge_touching_tet(tets: np.ndarray) -> int:
    """Index of the last tet with a corner edge on the boundary surface and no face on it."""
    tri, _ = twin.fe_surface(tets, full=False)
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    bedge = {tuple(x) for x in np.unique(e, axis=0).tolist()}
    bface = {tuple(sorted(x)) for x in tri.tolist()}
    for i in range(len(tets) - 1, -1, -1):
        t = tets[i, :4].tolist()
        if any(tuple(sorted((t[a], t[b], t[c]))) in bface for a, b, c in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))):
            continue
        if any(tuple(sorted((t[a], t[b]))) in bedge for a in range(4) for b in range(a + 1, 4)):
            return i
    raise AssertionError("no edge-touching tet")


def _signed_vol(pos: np.ndarray, tri: np.ndarray) -> float:
    return float(np.einsum("ij,ij->i", pos[tri[:, 0]], np.cross(pos[tri[:, 1]], pos[tri[:, 2]])).sum() / 6.0)


def test_export_all_dmesh_idempotent_and_v11_preserved(tmp_path, monkeypatch):
    def fail_solve(*_a, **_kw):
        raise AssertionError("export-all must never invoke fe.solve")

    monkeypatch.setattr(fe_api, "solve", fail_solve)

    # manifest.json plus manifest.d/*.json (Run 3: each FE task registers its studies in its own file)
    expected_n = sum(1 + len(e.get("mirror_parts", [])) for e in twin.manifest_entries())
    r1 = fe.export_all(out_root=tmp_path, quiet=True)
    assert len(r1["exported"]) == expected_n >= 2 and r1["skipped"] == []

    parts = [
        ("SliderBody_MidPlateV2", "SliderBody_MidPlateV2#1", False),
        ("MirrorSliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2#1", True),
    ]
    r_study = fe_api.load("4a44accc12dfc909")  # the registered station study on the px2_2026-12-29 plates (CAD-RESYNC-BOW; c0202d8c on 12-27, f0ecc4a2 on 12-21, 37470a4b on 12-17)
    f_study = r_study.fields()
    all_files_mtime: dict[Path, int] = {}

    for pdir_name, part_node, mir in parts:
        pdir = tmp_path / pdir_name
        jp = pdir / "L1_cocking_MID_BR_pick_7075.json"
        vm_p = pdir / "L1_cocking_MID_BR_pick_7075.vm.f16"
        u_p = pdir / "L1_cocking_MID_BR_pick_7075.u.f16"
        dm_vm_p = pdir / "L1_cocking_MID_BR_pick_7075.dmesh.vm.f16"
        dm_u_p = pdir / "L1_cocking_MID_BR_pick_7075.dmesh.u.f16"
        assert jp.is_file() and vm_p.is_file() and u_p.is_file()
        assert dm_vm_p.is_file() and dm_u_p.is_file()

        meta = json.loads(jp.read_text(encoding="utf-8"))
        assert meta["version"] == "1.1"
        assert meta["part"] == part_node
        assert meta["files"]["vm"] == "L1_cocking_MID_BR_pick_7075.vm.f16"
        assert meta["files"]["u"] == "L1_cocking_MID_BR_pick_7075.u.f16"
        assert meta["files"]["dmesh_vm"] == "L1_cocking_MID_BR_pick_7075.dmesh.vm.f16"
        assert meta["files"]["dmesh_u"] == "L1_cocking_MID_BR_pick_7075.dmesh.u.f16"
        assert meta["display_mesh"].startswith("dmesh_") and meta["display_mesh"].endswith(".json")

        # v1.1 values unchanged vs direct twin mesh size
        m_twin = twin.part_mesh(part_node, merged=False)
        assert vm_p.stat().st_size == len(m_twin.vertices) * 2
        assert u_p.stat().st_size == len(m_twin.vertices) * 2

        dm_meta_p = pdir / meta["display_mesh"]
        assert dm_meta_p.is_file()
        dm_meta = json.loads(dm_meta_p.read_text(encoding="utf-8"))
        assert dm_meta["format"] == "px2.fe_dmesh"
        assert dm_meta["mirror_y"] is mir
        assert dm_meta["n_full"] == 56010 and dm_meta["n_tri_full"] == 112072   # CAD-RESYNC-BOW: 4a44accc on the 12-29 plates (c0202d8c: 55826 / 111704; f0ecc4a2: 59442 / 118936; 37470a4b: 61450 / 122952)
        assert dm_meta["n_lite"] == 13983 and dm_meta["n_tri_lite"] == 28018   # (c0202d8c: 13937 / 27926; f0ecc4a2: 14841 / 29734; 37470a4b: 15343 / 30738)
        assert dm_meta["index_dtype_lite"] == "u16" and dm_meta["index_dtype_full"] == "u16"

        pos_p = pdir / dm_meta["files"]["pos"]
        lite_p = pdir / dm_meta["files"]["lite"]
        full_p = pdir / dm_meta["files"]["full"]
        assert pos_p.stat().st_size == 56010 * 12
        assert lite_p.stat().st_size == 28018 * 6
        assert full_p.stat().st_size == 112072 * 6

        # Geometry checks: closed, outward, edges < 2.5 mm, area <= 0.5%, corners <= 0.1 mm
        pos = np.frombuffer(pos_p.read_bytes(), dtype="<f4").reshape(-1, 3).astype(np.float64)
        tri_full = np.frombuffer(full_p.read_bytes(), dtype="<u2").reshape(-1, 3)
        tri_lite = np.frombuffer(lite_p.read_bytes(), dtype="<u2").reshape(-1, 3)
        assert _open_edges(tri_full) == 0
        assert _open_edges(tri_lite) == 0
        assert _signed_vol(pos, tri_full) > 0.0
        assert _signed_vol(pos, tri_lite) > 0.0

        chk = dm_meta["check"]
        assert chk["max_edge_full_mm"] < 2.5
        assert abs(chk["area_diff_full_pct"]) < 0.5
        assert abs(chk["area_diff_lite_pct"]) < 0.5
        assert chk["max_corner_to_twin_mm"] <= 0.1

        # Share of area with edge > 10 mm == 0
        p0, p1, p2 = pos[tri_full[:, 0]], pos[tri_full[:, 1]], pos[tri_full[:, 2]]
        emax = np.maximum(
            np.linalg.norm(p1 - p0, axis=1),
            np.maximum(np.linalg.norm(p2 - p1, axis=1), np.linalg.norm(p0 - p2, axis=1)),
        )
        assert (emax > 10.0).sum() == 0

        # Display values equal exact FE node values after float16 (no interpolation)
        tets = f_study["tets"][f_study["body"] == 0]
        _, used_full = twin.fe_surface(tets, full=True)
        _, used_lite = twin.fe_surface(tets, full=False)
        mid_nodes = np.setdiff1d(used_full, used_lite)
        surf_nodes = np.concatenate([used_lite, mid_nodes])

        exp_vm = np.maximum(f_study["vm"][surf_nodes], 0.0).astype("<f2")
        exp_u = (np.maximum(f_study["vm"][surf_nodes], 0.0) / 460.0).astype("<f2")
        got_vm = np.frombuffer(dm_vm_p.read_bytes(), dtype="<f2")
        got_u = np.frombuffer(dm_u_p.read_bytes(), dtype="<f2")
        assert np.array_equal(got_vm, exp_vm)
        assert np.array_equal(got_u, exp_u)

        # Peak inside MID-BR bridge window x=(-26, 8), z=(6, 23.6) equals governing_peak.fe_vm_MPa within 0.1%
        in_win = (pos[:, 0] >= -26.0) & (pos[:, 0] <= 8.0) & (pos[:, 2] >= 6.0) & (pos[:, 2] <= 23.6)
        fe_pk = float(meta["governing_peak"]["fe_vm_MPa"])
        win_max_full = float(got_vm.astype(float)[in_win].max())
        win_max_lite = float(got_vm[:dm_meta["n_lite"]].astype(float)[in_win[:dm_meta["n_lite"]]].max())
        assert abs(win_max_full - fe_pk) / fe_pk < 0.001
        # lite holds the corner nodes only. FE-DMESH's 12-04 plate had its window peak on a corner node, so lite showed
        # it within 0.1 %; the final-CAD study 0be9d has it on a C3D10 mid-side node (lite reads 102.3 of 115.26 MPa,
        # FE-EXPORT Decision 11). Lite must still show the exact FE value of its own nodes, and the governing peak
        # within 0.1 % whenever that peak is a corner node.
        n_lite = dm_meta["n_lite"]
        lite_in_win = in_win[:n_lite]
        exp_lite_max = float(exp_vm[:n_lite].astype(float)[lite_in_win].max())
        assert win_max_lite == exp_lite_max
        win_idx = np.flatnonzero(in_win)
        pk_node_is_corner = int(win_idx[np.argmax(f_study["vm"][surf_nodes][win_idx])]) < n_lite
        if pk_node_is_corner:
            assert abs(win_max_lite - fe_pk) / fe_pk < 0.001
        else:  # DMESH-LITE-PEAK: a light level that misses the peak says so (every field: test_light_level_... below)
            assert meta["light_level"]["reads_low_pct"] == pytest.approx(100 * (1 - win_max_lite / fe_pk), abs=0.01)

        for fp in (jp, vm_p, u_p, dm_vm_p, dm_u_p, dm_meta_p, pos_p, lite_p, full_p):
            all_files_mtime[fp] = fp.stat().st_mtime_ns

    # Second export-all writes nothing
    r2 = fe.export_all(out_root=tmp_path, quiet=True)
    assert r2["exported"] == [] and len(r2["skipped"]) == expected_n
    for fp, mt in all_files_mtime.items():
        assert fp.stat().st_mtime_ns == mt, f"rewritten on second run: {fp}"


def test_two_load_cases_share_one_dmesh_set(tmp_path):
    r0 = fe_api.load("4a44accc12dfc909")  # CAD-RESYNC-BOW: the registered study on the current set (was c0202d8c, 12-27; f0ecc4a2, 12-21 plates)
    out_dir = tmp_path / "SliderBody_MidPlateV2"
    m1 = twin.map_to_twin(
        r0, "SliderBody_MidPlateV2#1", load_case="case_a", load="load a",
        allowable=455.0, out_dir=out_dir, quiet=True,
    )
    dm_files = sorted(out_dir.glob("dmesh_*"))
    assert len(dm_files) == 4  # .json, .pos.f32, .lite.u16, .full.u16
    mtimes_1 = {p: p.stat().st_mtime_ns for p in dm_files}

    m2 = twin.map_to_twin(
        r0, "SliderBody_MidPlateV2#1", load_case="case_b", load="load b",
        allowable=503.0, out_dir=out_dir, quiet=True,
    )
    assert m2["display_mesh"] == m1["display_mesh"]
    dm_files_after = sorted(out_dir.glob("dmesh_*"))
    assert dm_files_after == dm_files
    for p, mt in mtimes_1.items():
        assert p.stat().st_mtime_ns == mt

    u_a = np.frombuffer((out_dir / m1["files"]["dmesh_u"]).read_bytes(), dtype="<f2").astype(float)
    u_b = np.frombuffer((out_dir / m2["files"]["dmesh_u"]).read_bytes(), dtype="<f2").astype(float)
    assert u_a.shape == u_b.shape
    assert float(np.max(u_a)) > float(np.max(u_b)) * 1.05


def test_export_self_checks_fail_loudly_and_u32_threshold():
    r0 = fe_api.load("4a44accc12dfc909")  # CAD-RESYNC-BOW: the registered study on the current set (was c0202d8c, 12-27; f0ecc4a2, 12-21 plates)
    f0 = r0.fields()
    nodes = f0["nodes"].copy()
    tets = f0["tets"][f0["body"] == 0]
    m_twin = twin.part_mesh("SliderBody_MidPlateV2#1", merged=True)

    # 1. Open surface (drop 1 tet that touches the boundary along an edge but not a face: the cavity left behind
    # shares that edge with the outer surface, so it is used four times; dropping an interior tet leaves a closed
    # cavity, which the corner-distance check catches instead)
    with pytest.raises(FEError, match="not closed"):
        twin.build_display_surface(nodes, np.delete(tets, _edge_touching_tet(tets), axis=0), m_twin,
                                   "SliderBody_MidPlateV2#1")

    # 2. Area mismatch > 0.5 % (scale nodes by 1.01 -> ~2% area diff)
    with pytest.raises(FEError, match="area mismatch"):
        twin.build_display_surface(nodes * 1.01, tets, m_twin, "SliderBody_MidPlateV2#1")

    # 3. Distance > 0.1 mm: shifted corners (wrong frame/pose)
    shifted = nodes.copy()
    shifted[:, 0] += 0.5
    with pytest.raises(FEError, match="0.1 mm"):
        twin.build_display_surface(shifted, tets, m_twin, "SliderBody_MidPlateV2#1")

    # 4. Distance > 0.1 mm: wrong mirror (missing mirror_y)
    mirrored = nodes.copy()
    mirrored[:, 1] *= -1.0
    with pytest.raises(FEError, match="0.1 mm"):
        twin.build_display_surface(mirrored, tets, m_twin, "SliderBody_MidPlateV2#1")

    # 5. Distance > 0.1 mm: mid-side node displaced off-edge
    bad_mid = nodes.copy()
    _, used_full = twin.fe_surface(tets, full=True)
    _, used_lite = twin.fe_surface(tets, full=False)
    one_mid = int(np.setdiff1d(used_full, used_lite)[0])
    bad_mid[one_mid] += np.array([5.0, 5.0, 5.0])
    with pytest.raises(FEError, match="0.1 mm"):
        twin.build_display_surface(bad_mid, tets, m_twin, "SliderBody_MidPlateV2#1")

    # 6. > 65535 vertices selects .u32 index extension (Kuhn 6-tet cube decomposition -> watertight)
    import trimesh

    nx, ny, nz = 95, 95, 1
    xs = np.linspace(0.0, 10.0, nx + 1)
    ys = np.linspace(0.0, 10.0, ny + 1)
    zs = np.linspace(0.0, 1.0, nz + 1)
    gx, gy, gz = np.meshgrid(xs, ys, zs, indexing="ij")
    corners = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    idx_c = np.arange(len(corners)).reshape(nx + 1, ny + 1, nz + 1)
    c000 = idx_c[:-1, :-1, :-1].ravel()
    c100 = idx_c[1:, :-1, :-1].ravel()
    c010 = idx_c[:-1, 1:, :-1].ravel()
    c110 = idx_c[1:, 1:, :-1].ravel()
    c001 = idx_c[:-1, :-1, 1:].ravel()
    c101 = idx_c[1:, :-1, 1:].ravel()
    c011 = idx_c[:-1, 1:, 1:].ravel()
    c111 = idx_c[1:, 1:, 1:].ravel()
    tets5 = np.concatenate([
        np.column_stack([c000, c100, c110, c111]),
        np.column_stack([c000, c100, c101, c111]),
        np.column_stack([c000, c010, c110, c111]),
        np.column_stack([c000, c010, c011, c111]),
        np.column_stack([c000, c001, c101, c111]),
        np.column_stack([c000, c001, c011, c111]),
    ], axis=0)
    edge_pairs = np.array([[0, 1], [1, 2], [2, 0], [0, 3], [1, 3], [2, 3]])
    all_e = np.sort(tets5[:, edge_pairs].reshape(-1, 2), axis=1)
    uniq_e, inv_e = np.unique(all_e, axis=0, return_inverse=True)
    mids = 0.5 * (corners[uniq_e[:, 0]] + corners[uniq_e[:, 1]])
    pts_10 = np.vstack([corners, mids])
    mids_idx = (len(corners) + inv_e).reshape(len(tets5), 6)
    tets10 = np.hstack([tets5, mids_idx])
    box_mesh = trimesh.creation.box(bounds=[[0.0, 0.0, 0.0], [10.0, 10.0, 1.0]])
    dm_big = twin.build_display_surface(pts_10, tets10, box_mesh, "BigBox#1")
    assert dm_big["n_lite"] <= 65535 and dm_big["lite_ext"] == "u16"
    assert dm_big["n_full"] > 65535 and dm_big["full_ext"] == "u32"
    assert len(dm_big["full_tri_bytes"]) == dm_big["n_tri_full"] * 3 * 4


def test_api_catalogue_range_206_lite_ratio_and_v11_fallback(tmp_path):
    from px2_twin.api.server import app
    from px2_twin.twin.fe_fields import discover_fe_fields

    client = TestClient(app)
    cat = client.get("/api/fe_fields").json()
    mid = next(f for f in cat["fields"] if f["part"] == "SliderBody_MidPlateV2#1")
    dm = mid["display_mesh"]
    assert dm["n_lite"] == 13983 and dm["n_full"] == 56010   # CAD-RESYNC-BOW 12-29 (12-27: 13937 / 55826; f0ecc4a2: 14841 / 59442; 37470a4b: 15343 / 61450)
    for k in ("meta", "pos", "lite", "full", "u", "vm"):
        assert "?k=" in dm["urls"][k]
        r = client.get(dm["urls"][k])
        assert r.status_code == 200
        assert r.headers.get("cache-control") == "public, max-age=31536000, immutable"

    # lite Range downloads match full prefix and are <= 30% of full bytes
    n_lite = dm["n_lite"]
    r_pos_full = client.get(dm["urls"]["pos"])
    r_pos_lite = client.get(dm["urls"]["pos"], headers={"Range": f"bytes=0-{12 * n_lite - 1}"})
    r_idx_lite = client.get(dm["urls"]["lite"])
    r_idx_full = client.get(dm["urls"]["full"])
    r_u_full = client.get(dm["urls"]["u"])
    r_u_lite = client.get(dm["urls"]["u"], headers={"Range": f"bytes=0-{2 * n_lite - 1}"})
    r_meta = client.get(mid["urls"]["meta"])

    assert r_pos_lite.status_code == 206 and r_pos_lite.content == r_pos_full.content[: 12 * n_lite]
    assert r_u_lite.status_code == 206 and r_u_lite.content == r_u_full.content[: 2 * n_lite]
    bytes_lite = len(r_meta.content) + len(r_pos_lite.content) + len(r_idx_lite.content) + len(r_u_lite.content)
    bytes_full = len(r_meta.content) + len(r_pos_full.content) + len(r_idx_full.content) + len(r_u_full.content)
    assert bytes_lite / bytes_full <= 0.30

    # Path guard still blocks traversal with new extensions
    assert client.get("/api/fe_fields/../presets/cad_baseline.f32?k=1").status_code in (403, 404)
    assert client.get("/api/fe_fields/SliderBody_MidPlateV2/_archive/x.u16?k=1").status_code in (403, 404)

    # Field folder without display-mesh files discovers cleanly with no display_mesh
    pdir = tmp_path / "LegacyPart"
    pdir.mkdir()
    (pdir / "legacy.json").write_text(
        json.dumps({
            "format": "px2.fe_field", "version": "1.1", "part": "LegacyPart#1",
            "mesh_set": cat["mesh_set"], "glb_sha256": cat["glb_sha256"],
            "n_vertices": 4, "load_case": "legacy", "allowable_MPa": 455.0,
            "scales_linearly": True, "files": {"vm": "legacy.vm.f16", "u": "legacy.u.f16"},
        }),
        encoding="utf-8",
        newline="\n",
    )
    (pdir / "legacy.u.f16").write_bytes(np.zeros(4, dtype="<f2").tobytes())
    (pdir / "legacy.vm.f16").write_bytes(np.zeros(4, dtype="<f2").tobytes())
    d_old = discover_fe_fields(base_dir=tmp_path)
    assert len(d_old["fields"]) == 1
    assert "display_mesh" not in d_old["fields"][0]


def _dmesh_fields() -> list[tuple[str, str]]:
    """(part dir[/mesh set], case) of every exported field that has a light level: the main set and the older one."""
    root = twin.FIELDS
    out = []
    for jp in sorted([*root.glob("[!_.]*/*.json"), *root.glob("[!_.]*/px2_*/*.json")]):
        meta = json.loads(jp.read_text(encoding="utf-8"))
        if meta.get("format") == "px2.fe_field" and meta.get("display_mesh"):
            out.append((jp.parent.relative_to(root).as_posix(), jp.stem))
    return out


@pytest.mark.parametrize("rel,case", _dmesh_fields())
def test_light_level_shows_the_governing_peak_or_is_marked(rel, case):
    """DMESH-LITE-PEAK: within 0.1 % of the governing peak on the light (phone) level, or the served field carries the
    marker with how low it reads. The gap is recomputed here from the exported arrays, not read from the JSON."""
    from px2_twin.twin.fe_fields import discover_fe_fields
    from px2_twin.twin.fe_moving import decode, load_moving_encoded, vm6

    d = twin.FIELDS / rel
    meta = json.loads((d / f"{case}.json").read_text(encoding="utf-8"))
    dm = json.loads((d / meta["display_mesh"]).read_text(encoding="utf-8"))
    n_lite, gp = dm["n_lite"], meta["governing_peak"]
    vm = np.fromfile(d / meta["files"]["dmesh_vm"], "<f2").astype(float)
    pos = np.fromfile(d / dm["files"]["pos"], "<f4").reshape(-1, 3).astype(float)
    near = np.linalg.norm(pos - np.array(gp["fe_at_B"]), axis=1) <= 1.0
    peak = gp["fe_vm_MPa"]
    assert abs(vm[near].max() / peak - 1) < 0.001  # the full level shows it
    low = 100 * (1 - vm[:n_lite][near[:n_lite]].max() / peak)
    assert low > -0.1, "a light vertex reads above the governing peak beside it"

    worst = 0.0  # moving loads: the part's highest value, one load at a time, every 8th station
    sc = meta.get("scaling") or {}
    if sc.get("mode") == "moving":
        assert not any(nc.get("vertices") for nc in meta.get("dmesh_not_converged") or [])  # nothing masked below
        f = {k: (d / v if (d / v).is_file() else twin.FIELDS / v) for k, v in sc["files"].items()}
        enc = load_moving_encoded(f["coarse"], f["fine"], f["row"], sc["axis"])
        for ld in sc["loads"]:
            for q in range(ld["path"]["station0"], ld["path"]["station0"] + ld["path"]["n"], 8):
                v = vm6(decode(enc, q))
                if v.max() > 0:
                    worst = max(worst, 100 * float(1 - v[:n_lite].max() / v.max()))
        assert worst <= meta["light_level"]["moving_reads_low_pct_max"] + 0.01

    cat = discover_fe_fields(mesh_set=meta["mesh_set"])
    f = next(x for x in cat["fields"] if x["id"] == f"{rel.split('/')[0]}/{case}")
    assert f["display_mesh"]["key"] == dm["key"]  # the served field is this file, not another set's
    mark = f.get("light_accuracy")
    if max(low, worst) > 0.1:
        assert mark, f"light level reads {max(low, worst):.1f} % low and nothing says so"
        if low > 0.1:
            assert f"({low:.1f} % low)" in mark["note"]
        if worst > 0.1:
            assert f"up to {meta['light_level']['moving_reads_low_pct_max']:.1f} % low" in mark["note"]
        if f.get("accuracy"):  # the field's own caveat stays in the same mark
            assert mark["level"] == f["accuracy"]["level"] and mark["note"].endswith(f["accuracy"]["note"].strip())
    else:
        assert mark is None


def test_no_light_marker_without_a_light_level():
    """A field drawn on the twin's own vertices has one level. That the page shows the marker on the light level only
    is checked in the browser (px2_twin/web/3d/ws_v/a/test_va_black.py::test_accuracy_tag, "light")."""
    from px2_twin.twin.fe_fields import discover_fe_fields

    assert all("light_accuracy" not in f for f in discover_fe_fields()["fields"] if not f.get("display_mesh"))
