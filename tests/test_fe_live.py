"""FE-LIVE backend tests: compact/expand lossless JSON round trip, shot answer integration,
zero re-parse/recompute on cached hits, field signature invalidation, kept gzip wire bytes, and ?k= cache headers.
"""

from __future__ import annotations

import gzip
import json
import re
import shutil
import time

import pytest
from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.twin import fe_fields as F
from px2_twin.twin import service as svc
from px2_twin.twin.effort_timeline import sample_loads


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers"))
    s.warm("p2_pick")
    return s


@pytest.fixture(scope="module")
def client(service):
    mp = pytest.MonkeyPatch()
    mp.setattr(svc, "SERVICE", service)
    yield TestClient(app)
    mp.undo()


def _make_15_fields(base_dir, payload):
    chans = sorted({c for s in payload["samples"] for c in sample_loads(s)})
    meta0 = json.loads(
        (F.FE_FIELDS_DIR / "SliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8")
    )
    if base_dir.exists():
        shutil.rmtree(base_dir)
    for i in range(15):
        m = json.loads(json.dumps(meta0))
        m["part"] = f"Part{i:02d}#1"
        if i < 3:
            m["scaling"] = {
                "mode": "superposition",
                "valid_u_max": 1.0,
                "basis": [
                    {"channel": chans[(3 * i + k) % len(chans)], "ref_load_N": 400.0 + 100 * k}
                    for k in range(3)
                ],
            }
        elif i == 3:
            m["scaling"] = {
                "mode": "linear",
                "channel": chans[i % len(chans)],
                "ref_load_N": 20.0,
                "valid_u_max": 1.0,
            }
        elif i == 4:
            m["scales_linearly"] = False
        elif i == 5:
            m.pop("scaling")
        else:
            m["scaling"] = {
                "mode": "linear",
                "channel": chans[i % len(chans)],
                "ref_load_N": 150.32328416916684,
                "ratio_check": {"other_channel": chans[(i + 5) % len(chans)], "ref_ratio": 0.08, "tol": 0.15},
                "valid_u_max": 1.0,
            }
        d = base_dir / f"Part{i:02d}"
        d.mkdir(parents=True)
        (d / "case.json").write_text(json.dumps(m), encoding="utf-8", newline="\n")


def test_compact_expand_json_identity_real_and_15_fields(service, tmp_path):
    payload = json.loads(
        service.timeline("p2_pick", bolt_gr=250, ea_kN=300, n=241, ringdown=True, smooth=True)
    )

    # 1. Real field set
    full_real = F.compute_fe_scales(payload, build="p2_pick")
    block_real = F.compact_scales(full_real)
    assert block_real["format"] == "px2.fe_scales" and block_real["version"] == "1.0"
    back_real = F.expand_scales(block_real)
    full_real_txt = json.dumps({k: full_real[k] for k in ("mesh_set", "glb_sha256", "n_samples", "fields")})
    back_real_txt = json.dumps(back_real)
    assert full_real_txt == back_real_txt

    # 2. Generated 15-field set covering all 6 statuses + multi-load superposition
    base15 = tmp_path / "fields15"
    _make_15_fields(base15, payload)
    full_15 = F.compute_fe_scales(payload, build="p2_pick", base_dir=base15)
    statuses = {s["status"] for e in full_15["fields"].values() for s in e["samples"]}
    assert {"exact", "scaled", "no_load", "not_scalable", "ratio_drift", "past_yield"} <= statuses
    block_15 = F.compact_scales(full_15)
    back_15 = F.expand_scales(block_15)
    full_15_txt = json.dumps({k: full_15[k] for k in ("mesh_set", "glb_sha256", "n_samples", "fields")})
    back_15_txt = json.dumps(back_15)
    assert full_15_txt == back_15_txt

    # 3. Missing key vs None value, and int vs float vs bool preservation
    rows = [
        {"a": 1, "b": None, "s": "x", "flag": True},
        {"a": 1, "s": "y", "flag": 1, "w": [0.5, 0.25]},
        {"a": 1, "b": 2.0, "s": "x", "flag": 1.0, "w": [1.0, 0.0]},
    ]
    round_trip = F.expand(F.transpose(rows))
    assert round_trip == rows
    assert json.dumps(round_trip) == json.dumps(rows)


