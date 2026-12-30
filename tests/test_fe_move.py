"""FE-MOVE tests: moving-load encoder/decoder accuracy, lite prefix, backend pin scaling, and real plate export."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.twin import fe_fields as F
from px2_twin.twin import fe_moving as MV

REPO = Path(__file__).resolve().parents[1]


def _make_synthetic_family(n_verts: int = 80, ratio: int = 8):
    """Build a 3-path synthetic family: two travelling paths (n=25, n=17) and one fixed load (n=9)."""
    rng = np.random.default_rng(17)
    x = np.linspace(0.0, 40.0, n_verts)
    y = rng.uniform(0.2, 3.0, size=n_verts)

    def path_gauss(centers: np.ndarray, sign_z: float) -> np.ndarray:
        P = np.zeros((n_verts, 6, len(centers)), dtype=np.float32)
        for j, xc in enumerate(centers):
            r2 = (x - xc) ** 2 + y ** 2
            bell = np.exp(-r2 / 3.0)
            P[:, 0, j] = 2.2 * bell + 0.1 * np.sin(0.2 * x)
            P[:, 1, j] = -0.7 * bell
            P[:, 2, j] = sign_z * 1.4 * bell
            P[:, 3, j] = 0.5 * (x - xc) * np.exp(-r2 / 4.0)
            P[:, 4, j] = 0.2 * y * bell
            P[:, 5, j] = -0.3 * sign_z * bell
        return P

    pa = path_gauss(np.linspace(2.0, 26.0, 25), +1.0)
    pb = path_gauss(np.linspace(38.0, 22.0, 17), -1.0)
    pc_one = path_gauss(np.array([15.0]), +1.0)
    pc = np.repeat(pc_one, ratio + 1, axis=2)
    return pa, pb, pc


def test_encoder_two_level_accuracy_and_lite_prefix(tmp_path):
    ratio = 8
    pa, pb, pc = _make_synthetic_family(n_verts=80, ratio=ratio)
    S_all, starts = MV.concat_paths([pa, pb, pc], ratio)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, (pa, pb, pc))]
    allow = 455.0
    max_force = 350.0
    eps = 0.005 * allow / (1.5 * max_force)

    for kw in ({"vm_check": True}, {"path_ranges": path_ranges, "w_chunk": 16, "vm_check": True}):
        enc = MV.encode_two_level(S_all, ratio, eps=eps, **kw)
        for P, o in zip((pa, pb, pc), starts):
            for j in range(P.shape[2]):
                s_dec = MV.decode(enc, float(o + j))
                comp_err = float(np.abs(s_dec - P[:, :, j]).max())
                vm_err = float(np.abs(MV.vm6(s_dec) - MV.vm6(P[:, :, j])).max())
                assert comp_err <= 2.0 * eps, f"comp_err {comp_err} > {2*eps}"
                assert vm_err <= 2.0 * eps, f"vm_err {vm_err} > {2*eps}"

        # lite prefix: truncate buffers to first n_lite vertices / n_rows_lite rows and decode identically
        n_lite = 20
        n_rows_lite = MV.count_rows_prefix(enc, n_lite)
        key, names = MV.pack_content(enc, tmp_path)
        assert key == MV.moving_content_key(enc)
        c_bytes = (tmp_path / names["coarse"]).read_bytes()
        f_bytes = (tmp_path / names["fine"]).read_bytes()
        r_bytes = (tmp_path / names["row"]).read_bytes()

        enc_lite = {
            "coarse": np.frombuffer(c_bytes[: n_lite * 2 * enc["meta"]["n_coarse"] * 4 * 2], dtype="<f2").reshape(
                (n_lite, 2 * enc["meta"]["n_coarse"], 4)
            ),
            "fine": (
                np.frombuffer(f_bytes[: n_rows_lite * 2 * enc["meta"]["window"] * 4 * 2], dtype="<f2").reshape(
                    (n_rows_lite, 2 * enc["meta"]["window"], 4)
                )
                if n_rows_lite > 0
                else np.zeros((0, 2 * enc["meta"]["window"], 4), dtype="<f2")
            ),
            "row": np.frombuffer(r_bytes[: n_lite * 4], dtype="<f4"),
            "meta": dict(enc["meta"], n_vertices=n_lite, n_rows=n_rows_lite),
        }
        pins = [(float(starts[0] + 5.25), 140.0), (float(starts[1] + 4.5), 40.0), (float(starts[2] + 2.0), 25.0)]
        u_full = MV.live_u(enc, pins, 1.0 / allow)
        u_lite = MV.live_u(enc_lite, pins, 1.0 / allow)
        assert np.array_equal(u_lite, u_full[:n_lite])


def test_fine_texture_split_round_trip_and_idempotent(tmp_path, monkeypatch):
    """FE-MOVE2: a fine texture over FINE_SPLIT_BYTES is written as fine + fine2 (rows split at ceil(n/2)), the
    lite prefix stays in the first file, the loader joins both, and a second pack writes nothing."""
    ratio = 8
    pa, pb, pc = _make_synthetic_family(n_verts=80, ratio=ratio)
    S_all, starts = MV.concat_paths([pa, pb, pc], ratio)
    eps = 0.005 * 455.0 / (1.5 * 350.0)
    enc = MV.encode_two_level(S_all, ratio, eps=eps, vm_check=True)
    fine = np.ascontiguousarray(enc["fine"])
    n_rows, row_bytes = int(fine.shape[0]), int(fine[:1].nbytes)
    monkeypatch.setattr(MV, "FINE_SPLIT_BYTES", fine.nbytes - 1)
    key, names = MV.pack_content(enc, tmp_path)
    assert key == MV.moving_content_key(enc)
    assert "fine2" in names and names["fine2"] == f"mv_{key}.fine2.rgba16f"
    k_rows = (n_rows + 1) // 2
    assert MV.fine_split_rows(n_rows, row_bytes) == k_rows
    b1, b2 = (tmp_path / names["fine"]).read_bytes(), (tmp_path / names["fine2"]).read_bytes()
    assert len(b1) == k_rows * row_bytes and b1 + b2 == fine.tobytes()
    assert MV.count_rows_prefix(enc, 20) <= k_rows
    axis = {k: int(v) for k, v in enc["meta"].items() if k in ("n_coarse", "window", "n_rows", "ratio", "n_fine", "max_windows")}
    back = MV.load_moving_encoded(tmp_path / names["coarse"], tmp_path / names["fine"], tmp_path / names["row"], axis)
    assert np.array_equal(back["fine"], fine)
    q = float(starts[1] + 3)
    assert np.array_equal(MV.decode(back, q), MV.decode(enc, q))
    mt = {n: (tmp_path / n).stat().st_mtime_ns for n in names.values()}
    time.sleep(0.02)
    assert MV.pack_content(enc, tmp_path) == (key, names)
    assert {n: (tmp_path / n).stat().st_mtime_ns for n in names.values()} == mt
    # Under the threshold: one fine file, no fine2
    monkeypatch.setattr(MV, "FINE_SPLIT_BYTES", fine.nbytes)
    _, names1 = MV.pack_content(enc, tmp_path / "one")
    assert "fine2" not in names1 and (tmp_path / "one" / names1["fine"]).read_bytes() == fine.tobytes()


def test_coarse_texture_split_round_trip(tmp_path, monkeypatch):
    """LIMB-TWIN: a coarse texture over FINE_SPLIT_BYTES is written as coarse + coarse2 (vertices split at ceil(n/2)),
    the lite vertex prefix stays in the first file, and the loader joins both (the 12-17 plates: 50.1 and 64.2 MB)."""
    ratio = 8
    pa, pb, pc = _make_synthetic_family(n_verts=80, ratio=ratio)
    S_all, starts = MV.concat_paths([pa, pb, pc], ratio)
    enc = MV.encode_two_level(S_all, ratio, eps=0.005 * 455.0 / (1.5 * 350.0), vm_check=True)
    coarse = np.ascontiguousarray(enc["coarse"])
    n_v, row_bytes = int(coarse.shape[0]), int(coarse[:1].nbytes)
    monkeypatch.setattr(MV, "FINE_SPLIT_BYTES", coarse.nbytes - 1)
    key, names = MV.pack_content(enc, tmp_path)
    assert key == MV.moving_content_key(enc) and names["coarse2"] == f"mv_{key}.coarse2.rgba16f"
    k_v = (n_v + 1) // 2
    b1, b2 = (tmp_path / names["coarse"]).read_bytes(), (tmp_path / names["coarse2"]).read_bytes()
    assert len(b1) == k_v * row_bytes and b1 + b2 == coarse.tobytes()
    axis = {k: int(v) for k, v in enc["meta"].items() if k in ("n_coarse", "window", "n_rows", "ratio", "n_fine", "max_windows")}
    back = MV.load_moving_encoded(tmp_path / names["coarse"], tmp_path / names["fine"], tmp_path / names["row"], axis)
    assert np.array_equal(back["coarse"], coarse)
    for q in (float(starts[0] + 2.5), float(starts[2] + 1)):
        assert np.array_equal(MV.decode(back, q), MV.decode(enc, q))


def test_real_moving_files_under_50mb_and_fine2_served():
    """DESIGN_LOCK: committed files stay under 50 MB; the MidPlate field's split fine texture is served whole."""
    client = TestClient(app)
    cat = client.get("/api/fe_fields").json()
    orig = next(f for f in cat["fields"] if f["id"] == "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075")
    files = orig["scaling"]["files"]
    axis = orig["scaling"]["axis"]
    sizes = {k: (F.FE_FIELDS_DIR / fn).stat().st_size for k, fn in files.items()}
    assert all(sz < 50_000_000 for sz in sizes.values()), sizes
    assert sizes["fine"] + sizes.get("fine2", 0) == axis["n_rows"] * 2 * axis["window"] * 8
    if "fine2" in files:
        assert orig["moving_urls"]["fine2"] and "?k=" in orig["moving_urls"]["fine2"]
        assert client.get(orig["moving_urls"]["fine2"]).status_code == 200
        assert axis["n_rows_lite"] * 2 * axis["window"] * 8 <= sizes["fine"]


