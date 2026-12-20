"""TWIN-FE-PICK: the builds drawn on px2_2026-12-14 (p2_pick, p2_pick_strbal) show FE fields exported on that mesh set,
the design build p2_sized keeps the main export (px2_2026-12-20 since TWIN-MESH-1220), and a field is never shown on a mesh it was not
mapped onto (each variant carries its set's current px2.glb hash, checked at discovery)."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from px2_twin.twin.fe_fields import FE_FIELDS_DIR, MESHES_DIR, discover_fe_fields


def _glb_sha(ms: str) -> str:
    return hashlib.sha256((MESHES_DIR / ms / "px2.glb").read_bytes()).hexdigest()


def test_no_field_stale_on_p2_pick_that_is_fresh_on_p2_sized():
    pick, sized = discover_fe_fields(build="p2_pick"), discover_fe_fields(build="p2_sized")
    assert pick["mesh_set"] == "px2_2026-12-14" and sized["mesh_set"] == "px2_2026-12-20"
    fresh_sized = {f["id"] for f in sized["fields"] if not f["stale"]}
    stale_pick = {f["id"] for f in pick["fields"] if f["stale"]}
    # TEMPORARY (TWIN-MESH-1220, coordinator 12-20 06:55: option (b) under Gabriel's 12-16 temporary-measures rule; owner
    # FE-SEAR-1219, which restores >= 91): the sear field stays on its 12-17 export, stale on p2_sized, so 90 of 91 are fresh.
    assert len(fresh_sized) >= 90 and not (stale_pick & fresh_sized), sorted(stale_pick & fresh_sized)
    sha14 = _glb_sha("px2_2026-12-14")
    for f in pick["fields"]:
        assert f["glb_sha256"] == sha14 and f["mesh_set"] == "px2_2026-12-14", f["id"]
        assert f.get("meta_rel", "").startswith(f"{f['part_dir']}/px2_2026-12-14/"), f["id"]
        meta = json.loads((FE_FIELDS_DIR / f["meta_rel"]).read_text(encoding="utf-8"))
        assert meta["n_vertices"] == f["n_vertices"] and (FE_FIELDS_DIR / f["meta_rel"]).parent.joinpath(
            meta["files"]["vm"]).stat().st_size == 2 * meta["n_vertices"], f["id"]
    # p2_sized reads the main export only, as before
    assert all("meta_rel" not in f and "mesh_set_variant" not in f for f in sized["fields"])


def test_variant_needs_the_active_mesh_hash_and_keeps_its_own_accuracy(tmp_path):
    src = FE_FIELDS_DIR / "Sear"
    dst = tmp_path / "Sear"
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_*"))
    cat = discover_fe_fields(build="p2_pick", base_dir=tmp_path)
    (f,) = cat["fields"]
    # 12-14 sear = the sear FE-TRIG solved: no "made on the earlier sear" tag there (that tag is p2_sized's)
    assert f["stale"] is False and "accuracy" not in f and f["fe_key"].startswith("5a451636")
    assert "accuracy" in discover_fe_fields(build="p2_sized", base_dir=FE_FIELDS_DIR)["parts"]["Sear#1"][0]
    vj = dst / "px2_2026-12-14" / "L2_latched_600N_mu030_4140.json"
    meta = json.loads(vj.read_text(encoding="utf-8"))
    meta["glb_sha256"] = "0" * 64
    vj.write_text(json.dumps(meta), encoding="utf-8", newline="\n")
    (f,) = discover_fe_fields(build="p2_pick", base_dir=tmp_path)["fields"]
    assert f["stale"] is True and "meta_rel" not in f
