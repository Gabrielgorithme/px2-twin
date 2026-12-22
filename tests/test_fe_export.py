"""FE-EXPORT: every registered FE study has a non-stale twin field on the default mesh set (no solving).

The default mesh set is the p2_pick build's in px2_twin/web/3d/meshes/index.json (px2_2026-12-12 since FE-1212, px2_2026-12-07_final since
FE-EXPORT). For every target of every manifest entry (manifest.json + manifest.d/*.json, mirror_parts included):
the field JSON exists, carries the set's glb_sha256 and the entry's fe_key, lists max_vertex_to_fe_mm, its value
files exist with one value per twin vertex, and the display mesh named by the field exists on the same GLB.
"""

from __future__ import annotations

import functools
import json
import re

import numpy as np
import pytest

from tools.fe import api as fe_api
from tools.fe import twin

FINAL = "px2_2026-12-22"  # CAD-RESYNC-NEXT: p2_sized on the 12-22 CAD set; CAD-RESYNC-1220: p2_sized on the 12-21 CAD set (housekeeping, Gabriel 12-12); TWIN-MESH-1220: 12-20; LIMB-TWIN 12-17: 12-17; TWIN-MESH 12-15: 12-14


@functools.lru_cache(maxsize=4)
def _loaded(key):
    return fe_api.load(key)


def _targets():
    out = []
    for e in twin.manifest_entries():
        name = re.sub(r"[^\w\-]+", "_", e["load_case"]).strip("_")
        parts = [e["part"]] + [m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])]
        out += [(e, p, name) for p in parts]
    return out


def test_default_mesh_set_is_the_final_cad():
    assert twin.mesh_set_info()["id"] == FINAL


@pytest.mark.parametrize("entry,part,name", _targets(), ids=lambda v: v if isinstance(v, str) else "")
def test_every_manifest_target_has_a_non_stale_field(entry, part, name):
    ms = twin.mesh_set_info()
    d = twin.FIELDS / twin._safe(part)
    jp = d / f"{name}.json"
    assert jp.is_file(), f"no field for {part} / {entry['load_case']}"
    meta = json.loads(jp.read_text(encoding="utf-8"))
    # TWIN-MESH (Decision 15): "twin_part" is the twin node of a renumbered occurrence; the folder keeps the solve name
    node = entry.get("twin_part", part) if part == entry["part"] else part
    assert meta["version"] == "1.1" and meta["part"] == node
    assert meta["mesh_set"] == ms["id"] and meta["glb_sha256"] == ms["glb_sha256"], "stale: mapped on another GLB"
    assert meta["load_case"] == entry["load_case"]
    if not entry.get("beam_field"):
        assert meta["fe_key"] == entry["fe_key"]
    # FE-LIMB beam fields have no FE nodes: their vertex-to-model distance is the pose offset of the beam line
    dist_key = "pose_offset_max_mm" if entry.get("beam_field") else "max_vertex_to_fe_mm"
    assert isinstance(meta["check"][dist_key], (int, float))
    n = meta["n_vertices"]
    for k in ("vm", "u"):
        assert (d / meta["files"][k]).stat().st_size == 2 * n
    vm = np.frombuffer((d / meta["files"]["vm"]).read_bytes(), "<f2")
    assert np.isfinite(vm).all()
    # the exporter's own up-to-date test (what export-all uses to skip) agrees: nothing to redo
    targets = {entry["part"]: (bool(entry.get("mirror_y", False)), entry.get("mirror_z"), float(entry.get("mirror_y0", 0.0)),
                               entry.get("translate_B"))}
    for m in entry.get("mirror_parts", []):
        targets[m if isinstance(m, str) else m["part"]] = (
            (True, None, 0.0, None) if isinstance(m, str)
            else (bool(m.get("mirror_y", False)), m.get("mirror_z"), float(m.get("mirror_y0", 0.0)), m.get("translate_B")))
    my, mz, my0, tb = targets[part]
    kw = dict(mirror_y=my, mirror_z=mz, mirror_y0=my0, translate_B=tb)
    ok = twin._is_up_to_date(d, name, node, ms, entry, entry.get("scaling"), **kw)
    if not ok and not entry.get("beam_field"):  # export_all's second test: scaling normalised on the cached result
        ok = twin._is_up_to_date(d, name, node, ms, entry, twin._normalise_scaling(_loaded(entry["fe_key"]), entry.get("scaling")), **kw)
    assert ok
    if meta.get("display_mesh"):
        dm = json.loads((d / meta["display_mesh"]).read_text(encoding="utf-8"))
        assert dm["glb_sha256"] == ms["glb_sha256"]
        assert (d / meta["files"]["dmesh_vm"]).stat().st_size == 2 * dm["n_full"]