def test_backend_moving_scale_rules_and_brute_force_peak(tmp_path):
    ratio = 8
    pa, pb, pc = _make_synthetic_family(n_verts=64, ratio=ratio)
    S_all, starts = MV.concat_paths([pa, pb, pc], ratio)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, (pa, pb, pc))]
    allow = 455.0
    eps = 0.005 * allow / (1.5 * 300.0)
    enc = MV.encode_two_level(S_all, ratio, eps=eps, path_ranges=path_ranges, w_chunk=16, vm_check=True)

    pdir = tmp_path / "TestPlate"
    _, mv_files = MV.pack_content(enc, pdir)
    n_lite = 16
    meta = {
        "format": "px2.fe_field",
        "version": "1.1",
        "part": "TestPlate#1",
        "n_vertices": 64,
        "allowable_MPa": allow,
        "scales_linearly": True,
        "governing_peak": {"twin_u": 0.25},
        "not_converged": [{"where": "corner", "vertices": [0, 1]}],
        "scaling": {
            "mode": "moving",
            "valid_u_max": 1.0,
            "ref_load_N": 100.0,
            "axis": {**enc["meta"], "n_lite": n_lite, "n_rows_lite": MV.count_rows_prefix(enc, n_lite)},
            "files": mv_files,
            "loads": [
                {
                    "id": "front_pos",
                    "force": {"scalar": "carriage_N1_N", "sign": "positive"},
                    "position": {"coord": "rear_pin_x_B", "offset_mm": 20.0},
                    "path": {"station0": starts[0], "n": pa.shape[2], "p0_mm": 2.0, "step_mm": 1.0},
                },
                {
                    "id": "rear_neg",
                    "force": {"scalar": "carriage_N2_N", "sign": "negative"},
                    "position": {"coord": "rear_pin_x_B", "offset_mm": 0.0},
                    "path": {"station0": starts[1], "n": pb.shape[2], "p0_mm": 38.0, "step_mm": -1.0},
                },
                {
                    "id": "fixed_support",
                    "force": {"scalar": "carriage_C_N", "sign": "positive"},
                    "position": None,
                    "path": {"station0": starts[2], "n": pc.shape[2], "p0_mm": 0.0, "step_mm": 0.0},
                },
            ],
        },
    }

    def sample(xR: float | None, n1: float | None, n2: float | None, c_n: float | None = None):
        scalars = {}
        if n1 is not None:
            scalars["carriage_N1_N"] = {"value": n1}
        if n2 is not None:
            scalars["carriage_N2_N"] = {"value": n2}
        if c_n is not None:
            scalars["carriage_C_N"] = {"value": c_n}
        poses = {"carriage": {"origin_B": [xR, 6.0, 0.0]}} if xR is not None else {}
        return {"coord_name": "latch_frame", "coord_value": 0.0, "scalars": scalars, "poses": poses}

    # 1. Wrong sign -> absent; out-of-range position (> 0.5 station) -> absent; no load -> no_load
    e_wrong = F.evaluate_field_scale(meta, {}, sample=sample(-18.0, -50.0, 20.0, 0.0), base_dir=tmp_path, part_dir=pdir)
    assert e_wrong["status"] == "no_load" and e_wrong["pins"] == [] and e_wrong["scale"] == 1.0
    assert e_wrong["reason"] == "no live pin load in this phase: showing the reference position"

    e_out = F.evaluate_field_scale(meta, {}, sample=sample(-25.0, 50.0, 0.0), base_dir=tmp_path, part_dir=pdir)
    assert e_out["status"] == "no_load" and e_out["pins"] == []

    # 2. Exact q at both ends + clamping within 0.5 station
    # front_pos: p = xR + 20.0; p0 = 2.0, step = 1.0 -> q=0 at xR=-18.0; q=24 at xR=6.0
    e_start = F.evaluate_field_scale(meta, {}, sample=sample(-18.2, 80.0, -10.0), base_dir=tmp_path, part_dir=pdir)
    # xR=-18.2 -> p=1.8 -> q_raw=-0.2 (clamped to starts[0]=0.0); rear p=-18.2 -> outside [38..22] -> absent
    assert len(e_start["pins"]) == 1
    assert e_start["pins"][0] == [float(starts[0]), 80.0]

    e_end = F.evaluate_field_scale(meta, {}, sample=sample(6.3, 80.0, -30.0), base_dir=tmp_path, part_dir=pdir)
    # xR=6.3 -> p=26.3 -> q_raw=24.3 (clamped to 24.0); rear xR=6.3 -> outside -> absent
    assert e_end["pins"][0] == [float(starts[0] + pa.shape[2] - 1), 80.0]

    # Exact end of path 1 (pb: p0=38.0, step=-1.0, n=17 -> p=22.0 gives q=starts[1]+16)
    e_pb_end = F.evaluate_field_scale(meta, {}, sample=sample(22.0, 0.0, -40.0), base_dir=tmp_path, part_dir=pdir)
    assert e_pb_end["pins"] == [[float(starts[1] + pb.shape[2] - 1), 40.0]]

    # 3. Brute-force numpy peak equality (with flagged vertices [0, 1] excluded)
    s_combo = sample(6.0, 75.0, None, 35.0)
    e_combo = F.evaluate_field_scale(meta, {}, sample=s_combo, base_dir=tmp_path, part_dir=pdir)
    assert e_combo["status"] == "scaled"
    assert e_combo["reason"] == "moving load: pins at the live positions"
    q_a = starts[0] + 24.0
    q_c = starts[2]
    brute_s = 75.0 * MV.decode(enc, float(q_a)) + 35.0 * MV.decode(enc, float(q_c))
    brute_u = MV.vm6(brute_s) / allow
    brute_peak = float(brute_u[2:].max())
    assert abs(e_combo["u_peak_live"] - round(brute_peak, 4)) <= 1e-6

    # 4. Past-yield guard
    e_over = F.evaluate_field_scale(meta, {}, sample=sample(0.0, 1000.0, 0.0), base_dir=tmp_path, part_dir=pdir)
    assert e_over["status"] == "past_yield" and e_over["reason"] == "linear extrapolation past yield"

    # 5. Non-moving field answers unchanged
    lin_meta = {
        "scales_linearly": True,
        "governing_peak": {"twin_u": 0.2374},
        "scaling": {"mode": "linear", "channel": "slot_front_N", "ref_load_N": 150.0, "valid_u_max": 1.0},
    }
    e_lin = F.evaluate_field_scale(lin_meta, {"slot_front_N": {"value": 300.0}})
    assert e_lin == {
        "scale": 2.0,
        "live_load_N": 300.0,
        "ref_load_N": 150.0,
        "u_peak_live": 0.4748,
        "status": "scaled",
        "reason": "linearly scaled (2.00x from 150.0 N)",
    }


