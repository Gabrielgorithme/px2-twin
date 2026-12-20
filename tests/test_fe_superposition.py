"""GPU-2 backend tests: the exact live peak of multi-load (superposition) fields, signed / unsigned weights, the
catalogue's basis URLs, one cached peak_u call per field, and the exporter's tensor self-check. All fields here are
generated (synthetic test data), written to tmp_path."""

from __future__ import annotations

import json

import numpy as np
import pytest

from px2_twin.twin import fe_fields as F
from tools.fe import twin as T

ALLOW = 455.0


def _brute(B: np.ndarray, w, keep=None) -> float:
    u = F.vm_of(np.tensordot(np.asarray(w, float), B, 1)) / ALLOW
    if keep is not None:
        u = u[keep]
    return float(u.max())


def _two_basis(V: int = 2000, seed: int = 3) -> np.ndarray:
    """Two generated bases (K=2, V, 6) in MPa: basis 0 peaks at vertex 11, basis 1 at vertex 1500, so a ratio change
    moves the peak from one to the other."""
    rng = np.random.default_rng(seed)
    B = rng.normal(0.0, 20.0, (2, V, 6))
    B[0, 11] = [300.0, -50.0, 20.0, 90.0, 0.0, 10.0]
    B[1, 11] = [5.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    B[1, 1500] = [-40.0, 260.0, 0.0, 0.0, 80.0, 0.0]
    B[0, 1500] = [0.0, 5.0, 0.0, 0.0, 0.0, 0.0]
    return B


def _write_field(d, B: np.ndarray, *, signed=(False, False), held=None, nc=None, tensors=True, u_ref=0.5,
                 name="cam_sup"):
    d.mkdir(parents=True, exist_ok=True)
    K, V, _ = B.shape
    basis = []
    for k in range(K):
        ent = {"channel": ["Tp_N", "Ts_N", "X_N"][k], "ref_load_N": [400.0, 800.0, 100.0][k]}
        if signed[k]:
            ent["signed"] = True
        if tensors:
            fn = f"{name}_basis_{k}.stress.f16"
            (d / fn).write_bytes(B[k].astype("<f2").tobytes())
            ent["tensor_f16"] = fn
        basis.append(ent)
    vm = F.vm_of(B.astype("<f2").astype(float).sum(0))
    (d / f"{name}.vm.f16").write_bytes(vm.astype("<f2").tobytes())
    (d / f"{name}.u.f16").write_bytes((vm / ALLOW).astype("<f2").tobytes())
    meta = {
        "format": "px2.fe_field", "version": "1.1", "part": f"{d.name}#1", "n_vertices": V, "load_case": name,
        "case_group": "shot_peak", "allowable_MPa": ALLOW, "scales_linearly": True,
        "governing_peak": {"twin_u": u_ref}, "label": "synthetic test data",
        "tensor_order": T.TENSOR_ORDER, "tensor_units": "MPa",
        "scaling": {"mode": "superposition", "valid_u_max": 1.0, "basis": basis},
        "not_converged": nc or [],
    }
    if held is not None:
        meta["held_vertices"] = held
    (d / f"{name}.json").write_text(json.dumps(meta), encoding="utf-8", newline="\n")
    return meta


def _loads(tp, ts):
    return {"Tp_N": {"value": tp}, "Ts_N": {"value": ts}}


def test_peak_u_equals_brute_force_50_weight_pairs_and_ratio_moves_peak():
    B = _two_basis()
    Gp, iu, ju = F.gram(B, ALLOW)
    rng = np.random.default_rng(5)
    W = rng.uniform(-0.3, 1.6, (50, 2))
    pk, at = F.peak_u(Gp, iu, ju, W)
    ref = np.array([_brute(B, w) for w in W])
    err = np.abs(pk - ref)
    print(f"peak_u vs brute force, 50 weight pairs: max abs err {err.max():.2e}, max rel {np.max(err / ref):.2e}")
    assert err.max() <= 1e-5
    # a ratio change moves the peak to another vertex
    pa, aa = F.peak_u(Gp, iu, ju, np.array([[1.0, 0.1], [0.1, 1.0]]))
    assert aa[0] == 11 and aa[1] == 1500, aa


def test_evaluate_exact_peak_signed_unsigned_and_no_shortcut(tmp_path):
    B = _two_basis()
    d = tmp_path / "Cam"
    meta = _write_field(d, B, signed=(False, True))
    B16 = B.astype("<f2").astype(float)

    # 1. exact peak vs brute force on the same (half-float) tensors
    for tp, ts in [(400.0, 800.0), (440.0, 80.0), (40.0, 880.0), (123.0, 456.0)]:
        e = F.evaluate_field_scale(meta, _loads(tp, ts), part_dir=d)
        w = [tp / 400.0, ts / 800.0]
        assert e["weights"] == [round(x, 6) for x in w]
        bf = _brute(B16, w)
        assert abs(e["u_peak_live"] - bf) <= 5e-5 + 1e-5, (e, bf)
        assert e["status"] == ("past_yield" if bf > 1.0 else "scaled")
        assert e["scale"] == round(max(w), 6)  # largest weight, kept for old readers, not a peak factor

    # 2. the old shortcut u_ref * max(w) is gone: u_ref 0.5 x 1.1 = 0.55 would say "scaled"; the exact peak says yield
    e = F.evaluate_field_scale(meta, _loads(440.0, 80.0), part_dir=d)
    assert e["u_peak_live"] != round(0.5 * 1.1, 4)
    w = [1.1, 0.1]
    assert abs(e["u_peak_live"] - _brute(B16, w)) <= 6e-5

    # 3. signed basis (Ts_N): a negative load keeps its sign, the peak follows it
    e = F.evaluate_field_scale(meta, _loads(400.0, -400.0), part_dir=d)
    assert e["weights"] == [1.0, -0.5] and e["status"] in ("scaled", "past_yield")
    assert abs(e["u_peak_live"] - _brute(B16, [1.0, -0.5])) <= 6e-5
    # unsigned basis (Tp_N): a negative load is flagged with a plain reason
    e = F.evaluate_field_scale(meta, _loads(-400.0, 400.0), part_dir=d)
    assert e["status"] == "ratio_drift" and e["reason"] == "load direction reversed: field not valid for this sample"
    assert e["weights"] == [1.0, 0.5] and e["u_peak_live"] is None

    # 4. no live load: the baked reference (reference weights)
    e = F.evaluate_field_scale(meta, {}, part_dir=d)
    assert e["status"] == "no_load" and e["weights"] == [1.0, 1.0] and e["u_peak_live"] == 0.5


def test_masked_vertices_left_out_of_the_peak(tmp_path):
    B = _two_basis()
    B16 = B.astype("<f2").astype(float)
    d = tmp_path / "Cam"
    meta = _write_field(d, B, nc=[{"where": "synthetic", "vertices": [11]}], held=[1500])
    keep = np.ones(B.shape[1], bool)
    keep[[11, 1500]] = False
    e = F.evaluate_field_scale(meta, _loads(400.0, 800.0), part_dir=d)
    assert abs(e["u_peak_live"] - _brute(B16, [1.0, 1.0], keep)) <= 6e-5
    assert e["u_peak_live"] < _brute(B16, [1.0, 1.0]) - 0.1


def test_v11_field_without_tensors_still_answers(tmp_path):
    d = tmp_path / "Cam"
    meta = _write_field(d, _two_basis(), tensors=False)
    e = F.evaluate_field_scale(meta, _loads(440.0, 80.0), part_dir=d)
    assert e["status"] == "not_scalable" and e["reason"] == F.NO_TENSOR_REASON
    assert e["u_peak_live"] == 0.5 and e["weights"] == [1.1, 0.1]
    e = F.evaluate_field_scale(meta, _loads(440.0, 80.0))  # no part_dir at all (old callers)
    assert e["status"] == "not_scalable" and e["weights"] == [1.1, 0.1]


def test_catalogue_and_one_cached_peak_u_call_per_field(tmp_path, monkeypatch):
    B = _two_basis()
    d = tmp_path / "Cam"
    _write_field(d, B)
    cat = F.discover_fe_fields(base_dir=tmp_path)
    s = cat["fields"][0]
    assert len(s["urls"]["basis"]) == 2 and all("?k=" in u for u in s["urls"]["basis"])
    assert abs(s["superposition_inv_allow"] - 1.0 / ALLOW) < 1e-15
    assert s["tensor_order"] == ["xx", "yy", "zz", "xy", "yz", "zx"]

    calls = {"n": 0, "rows": []}
    orig = F.peak_u

    def counted(Gp, iu, ju, W, *a, **kw):
        calls["n"] += 1
        calls["rows"].append(len(W))
        return orig(Gp, iu, ju, W, *a, **kw)

    monkeypatch.setattr(F, "peak_u", counted)
    tps = np.linspace(0.0, 500.0, 41)
    payload = {"samples": [{"loads": {"Tp_N": {"value": float(tp)}, "Ts_N": {"value": float(800.0 - tp)}}} for tp in tps]}
    monkeypatch.setattr(F, "sample_loads", lambda smp: smp["loads"])
    monkeypatch.setattr(F, "point_loads", lambda pr: {})
    r1 = F.compute_fe_scales(payload, base_dir=tmp_path)
    assert calls["n"] == 1 and calls["rows"] == [41]
    r2 = F.compute_fe_scales(payload, base_dir=tmp_path)
    assert calls["n"] == 1  # same setting: zero peak_u calls
    assert r1["fields"] == r2["fields"]
    e = r1["fields"]["Cam/cam_sup"]
    B16 = B.astype("<f2").astype(float)
    bf = [_brute(B16, [tp / 400.0, (800.0 - tp) / 800.0]) for tp in tps]
    got = [x["u_peak_live"] for x in e["samples"]]
    assert max(abs(a - b) for a, b in zip(got, bf)) <= 6e-5
    assert e["peak"]["u_peak_live"] == max(got)
    # the compact block expands to the same numbers
    back = F.expand_scales(F.compact_scales(r1))
    assert json.dumps(back["fields"]) == json.dumps(r1["fields"])


def test_export_selfcheck_catches_grouping_and_partial_mirror(tmp_path):
    B = _two_basis()
    files = []
    for k in range(2):
        p = tmp_path / f"b{k}.stress.f16"
        p.write_bytes(B[k].astype("<f2").tobytes())
        files.append(p)
    vm = F.vm_of(B.sum(0))
    vmp = tmp_path / "ref.vm.f16"
    vmp.write_bytes(vm.astype("<f2").tobytes())
    ok = T.superposition_selfcheck(files, [1.0, 1.0], vmp)
    print("self-check, right tensors:", ok)
    assert ok["pass"] and ok["max_rel_err"] <= 0.005
    # wrong grouping: (xx, xy, yy, yz, zz, zx) written instead of (xx, yy, zz, xy, yz, zx)
    bad = tmp_path / "bad.stress.f16"
    bad.write_bytes(B[1][:, [0, 3, 1, 4, 2, 5]].astype("<f2").tobytes())
    with pytest.raises(T.FEError, match="self-check failed"):
        T.superposition_selfcheck([files[0], bad], [1.0, 1.0], vmp)
    # a mirror applied to one basis only
    mir = tmp_path / "mir.stress.f16"
    mir.write_bytes(T._mirror_tensor(B[1], True, False).astype("<f2").tobytes())
    with pytest.raises(T.FEError, match="self-check failed"):
        T.superposition_selfcheck([files[0], mir], [1.0, 1.0], vmp)
    # mirroring every basis the same way keeps vM: y flips xy and yz, z flips yz and zx
    m = T._mirror_tensor(np.arange(12.0).reshape(2, 6), True, True)
    assert m[0].tolist() == [0, 1, 2, -3, 4, -5]


@pytest.mark.parametrize("display_mesh", [True, False])
def test_export_real_study_two_half_bases(tmp_path, display_mesh):
    """Exporter on a cached solve (MidPlateV2, key 37470a4bc8f237a4): two basis entries pointing at the same study with
    ref_weight 0.5 each must reproduce the exported field (self-check passes, tensor metadata written), and the live
    peak at the reference weights equals the highest kept vertex of the exported u within float16 rounding."""
    from tools.fe import api as fe_api

    try:
        r0 = fe_api.load("37470a4bc8f237a4")
    except Exception as exc:  # pragma: no cover - cache missing on this PC
        pytest.skip(f"FE cache not available: {exc}")
    out_dir = tmp_path / "SliderBody_MidPlateV2"
    sc = {"mode": "superposition", "valid_u_max": 1.0, "basis": [
        {"channel": "Tp_N", "ref_load_N": 100.0, "fe_key": "37470a4bc8f237a4", "ref_weight": 0.5},
        {"channel": "Ts_N", "ref_load_N": 100.0, "fe_key": "37470a4bc8f237a4", "ref_weight": 0.5, "signed": True},
    ]}
    meta = T.map_to_twin(r0, "SliderBody_MidPlateV2#1", load_case="sup", load="synthetic two-basis check",
                         allowable=455.0, out_dir=out_dir, quiet=True, scaling=sc, display_mesh=display_mesh,
                         mesh_set="px2_2026-12-17")  # TWIN-MESH-1220: the set 37470a4b was solved on (pin D moved 12-20)
    assert meta["tensor_order"] == ["xx", "yy", "zz", "xy", "yz", "zx"] and meta["tensor_units"] == "MPa"
    chk = meta["scaling"]["selfcheck"]
    print(f"display_mesh={display_mesh}: self-check {chk}")
    assert chk["pass"] and chk["max_rel_err"] <= 0.005
    assert all(b.get("tensor_f16") for b in meta["scaling"]["basis"])
    assert bool(meta.get("display_mesh")) == display_mesh
    e = F.evaluate_field_scale(meta, _loads(50.0, 50.0), part_dir=out_dir)
    ufile = meta["files"]["dmesh_u"] if display_mesh else meta["files"]["u"]
    u = np.fromfile(out_dir / ufile, dtype="<f2").astype(float)
    keep = np.ones(len(u), bool)
    for nc in (meta.get("dmesh_not_converged") if display_mesh else meta.get("not_converged")) or []:
        keep[nc.get("vertices") or []] = False
    print(f"  live peak at the reference weights {e['u_peak_live']} vs exported u max {u[keep].max():.4f}")
    assert e["status"] in ("scaled", "past_yield")
    assert abs(e["u_peak_live"] - u[keep].max()) <= 0.005 * u[keep].max() + 2e-4
