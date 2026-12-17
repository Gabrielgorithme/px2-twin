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

FINAL = "px2_2026-12-17"  # LIMB-TWIN 12-17: the design build p2_sized on the 12-17 CAD set (LIMB-PATH's limb); TWIN-MESH 12-15: 12-14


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
        assert meta["fe_key"] == "b7aa265e1bdf282f"  # FE-MOVE2: 0be9d plus h 0.5 at the slot end and rear hole, h 0.25 at the front hole edges
        assert meta["display_mesh"] and meta["scaling"]["mode"] == "moving"
        assert meta["scaling"]["station_cache"] == "moving_midplate_v5"


def test_tensioner_and_limbclamp_sit_on_the_final_cad():
    for e in twin.manifest_entries():
        if e["part"] in ("Tensioner#1", "LimbClamp#1"):
            assert not e.get("allow_cad_mismatch")
            parts = [e["part"]] + [m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])]
            for p in parts:
                meta = json.loads((twin.FIELDS / twin._safe(p) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
                assert meta["check"]["max_vertex_to_fe_mm"] <= 0.5
                assert not meta["check"].get("cad_glb_mismatch")