def test_moving_eval_memo_repeats_and_never_stale(tmp_path):
    """Cross-request memo of moving-load evaluations: a repeat answers identically, a mutated answer does not
    leak into the cache, and a coarse file rewritten in place (same name, new mtime) is re-read, not served stale."""
    import os

    ratio = 8
    pa, pb, pc = _make_synthetic_family(n_verts=64, ratio=ratio)
    S_all, starts = MV.concat_paths([pa, pb, pc], ratio)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, (pa, pb, pc))]
    allow = 455.0
    eps = 0.005 * allow / (1.5 * 300.0)
    enc = MV.encode_two_level(S_all, ratio, eps=eps, path_ranges=path_ranges, w_chunk=16, vm_check=True)
    pdir = tmp_path / "MemoPlate"
    _, mv_files = MV.pack_content(enc, pdir)
    meta = {
        "format": "px2.fe_field",
        "version": "1.1",
        "part": "MemoPlate#1",
        "n_vertices": 64,
        "allowable_MPa": allow,
        "scales_linearly": True,
        "governing_peak": {"twin_u": 0.25},
        "scaling": {
            "mode": "moving",
            "valid_u_max": 1.0,
            "ref_load_N": 100.0,
            "axis": {**enc["meta"], "n_lite": 16, "n_rows_lite": MV.count_rows_prefix(enc, 16)},
            "files": mv_files,
            "loads": [
                {
                    "id": "front_pos",
                    "force": {"scalar": "carriage_N1_N", "sign": "positive"},
                    "position": {"coord": "rear_pin_x_B", "offset_mm": 20.0},
                    "path": {"station0": starts[0], "n": pa.shape[2], "p0_mm": 2.0, "step_mm": 1.0},
                },
            ],
        },
    }
    (pdir / "memo_case.json").write_text(json.dumps(meta), encoding="utf-8", newline="\n")

    def sample(xR: float, n1: float):
        return {"coord_name": "latch_frame", "coord_value": 0.0, "scalars": {"carriage_N1_N": {"value": n1}},
                "poses": {"carriage": {"origin_B": [xR, 6.0, 0.0]}}}

    payload = {"samples": [sample(-18.0 + 2.0 * k, 40.0 + 10.0 * k) for k in range(10)]}
    fid = "MemoPlate/memo_case"

    def peaks() -> list[float]:
        res = F.compute_fe_scales(payload, include_samples=True, base_dir=tmp_path)
        return [e["u_peak_live"] for e in res["fields"][fid]["samples"]]

    F._MV_EVAL_CACHE.clear()
    first = F.compute_fe_scales(payload, include_samples=True, base_dir=tmp_path)
    p1 = [e["u_peak_live"] for e in first["fields"][fid]["samples"]]
    assert len(F._MV_EVAL_CACHE) == 1 and max(p1) > 0.0
    first["fields"][fid]["samples"][3]["u_peak_live"] = -9.0  # mutate the answer: the cache must not see it
    assert peaks() == p1
    assert len(F._MV_EVAL_CACHE) == 1

    # Rewrite the coarse file in place at 2x (same name, same size), force a new mtime: answers must follow.
    cp = pdir / mv_files["coarse"]
    st = cp.stat()
    raw = np.fromfile(cp, dtype=np.float16)
    (raw.astype(np.float32) * 2.0).astype(np.float16).tofile(cp)
    os.utime(cp, ns=(st.st_atime_ns, st.st_mtime_ns + 10_000_000))
    p2 = peaks()
    assert len(F._MV_EVAL_CACHE) == 2
    assert p2 != p1
    F._MV_EVAL_CACHE.clear()
    assert peaks() == p2  # equal to a computation with the memo empty: nothing stale