def test_shot_answer_with_fe_and_effort(client):
    base_req = {"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241, "ringdown": True, "smooth": True}
    r_plain = client.post("/api/twin/timeline", json={**base_req})
    r_fe = client.post("/api/twin/timeline", json={**base_req, "fe": True})
    r_eff = client.post("/api/twin/timeline", json={**base_req, "effort": True})
    r_both = client.post("/api/twin/timeline", json={**base_req, "effort": True, "fe": True})
    assert r_plain.status_code == 200 and r_fe.status_code == 200
    assert r_eff.status_code == 200 and r_both.status_code == 200

    p_plain = r_plain.json()
    p_fe = r_fe.json()
    p_eff = r_eff.json()
    p_both = r_both.json()

    assert set(p_fe.keys()) - set(p_plain.keys()) == {"fe_scales"}
    assert set(p_plain.keys()) - set(p_fe.keys()) == set()
    for k in p_plain:
        if k != "cache":
            assert p_fe[k] == p_plain[k]

    assert set(p_both.keys()) - set(p_eff.keys()) == {"fe_scales"}
    assert p_both["effort"] == p_eff["effort"]
    assert p_both["fe_scales"] == p_fe["fe_scales"]

    # FE-MOVE: shot answer's fe_scales block carries pins for MidPlateV2 at the 79 active draw/latch samples,
    # status no_load outside them, and expands to the same numbers as /api/fe_fields/scale
    expanded = F.expand_scales(p_fe["fe_scales"])
    for fid in (
        "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075",
        "MirrorSliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075",
    ):
        assert fid in expanded["fields"]
        samp_entries = expanded["fields"][fid]["samples"]
        live_rows = [s for s in samp_entries if s.get("pins")]
        noload_rows = [s for s in samp_entries if not s.get("pins")]
        assert len(live_rows) == 79
        assert all(s["status"] in ("scaled", "past_yield") and s["scale"] == 1.0 for s in live_rows)
        assert all(s["status"] == "no_load" and s["pins"] == [] for s in noload_rows)
        assert expanded["fields"][fid]["peak"]["pins"]

    # /api/fe_fields/scale default vs compact=True
    r_sc_full = client.post("/api/fe_fields/scale", json={**base_req, "include_samples": True})
    r_sc_comp = client.post("/api/fe_fields/scale", json={**base_req, "include_samples": True, "compact": True})
    assert r_sc_full.status_code == 200 and r_sc_comp.status_code == 200
    assert r_sc_comp.json() == F.compact_scales(r_sc_full.json())


def test_second_request_zero_json_loads_and_zero_recomputes(service, monkeypatch):
    # First request warms memory caches for bolt_gr=275
    service.timeline("p2_pick", bolt_gr=275, effort=True, fe=True)
    service.timeline_gz("p2_pick", bolt_gr=275, effort=True, fe=True)

    loads_calls = 0
    fe_calls = 0
    eff_calls = 0
    gz_calls = 0

    orig_loads = json.loads
    orig_fe = F.compute_fe_scales
    orig_gz = F.gz_hit_body
    from px2_twin.twin import effort_timeline as et

    orig_eff = et.effort_block

    def count_loads(s, *a, **kw):
        nonlocal loads_calls
        if isinstance(s, (str, bytes, bytearray)) and len(s) > 100_000:
            loads_calls += 1
        return orig_loads(s, *a, **kw)

    def count_fe(*a, **kw):
        nonlocal fe_calls
        fe_calls += 1
        return orig_fe(*a, **kw)

    def count_eff(*a, **kw):
        nonlocal eff_calls
        eff_calls += 1
        return orig_eff(*a, **kw)

    def count_gz(*a, **kw):
        nonlocal gz_calls
        gz_calls += 1
        return orig_gz(*a, **kw)

    monkeypatch.setattr(json, "loads", count_loads)
    monkeypatch.setattr(F, "compute_fe_scales", count_fe)
    monkeypatch.setattr(et, "effort_block", count_eff)
    monkeypatch.setattr(svc, "gz_hit_body", count_gz)

    ans = service.timeline("p2_pick", bolt_gr=275, effort=True, fe=True)
    gz = service.timeline_gz("p2_pick", bolt_gr=275, effort=True, fe=True)
    assert isinstance(ans, str) and isinstance(gz, bytes)
    assert loads_calls == 0
    assert fe_calls == 0
    assert eff_calls == 0
    assert gz_calls == 0


def test_rewriting_field_json_invalidates_signature_and_block(service, tmp_path, monkeypatch):
    fe_copy = tmp_path / "fe_fields"
    shutil.copytree(F.FE_FIELDS_DIR, fe_copy)
    monkeypatch.setattr(F, "FE_FIELDS_DIR", fe_copy)
    F.clear_fields_signature_cache()

    a = json.loads(service.timeline("p2_pick", bolt_gr=250, fe=True))
    gz_a = service.timeline_gz("p2_pick", bolt_gr=250, fe=True)

    # Rewrite one field .json with a different ref_load_N
    # FE-LIVE-TEST-1220: rewrite the json the p2_pick build actually reads (a mesh-set variant since TWIN-FE-PICK),
    # found through the build's own lookup (discover_fe_fields -> meta_rel, as compute_fe_scales does), not a
    # hard-coded path. Housekeeping under Gabriel's 12-12 rule: "You can change stuff like that if it doesn't
    # change the safety/intent of the project". Every assertion below is unchanged; the lookup
    # runs before sig_before so it never eats into the 1 s signature memo checked below.
    fid = "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"
    summ = next(s for s in F.discover_fe_fields(build="p2_pick", base_dir=fe_copy)["fields"] if s["id"] == fid)
    jp = fe_copy / summ["meta_rel"] if summ.get("meta_rel") else fe_copy / summ["part_dir"] / f"{summ['case_id']}.json"
    sig_before = F.fields_signature(fe_copy, a["fe_scales"]["glb_sha256"])
    meta = json.loads(jp.read_text(encoding="utf-8"))
    meta["scaling"]["ref_load_N"] = 999.0
    jp.write_text(json.dumps(meta), encoding="utf-8", newline="\n")

    # Within 1s memo, signature stays cached; clearing the memo picks up the rewrite
    sig_cached = F.fields_signature(fe_copy, a["fe_scales"]["glb_sha256"])
    assert sig_cached == sig_before
    F.clear_fields_signature_cache()
    sig_fresh = F.fields_signature(fe_copy, a["fe_scales"]["glb_sha256"])
    assert sig_fresh != sig_before

    b = json.loads(service.timeline("p2_pick", bolt_gr=250, fe=True))
    gz_b = service.timeline_gz("p2_pick", bolt_gr=250, fe=True)
    assert b["fe_scales"] != a["fe_scales"]
    assert gz_b != gz_a
    assert b["fe_scales"]["fields"][fid]["peak"]["ref_load_N"] == 999.0


def test_timeline_gz_and_wire_bytes(client, service, monkeypatch):
    # Cold setting: timeline_gz computes the answer, does NOT call gz_hit_body, and returns None
    gz_calls = 0
    orig_gz = F.gz_hit_body

    def count_gz(*a, **kw):
        nonlocal gz_calls
        gz_calls += 1
        return orig_gz(*a, **kw)

    monkeypatch.setattr(svc, "gz_hit_body", count_gz)
    cold = service.timeline_gz("p2_pick", bolt_gr=311, effort=True, fe=True)
    assert cold is None
    assert gz_calls == 0

    # Two hits in a row: first hit builds kept bytes, second returns the exact same bytes object
    gz1 = service.timeline_gz("p2_pick", bolt_gr=311, effort=True, fe=True)
    gz2 = service.timeline_gz("p2_pick", bolt_gr=311, effort=True, fe=True)
    assert isinstance(gz1, bytes) and gz1 == gz2 and gz1 is gz2
    assert gz_calls == 1
    monkeypatch.undo()

    # Unpacked equals plain answer except the cache field
    plain_text = service.timeline("p2_pick", bolt_gr=311, effort=True, fe=True)
    unpacked = json.loads(gzip.decompress(gz1))
    plain = json.loads(plain_text)
    assert unpacked["cache"]["status"] == "hit (memory)"
    assert {k: v for k, v in unpacked.items() if k != "cache"} == {k: v for k, v in plain.items() if k != "cache"}

    # Disk hit on a fresh TwinService builds kept gzip bytes
    other = svc.TwinService(answer_dir=service.answer_dir)
    other._builds = service._builds
    gz_disk = other.timeline_gz("p2_pick", bolt_gr=311, effort=True, fe=True)
    assert isinstance(gz_disk, bytes)
    assert json.loads(gzip.decompress(gz_disk)) == unpacked

    # TestClient with Accept-Encoding: gzip receives raw kept bytes (not compressed twice)
    req_body = {"build": "p2_pick", "bolt_gr": 311, "ea_kN": 300, "n": 241, "effort": True, "fe": True}
    with client.stream("POST", "/api/twin/timeline", json=req_body, headers={"Accept-Encoding": "gzip"}) as r:
        assert r.status_code == 200
        assert r.headers.get("content-encoding") == "gzip"
        wire_bytes = b"".join(r.iter_raw())
    assert wire_bytes == gz1

    # TestClient with Accept-Encoding: identity receives plain JSON text
    r_id = client.post("/api/twin/timeline", json=req_body, headers={"Accept-Encoding": "identity"})
    assert r_id.status_code == 200
    assert r_id.headers.get("content-encoding") is None
    id_json = json.loads(r_id.text)
    assert {k: v for k, v in id_json.items() if k != "cache"} == {k: v for k, v in unpacked.items() if k != "cache"}


def test_fe_fields_cache_header_and_path_guards(client):
    cat = client.get("/api/fe_fields").json()
    assert cat["fields"]
    for f in cat["fields"]:
        for key in ("meta", "vm", "u"):
            url = f["urls"][key]
            assert re.search(r"\?k=[0-9a-f]+-[0-9a-f]+$", url), url
            r_k = client.get(url)
            assert r_k.status_code == 200
            assert r_k.headers.get("cache-control") == "public, max-age=31536000, immutable"

            base_url = url.split("?", 1)[0]
            r_no_k = client.get(base_url)
            assert r_no_k.status_code == 200
            assert "cache-control" not in {k.lower() for k in r_no_k.headers}

    # Path-traversal and archive guards still refuse with ?k= present
    for bad in (
        "../presets/cad_baseline.json?k=1",
        "%2e%2e/presets/cad_baseline.json?k=1",
        "SliderBody_MidPlateV2/_archive/L1_cocking_string_x_-138_64_as_drawn.json?k=1",
        "manifest.exe?k=1",
    ):
        r_bad = client.get(f"/api/fe_fields/{bad}")
        assert r_bad.status_code in (403, 404)


def test_multi_load_compact_answer_same_numbers(client, service, tmp_path, monkeypatch):
    """GPU-2: a generated multi-load field with basis tensors (synthetic test data) on the real p2_pick timeline: the
    compact /api/fe_fields/scale answer expands to the old form's numbers, u_peak_live is the exact peak (not
    u_ref x the largest weight) and arrives with the weights as a column."""
    payload = json.loads(service.timeline("p2_pick", bolt_gr=250, ea_kN=300, n=241, ringdown=True, smooth=True))
    chans = sorted({c for s in payload["samples"] for c in sample_loads(s)})
    live = [c for c in chans if sum(1 for s in payload["samples"] if abs(float(sample_loads(s).get(c, {}).get("value", 0.0))) > 1.0) > 20]
    assert len(live) >= 2
    rng = __import__("numpy").random.default_rng(9)
    d = tmp_path / "SynCam"
    d.mkdir(parents=True)
    basis = []
    for k in range(2):
        fn = f"sup_basis_{k}.stress.f16"
        (d / fn).write_bytes(rng.normal(0.0, 30.0, (300, 6)).astype("<f2").tobytes())
        basis.append({"channel": live[k], "ref_load_N": 100.0, "tensor_f16": fn, "signed": True})
    meta = {"format": "px2.fe_field", "version": "1.1", "part": "SynCam#1", "n_vertices": 300, "load_case": "sup",
            "case_group": "shot_peak", "allowable_MPa": 455.0, "scales_linearly": True, "label": "synthetic test data",
            "governing_peak": {"twin_u": 0.3}, "tensor_order": ["xx", "yy", "zz", "xy", "yz", "zx"], "tensor_units": "MPa",
            "scaling": {"mode": "superposition", "valid_u_max": 1.0, "basis": basis}}
    (d / "sup.json").write_text(json.dumps(meta), encoding="utf-8", newline="\n")
    (d / "sup.u.f16").write_bytes(b"\x00\x00" * 300)
    (d / "sup.vm.f16").write_bytes(b"\x00\x00" * 300)
    monkeypatch.setattr(F, "FE_FIELDS_DIR", tmp_path)
    req = {"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241, "ringdown": True, "smooth": True, "include_samples": True}
    full = client.post("/api/fe_fields/scale", json=req).json()
    comp = client.post("/api/fe_fields/scale", json={**req, "compact": True}).json()
    assert F.expand_scales(comp)["fields"] == full["fields"]
    e = full["fields"]["SynCam/sup"]
    t = comp["fields"]["SynCam/sup"]["samples_t"]
    assert "weights" in t["cols"] and "u_peak_live" in t["cols"]
    rows = [s for s in e["samples"] if s["status"] in ("scaled", "past_yield")]
    assert len(rows) > 20
    assert any(abs(s["u_peak_live"] - 0.3 * max(abs(w) for w in s["weights"])) > 1e-3 for s in rows)