def test_export_all_writes_nothing_and_never_solves(monkeypatch):
    def fail_solve(*_a, **_kw):
        raise AssertionError("export-all must never solve")

    monkeypatch.setattr(fe_api, "solve", fail_solve)
    res = twin.export_all(quiet=True)
    assert res["mesh_set"] == FINAL
    assert res["exported"] == [] and res["total"] == len(_targets())


def test_midplate_on_the_post_groove_study():
    for part in ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2"):
        meta = json.loads((twin.FIELDS / part / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
        assert meta["fe_key"] == "f0ecc4a2415d80c9"  # CAD-RESYNC-1220 12-21: the station study on the px2_2026-12-21 plates (37470a4b on 12-17; b7aa265e on 12-07_final)
        assert meta["display_mesh"] and meta["scaling"]["mode"] == "moving"
        assert meta["scaling"]["station_cache"] == "moving_midplate_v7"  # CAD-RESYNC-1220 (v6: 37470a4b)


def test_tensioner_and_limbclamp_sit_on_the_final_cad():
    # Temporary (coordinator 12-22, under Gabriel's 12-16 rule on temporary exemptions): the twin has his 12-22 Tensioner,
    # its fields are still solves of the shape before the slot nose. Ends by itself when TENSIONER-FIELD writes its
    # manifest entry; that task also deletes these lines.
    tensioner_waits = not (twin.FIELDS / "manifest.d" / "TENSIONER-FIELD.json").exists()
    for e in twin.manifest_entries():
        if e["part"] in ("Tensioner#1", "LimbClamp#1"):
            assert not e.get("allow_cad_mismatch")
            parts = [e["part"]] + [m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])]
            for p in parts:
                meta = json.loads((twin.FIELDS / twin._safe(p) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
                if e["part"] == "Tensioner#1" and tensioner_waits:
                    assert meta["check"]["max_vertex_to_fe_mm"] <= 2.65     # measured 2.633 mm, CAD-RESYNC-NEXT
                    continue
                assert meta["check"]["max_vertex_to_fe_mm"] <= 0.5
                assert not meta["check"].get("cad_glb_mismatch")


def test_rotate_B_placement_is_rigid_and_consistent():
    """LIMB-TWIN 12-18 (coordinator (a)): rotate_B turns the (mirrored) FE nodes about 'about', then translate_B; the
    not_converged balls given in the solve's frame land where the nodes they mask land, mirrored or not."""
    th = np.radians(1.73)
    rb = {"R": [[np.cos(th), 0.0, -np.sin(th)], [0.0, 1.0, 0.0], [np.sin(th), 0.0, np.cos(th)]], "about": [-184.6, 0.0, 20.3]}
    rot, t = twin._rotation(rb), np.array([-0.13, 0.02, 0.04])
    P = np.random.default_rng(0).normal(size=(50, 3)) * 10 + [-184.0, 1.0, 20.0]
    Q = twin._place(P, rot, t)
    assert np.allclose(twin._unplace(Q, rot, t), P, atol=1e-12)
    assert np.allclose(np.linalg.norm(Q[1:] - Q[0], axis=1), np.linalg.norm(P[1:] - P[0], axis=1), atol=1e-12)
    for my, mz, my0 in ((False, None, 0.0), (True, None, 0.0), (True, 23.4, 0.3)):
        nc = [{"at_B": P[3].tolist(), "radius_mm": 0.5}]
        moved = twin._nc_placed(nc, rot, t, my, mz, my0)[0]["at_B"]
        expect = twin._place(np.asarray([twin._mirror_pt(P[3], my, mz, my0)]), rot, t)[0]
        assert np.allclose(twin._mirror_pt(moved, my, mz, my0), expect, atol=1e-12)
    with pytest.raises(twin.FEError):
        twin._rotation({"R": [[1.0, 0.1, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], "about": [0, 0, 0]})


def test_turned_parts_are_placed_not_resolved():
    """LIMB-TWIN 12-18: the cams, NutV2 and the trigger group turned rigidly in px2_2026-12-17; their fields carry the
    manifest's rotate_B and sit on the twin part again (coinciding FE nodes and twin vertices, peak on the nearest vertex)."""
    want = {"LeftCam#1": 0.295, "MirrorLeftCam#1": 0.295, "NutV2#1": 1.730, "TriggerLeft#1": 0.800,
            "TriggerRight#1": 0.800, "TriggerReleaseBlock#1": 0.800}
    seen = set()
    for e, part, name in _targets():
        if part not in want:
            continue
        rb = twin.target_rotation(e, part)
        assert rb and abs(rb["deg"] - want[part]) < 0.002, part
        meta = json.loads((twin.FIELDS / twin._safe(part) / f"{name}.json").read_text(encoding="utf-8"))
        assert meta["rotate_B"] == rb and meta["mesh_set"] == FINAL
        c = meta["check"]
        assert not c.get("cad_glb_mismatch") and c["n_matching_points"] >= 6 and c["peak_within_one_element"]
        seen.add(part)
    assert seen == set(want)