def test_real_midplate_moving_export_shared_urls_and_check_file(tmp_path):
    client = TestClient(app)
    cat = client.get("/api/fe_fields").json()
    by_id = {f["id"]: f for f in cat["fields"]}
    orig = by_id["SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"]
    mir = by_id["MirrorSliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"]

    # Both plates share the exact same content-addressed moving texture URLs (?k= immutable)
    assert orig["scaling"]["mode"] == "moving"
    assert mir["scaling"]["mode"] == "moving"
    assert orig["moving_urls"] == mir["moving_urls"]
    assert orig["scaling"]["files"] == mir["scaling"]["files"]

    # Reference peak and self-checks unchanged
    # CAD-RESYNC-MOUNT 12-27 re-solve c0202d8c on the plate of 12-26 (PLATE-CAD). Before: f0ecc4a2 134.77 / 0.293 at the unconverged
    # groove-edge corner (2.3, 6.2, 10.7), a mesh 16 times denser there; meshed from the CAD's STEP that corner reads 49 MPa and
    # the highest judged spot is (-4.06, 6.40, 15.59). Re-recorded under Gabriel's 12-13 "Yes, if shown" (run2/lock/5_test_edits.md).
    # 12-30 (CAM-FACTOR-TEST): 71.49 -> 71.47, solve 4a44accc on the plates of 12-29 (CAD-RESYNC-BOW, plate_solve.py), same spot, u unchanged.
    assert json.loads((F.FE_FIELDS_DIR / "SliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))["fe_key"] == "4a44accc12dfc909"
    assert orig["governing_peak"]["fe_vm_MPa"] == 71.47
    assert orig["governing_peak"]["twin_vm_MPa"] == 71.47
    assert orig["governing_peak"]["twin_u"] == 0.1554
    chk = orig["scaling"]["check"]
    assert chk["max_dec_err_comp_MPa_per_N"] <= chk["limit_2eps_MPa_per_N"]
    assert chk["max_dec_err_vm_MPa_per_N"] <= chk["limit_2eps_MPa_per_N"]
    assert abs(chk["ref_peak_diff_pct"]) <= 2.0

    # Serve moving files with immutable cache header + lite Range prefix
    for mk in ("coarse", "fine", "row"):
        url = orig["moving_urls"][mk]
        r = client.get(url)
        assert r.status_code == 200
        assert r.headers.get("cache-control") == "public, max-age=31536000, immutable"

    axis = orig["scaling"]["axis"]
    c_need = axis["n_lite"] * 2 * axis["n_coarse"] * 8
    r_range = client.get(orig["moving_urls"]["coarse"], headers={"Range": f"bytes=0-{c_need - 1}"})
    assert r_range.status_code in (200, 206)
    assert len(r_range.content) >= c_need

    # _check folder is refused via API and holds 5-sample live_u verification data
    assert client.get("/api/fe_fields/SliderBody_MidPlateV2/_check/moving_5samples.f32").status_code == 403
    chk_dir = F.FE_FIELDS_DIR / "SliderBody_MidPlateV2" / "_check"
    chk_meta = json.loads((chk_dir / "moving_5samples.json").read_text(encoding="utf-8"))
    chk_u = np.fromfile(chk_dir / "moving_5samples.f32", dtype="<f4").reshape(chk_meta["n_samples"], chk_meta["n_vertices"])
    files = orig["scaling"]["files"]
    enc = MV.load_moving_encoded(
        F.FE_FIELDS_DIR / files["coarse"],
        F.FE_FIELDS_DIR / files["fine"],
        F.FE_FIELDS_DIR / files["row"],
        axis,
    )
    for k, sinfo in enumerate(chk_meta["samples"]):
        u_ref = MV.live_u(enc, [(float(q), float(f)) for q, f in sinfo["pins"]], 1.0 / orig["allowable_MPa"])
        assert np.allclose(chk_u[k], u_ref, atol=1e-6)
        assert abs(float(chk_u[k].max()) - sinfo["u_peak_live"]) < 2e-4

    # export-all twice into tmp_path using a minimal manifest (zero duplicate solves) writes nothing on second call
    from tools import fe
    from tools.fe.twin import manifest_entries
    src_manifest = {"entries": manifest_entries()}  # manifest.json + manifest.d/ (Gabriel 12-08 option a)
    mini_manifest = tmp_path / "mini_manifest.json"
    mini_manifest.write_text(json.dumps({
        "format": "px2.fe_manifest",
        "version": "1.0",
        "entries": [e for e in src_manifest["entries"] if e.get("load_case") == "L1_cocking_MID_BR_pick_7075"],
    }, indent=1), encoding="utf-8", newline="\n")
    exp_dir = tmp_path / "exp"
    r1 = fe.export_all(manifest_path=mini_manifest, out_root=exp_dir, quiet=True)
    assert len(r1["exported"]) == 2
    mv_coarse = exp_dir / files["coarse"]
    assert mv_coarse.is_file()
    mt0 = mv_coarse.stat().st_mtime_ns
    t0 = time.perf_counter()
    r2 = fe.export_all(manifest_path=mini_manifest, out_root=exp_dir, quiet=True)
    assert r2["exported"] == [] and len(r2["skipped"]) == 2
    assert mv_coarse.stat().st_mtime_ns == mt0
    assert (time.perf_counter() - t0) < 2.0

    # Real repo manifest is also already up to date (writes nothing)
    r_real = fe.export_all(quiet=True)
    assert r_real["exported"] == [] and len(r_real["skipped"]) >= 2


def test_gpu_move_catalog_inv_allow_and_check_only_endpoint():
    """GPU-MOVE: the page reads 1 / allowable from the catalog (no division in page code), and the five-sample
    server values reach the page self-check only through the check-only route (two fixed names)."""
    client = TestClient(app)
    cat = client.get("/api/fe_fields").json()
    by_id = {f["id"]: f for f in cat["fields"]}
    for fid in ("SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075", "MirrorSliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"):
        f = by_id[fid]
        assert abs(f["moving_inv_allow"] - 1.0 / f["allowable_MPa"]) < 1e-15
    assert all("moving_inv_allow" not in f for f in cat["fields"] if (f.get("scaling") or {}).get("mode") != "moving")
    chk_dir = F.FE_FIELDS_DIR / "SliderBody_MidPlateV2" / "_check"
    rj = client.get("/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json")
    rf = client.get("/api/fe_check/SliderBody_MidPlateV2/moving_5samples.f32")
    assert rj.status_code == 200 and rj.json() == json.loads((chk_dir / "moving_5samples.json").read_text(encoding="utf-8"))
    assert rf.status_code == 200 and rf.content == (chk_dir / "moving_5samples.f32").read_bytes()
    for bad in ("SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json", "_check/moving_5samples.json", "..%2F..%2Fdata/x.json"):
        assert client.get(f"/api/fe_check/{bad}").status_code in (403, 404)
    assert client.get("/api/fe_check/NoSuchPart/moving_5samples.json").status_code == 404
    assert client.get("/api/fe_fields/SliderBody_MidPlateV2/_check/moving_5samples.json").status_code == 403



def _check_list_problems(field_dir, allowable=None):
    """Why <field_dir>/_check/moving_5samples.* is not what the field beside it gives ([] = it fits). The maths of the
    page's shader on the processor (fe_moving.live_u); `allowable` replaces the field's own, to try the check itself."""
    chk = json.loads((field_dir / "_check" / "moving_5samples.json").read_text(encoding="utf-8"))
    meta = json.loads((field_dir / (chk["field_id"].split("/")[-1] + ".json")).read_text(encoding="utf-8"))
    u = np.fromfile(field_dir / "_check" / chk["file"], dtype="<f4")
    n_full = json.loads((field_dir / meta["display_mesh"]).read_text(encoding="utf-8"))["n_full"]
    if chk["n_vertices"] != n_full or u.size != chk["n_samples"] * n_full or len(chk["samples"]) != chk["n_samples"]:
        return [f"{u.size} values for {chk['n_samples']} x {chk['n_vertices']} vertices, the mesh has {n_full}"]
    names = meta["scaling"]["files"]
    paths = {k: next(p for p in (field_dir / n, field_dir.parent / n, F.FE_FIELDS_DIR / n) if p.is_file())
             for k, n in names.items()}
    enc = MV.load_moving_encoded(paths["coarse"], paths["fine"], paths["row"], meta["scaling"]["axis"])
    bad = []
    for k, s in enumerate(chk["samples"]):
        ref = MV.live_u(enc, [(float(q), float(f)) for q, f in s["pins"]], 1.0 / (allowable or meta["allowable_MPa"]))
        got = u[k * n_full:(k + 1) * n_full]
        err = float(np.abs(got - ref).max())
        if err > 1e-6 or abs(float(got.max()) - s["u_peak_live"]) >= 2e-4:
            bad.append(f"{s['name']}: off by up to {err:.2e} in u")
    return bad


def test_every_check_list_fits_its_field_without_a_browser():
    """RUN-SMOOTH 10: a field whose allowable or stations changed while its _check list did not (12-22: 455 against
    460 MPa) used to show only in the browser self-test, after two runs of 22 minutes. Every list, main and mesh-set."""
    dirs = sorted(p.parents[1] for p in F.FE_FIELDS_DIR.glob("**/_check/moving_5samples.json")
                  if "_archive" not in p.parts)
    assert len(dirs) >= 2, dirs
    for d in dirs:
        assert _check_list_problems(d) == [], f"{d}: regenerate it (px2_twin/twin/checks/fe_move_check_data.py, or tools/fe_move_check_variant.py)"
    assert _check_list_problems(dirs[0], allowable=455.0), "a list made with another allowable was not noticed"


def test_fe_check_list_keyed_on_mesh_set():
    """TOY-FE decision 17 (coordinator 12-19): /api/fe_check?mesh_set= answers the list recorded for that mesh set:
    the variant's own list (<part>/<set>/_check/), or the main list only when its field's main export is on that set;
    an unknown set is a 404 (no fallback onto another mesh's list). Each list matches its own field's display mesh."""
    client = TestClient(app)
    part = F.FE_FIELDS_DIR / "SliderBody_MidPlateV2"
    main_meta = json.loads((part / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
    main_chk = part / "_check"
    rj = client.get(f"/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json?mesh_set={main_meta['mesh_set']}")
    assert rj.status_code == 200 and rj.json() == json.loads((main_chk / "moving_5samples.json").read_text(encoding="utf-8"))
    variants = sorted(d for d in part.iterdir() if d.is_dir() and (d / "_check" / "moving_5samples.json").is_file())
    assert variants, "no mesh-set list recorded"
    for d in variants:
        vj = json.loads((d / "_check" / "moving_5samples.json").read_text(encoding="utf-8"))
        assert vj["mesh_set"] == d.name == json.loads((d / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))["mesh_set"]
        r1 = client.get(f"/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json?mesh_set={d.name}")
        r2 = client.get(f"/api/fe_check/SliderBody_MidPlateV2/moving_5samples.f32?mesh_set={d.name}")
        assert r1.status_code == 200 and r1.json() == vj
        assert r2.status_code == 200 and r2.content == (d / "_check" / "moving_5samples.f32").read_bytes()
        assert len(r2.content) == 4 * vj["n_samples"] * vj["n_vertices"]
        dm_name = json.loads((d / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))["display_mesh"]
        assert vj["n_vertices"] == json.loads((d / dm_name).read_text(encoding="utf-8"))["n_full"]
        assert client.get(f"/api/fe_fields/SliderBody_MidPlateV2/{d.name}/_check/moving_5samples.json").status_code == 403
    assert client.get("/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json?mesh_set=px2_1999-01-01").status_code == 404
    for bad in ("..", "_check", "a/b", ""):
        assert client.get("/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json", params={"mesh_set": bad}).status_code in (403, 404)


def test_outplate_fixed_and_pivot_load_specs():
    """FE-MOVE3: a fixed load scaled from another load (scale, offset_N) sits at its first station; the lever pivot is
    a path in degrees driven by the derived scalars of px2_twin/twin/plate_loads (per-plate force, angle on the plate)."""
    import math

    from px2_twin.twin import plate_loads as PL

    fixed = {"id": "nut_pin", "force": {"scalar": "nut_string_N", "sign": "positive", "scale": 1.5, "offset_N": 2.0},
             "position": None, "path": {"station0": 40, "n": 9, "p0_mm": 0.0, "step_mm": 0.0}}
    assert F._moving_pins_for_sample({"loads": [fixed]}, None, {"nut_string_N": {"value": 100.0}}) == [(40.0, 152.0)]
    assert F._moving_pins_for_sample({"loads": [fixed]}, None, {}) == []

    # a sample with no hand force: the pin force on the plates is the midarm force C along u = -direction
    th = math.radians(30.0)
    P = PL.PIVOT_XZ
    J = (P[0] + 40.0, P[1] - 60.0)                               # joint below and ahead of the pivot
    Q = (J[0] + 125.0 * math.cos(th), J[1] + 125.0 * math.sin(th))
    lever = abs(math.degrees(math.atan2(J[1] - P[1], J[0] - P[0])))
    s = {"forces": [{"id": "midarm_on_carriage", "value_N": 200.0, "point_B": [Q[0], 0.0, Q[1]],
                     "direction_B": [-math.cos(th), 0.0, -math.sin(th)]}],
         "scalars": {"carriage_lever_angle_deg": {"value": lever}, "carriage_hand_N": {"value": 0.0}}}
    (fx, fz), info = PL.lever_pivot_on_plates(s)
    assert abs(info["midarm_len_mm"] - 125.0) < 1e-6
    assert abs(PL.derived_scalar(s, "lever_pivot_per_outplate_N") - 100.0) < 1e-9
    assert abs(PL.derived_scalar(s, "lever_pivot_angle_deg_B") - 30.0) < 1e-9
    piv = {"id": "lever_pivot", "force": {"scalar": "lever_pivot_per_outplate_N", "sign": "positive"},
           "position": {"coord": "lever_pivot_angle_deg_B", "offset_mm": 0.0},
           "path": {"station0": 10, "n": 49, "p0_mm": 0.0, "step_mm": 7.5}}
    (q, f), = F._moving_pins_for_sample({"loads": [piv]}, s, {})
    assert abs(q - 14.0) < 1e-9 and abs(f - 100.0) < 1e-9
    assert F._moving_pins_for_sample({"loads": [piv]}, {"scalars": {}}, {}) == []


def test_accuracy_region_passes_through(tmp_path):
    """FE-MOVE3 (coordinator 12-13, decision 13): an approximate field may say where it is approximate, as a ball in
    the part's study frame; the registry keeps a well-formed one with the tag and drops a malformed one."""
    note = "within 0.04 of the allowable here (test)"
    good = {"level": "approximate", "note": note, "region": {"center_B_mm": [-3.31, 11.5, 0.0], "radius_mm": 2.0}}
    bad = {"level": "approximate", "note": note, "region": {"center_B_mm": [1.0, 2.0], "radius_mm": 2.0}}
    (tmp_path / "manifest.json").write_text('{"entries": []}', encoding="utf-8", newline="\n")
    (tmp_path / "manifest.d").mkdir()
    ents = [{"part": "P#1", "mirror_parts": ["MirrorP#1"], "load_case": "c", "accuracy": good},
            {"part": "Q#1", "load_case": "c", "accuracy": bad}]
    (tmp_path / "manifest.d" / "T.json").write_text(json.dumps({"entries": ents}), encoding="utf-8", newline="\n")
    reg = F.registry_accuracy(tmp_path)
    want = {"level": "approximate", "note": note, "region": {"center_B_mm": [-3.31, 11.5, 0.0], "radius_mm": 2.0}}
    assert reg[("P#1", "c")] == want and reg[("MirrorP#1", "c")] == want
    assert reg[("Q#1", "c")] == {"level": "approximate", "note": note}
