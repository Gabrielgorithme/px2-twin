"""Read-only FE field discovery, path validation, and live parameter scaling for the 3D twin.

No physics here (TWIN-PLAN 3.2): reads pre-baked CalculiX fields from ``data/fe_fields/`` and computes scalar /
superposition scaling factors from the twin timeline's simulated load channels (``effort_timeline.sample_loads`` and
``point_loads``), enforcing honesty guards for nonlinear studies, extrapolation past yield, load-ratio drift, and
stale GLB hashes.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import threading
import time
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.allowables import FATIGUE_7075_25K_MPA
from px2_twin.core.paths import DATA_DIR, WEB_DIR
from px2_twin.twin.defaults import DEFAULT_BUILD
from px2_twin.twin.effort_timeline import point_loads, sample_loads
from px2_twin.twin.fe_light import light_accuracy
from px2_twin.twin.fe_moving import live_u, live_u_peaks, load_moving_encoded
from px2_twin.twin.plate_loads import DERIVED as DERIVED_SCALARS, derived_scalar

FE_FIELDS_DIR = DATA_DIR / "fe_fields"


@lru_cache(maxsize=1)
def _display_allowables() -> dict[str, tuple[float, float, str]]:
    """TWIN-GAB4: {effort row id: (allowable, display_allowable, basis)} of the effort rows with a display-only
    allowable (the limbs' 0.78 %, Gabriel 12-10). An FE field whose allowable cites that row ("rows.json <id>") is
    coloured on the display allowable: the server sends u_display_factor = allowable / display_allowable."""
    from px2_twin.effort.model import all_rows

    return {r["id"]: (float(r["allowable"]), float(r["display_allowable"]), r.get("display_basis") or "")
            for r in all_rows() if r.get("display_allowable") and r.get("allowable")}


def display_factor(meta: dict) -> tuple[float, str, float] | None:
    """(u_display_factor, note, display allowable %) for a field whose allowable_name cites an effort row with a display allowable."""
    name = str(meta.get("allowable_name") or "")
    for rid, (al, da, basis) in _display_allowables().items():
        if f"rows.json {rid}" in name:
            return al / da, f"colour on the display allowable {da:g} % (strain / {da:g} %), {basis}", da
    return None
MESHES_DIR = WEB_DIR / "3d" / "meshes"
ALLOWED_SUFFIXES = {".json", ".f16", ".f32", ".u16", ".u32", ".rgba16f"}


@lru_cache(maxsize=8)
def _glb_sha256(glb_path: str) -> str:
    return hashlib.sha256(Path(glb_path).read_bytes()).hexdigest()


def active_mesh_info(mesh_set: str | None = None, build: str | None = None) -> dict[str, str | None]:
    """Return active mesh_set id and its px2.glb SHA-256 (matching tools/fe/twin.py mesh_set_info)."""
    idx_path = MESHES_DIR / "index.json"
    if not idx_path.exists():
        return {"mesh_set": mesh_set, "glb_sha256": None}
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    ms = mesh_set or idx.get("builds", {}).get(build or DEFAULT_BUILD) or idx.get("default")
    glb = MESHES_DIR / str(ms) / "px2.glb"
    if not glb.exists():
        return {"mesh_set": ms, "glb_sha256": None}
    return {"mesh_set": ms, "glb_sha256": _glb_sha256(str(glb))}


def resolve_fe_field_path(rel_path: str, base_dir: Path | None = None) -> Path:
    """Resolve a relative path strictly inside ``data/fe_fields/``, refusing traversal or hidden/archive dirs.

    Raises PermissionError for paths outside ``data/fe_fields/`` or disallowed targets, and FileNotFoundError if the
    file does not exist.
    """
    base = Path(base_dir or FE_FIELDS_DIR).resolve()
    raw = str(rel_path or "")
    if not raw or "\x00" in raw or "\\" in raw or raw.startswith("/") or ":" in raw:
        raise PermissionError(f"path outside data/fe_fields refused: {rel_path!r}")
    parts = [p for p in raw.split("/") if p != ""]
    if not parts or any(p in (".", "..") or p.startswith("_") or p.startswith(".") for p in parts):
        raise PermissionError(f"path outside data/fe_fields refused: {rel_path!r}")
    target = (base / Path(*parts)).resolve()
    if not target.is_relative_to(base) or target == base:
        raise PermissionError(f"path outside data/fe_fields refused: {rel_path!r}")
    if target.suffix.lower() not in ALLOWED_SUFFIXES:
        raise PermissionError(f"unsupported FE field file type: {target.suffix!r}")
    if not target.is_file():
        raise FileNotFoundError(f"FE field file not found: {rel_path}")
    return target


def _url_with_k(part_dir: Path, filename: str) -> str:
    url = f"/api/fe_fields/{part_dir.name}/{filename}"
    try:
        st = (part_dir / filename).stat()
    except OSError:
        return url
    return f"{url}?k={st.st_size:x}-{st.st_mtime_ns:x}"


def _url_with_k_rel(base_dir: Path, rel_path: str) -> str:
    url = f"/api/fe_fields/{rel_path}"
    try:
        st = (base_dir / rel_path).stat()
    except OSError:
        return url
    return f"{url}?k={st.st_size:x}-{st.st_mtime_ns:x}"


def _resolve_moving_file(part_dir: Path, base_dir: Path, filename: str, rel_dir: str | None = None) -> tuple[Path, str]:
    p_local = part_dir / filename
    if p_local.is_file():
        return p_local, f"{rel_dir or part_dir.name}/{filename}"
    return base_dir / filename, filename


def mesh_set_variant(part_dir: Path, stem: str, mesh_set: str | None, glb_sha256: str | None) -> tuple[Path, dict] | None:
    """TWIN-FE-PICK: the export of this field made ON ``mesh_set`` (``<part_dir>/<mesh_set>/<stem>.json``, written by
    ``tools/fe/meshset_fields.py``), when it carries that set's current px2.glb hash; else None. The main field is
    mapped onto the design build's set only (LIMB-TWIN decision 15); the builds drawn on another set read this one."""
    if not mesh_set or not glb_sha256 or mesh_set.startswith(("_", ".")):
        return None
    jp = part_dir / mesh_set / f"{stem}.json"
    if not jp.is_file():
        return None
    try:
        meta = json.loads(jp.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
    if meta.get("format") != "px2.fe_field" or meta.get("glb_sha256") != glb_sha256 or meta.get("mesh_set") != mesh_set:
        return None
    return jp, meta


def mesh_set_own(part_dir: Path, mesh_set: str | None, glb_sha256: str | None) -> list[Path]:
    """TENSIONER-FIELD's gap (12-23): the main names of a part's fields that exist on ``mesh_set`` only
    (``<part_dir>/<mesh_set>/<stem>.json`` with no main ``<stem>.json``), as main paths. When a part is redrawn, its
    new studies replace the main fields under new names; the builds drawn on an older set keep the old shape and its own
    fields. Nothing here when the set's hash or format does not match (``mesh_set_variant``)."""
    if not mesh_set or not (part_dir / mesh_set).is_dir():
        return []
    stems = (p.stem for p in sorted((part_dir / mesh_set).glob("*.json")) if not p.name.startswith(("_", ".")))
    return [part_dir / f"{s}.json" for s in stems
            if not (part_dir / f"{s}.json").exists() and mesh_set_variant(part_dir, s, mesh_set, glb_sha256)]


def _accuracy_region(reg: Any) -> dict[str, Any] | None:
    """FE-MOVE3: the optional place an approximate field is approximate, ``{"center_B_mm": [x, y, z], "radius_mm": r}``
    in the study frame of the entry's part (frame B; a mirror part carries the same corner mirrored). Kept only when
    well formed; the plain-language note says the same in words."""
    if not isinstance(reg, dict):
        return None
    c, r = reg.get("center_B_mm"), reg.get("radius_mm")
    try:
        c = [float(v) for v in c]
        r = float(r)
    except (TypeError, ValueError):
        return None
    if len(c) != 3 or not r > 0:
        return None
    return {"center_B_mm": c, "radius_mm": r}


def registry_accuracy(base_dir: Path | None = None) -> dict[tuple[str, str], dict[str, Any]]:
    """VIEW-BLACK: ``(part, load_case) -> {"level", "note"}`` for every registered study whose manifest entry carries
    ``"accuracy"`` (DESIGN_LOCK: a field Gabriel lets in despite a failed accuracy check), read from ``manifest.json``
    and ``manifest.d/*.json`` (tools/fe/twin.py ``manifest_entries`` format), mirror parts included. Tolerant: an
    unreadable file is skipped (the exporter is the one that refuses bad registries)."""
    base = Path(base_dir or FE_FIELDS_DIR)
    files = [base / "manifest.json"]
    d = base / "manifest.d"
    if d.is_dir():
        files += sorted(d.glob("*.json"))
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if not isinstance(data, dict):
            continue
        for e in data.get("entries", [data] if "part" in data else []):
            acc = e.get("accuracy") if isinstance(e, dict) else None
            if not isinstance(acc, dict) or not acc.get("level"):
                continue
            tag = {"level": str(acc["level"]), "note": str(acc.get("note", ""))}
            reg = _accuracy_region(acc.get("region"))
            if reg:
                tag["region"] = reg
            for part in [e.get("part"), *(e.get("mirror_parts") or [])]:
                if isinstance(part, dict):  # dict form {part, mirror_y, mirror_z} (tools/fe/twin.py, LimbClamp entry)
                    part = part.get("part")
                if isinstance(part, str) and part and e.get("load_case"):
                    out[(part, e["load_case"])] = tag
    # TRIGGER-FIELD: a field solved on an older shape of its part (tools/fe/field_shape.py) says so in the same quiet mark
    try:
        shapes = json.loads((base / "field_shapes.json").read_text(encoding="utf-8")).get("rows", [])
    except (ValueError, OSError):
        shapes = []
    for r in shapes:
        if r.get("older"):
            k = (r["part"], r["load_case"])
            was = out.get(k)
            note = str(r["older"].get("note", ""))
            out[k] = {**(was or {}), "level": "older shape", "note": f"{note}. {was['note']}" if was and was["note"] else note}
    return out


def judged_notes() -> dict[str, dict[str, str]]:
    """TWIN-HONEST: {CAD product: {"level", "note"}}: what a shot-loaded 7075 part's stress picture does not say. Its colours
    compare with yield (``judged_note`` corrects the ones on fatigue); the part is judged on fatigue and at the design case's loads (the effort table's rows). Every number is ``effort_timeline.design_case``'s."""
    from px2_twin.effort.model import load_rows, row_value
    from px2_twin.twin.effort_timeline import design_case

    dc = design_case()
    fat = [r for r in load_rows() if r["active"] and r.get("bolt_only") and r["allowable"] == FATIGUE_7075_25K_MPA]
    shot, dry = dc["shot"], dc["dry_fire"]
    out: dict[str, dict[str, str]] = {}
    for part, products in JUDGED_PRODUCTS.items():
        s, d = shot["parts"][part], dry["parts"][part]
        steady = s["row"] == d["row"]        # CAD-RESYNC-KNOB: a row on yield governs the shot too (the Tensioner's knob hole, squeezed by its screw)
        limit = f"460 MPa, yield: a screw's steady squeeze is the worse one; over 25 000 shots u {max(row_value(r, shot['loads'])['u'] for r in fat if r['part'] == part):.2f} of 338 MPa" if steady else "338 MPa over 25 000 shots"
        there = (f"u {s['u']:.2f} in the shot ({shot['label']}, {limit}), u {d['u']:.2f} in a dry fire "
                 f"({dry['label'].removeprefix('dry fire, ')}, yield). Simulated; {'row ' + s['row'] if steady else 'rows ' + s['row'] + ' and ' + d['row']} of the Effort colours.")
        a = {"level": "judged on yield", "note": "the colours compare this bow's own loads with yield, 460 MPa. Judged at "
             f"the design loads, the part's worst spot is at {there}"}
        out.update({p: a for p in products})
    return out


JUDGED_PRODUCTS = {
    "cams": ("LeftCam", "MirrorLeftCam"),
    "tensioner": ("Tensioner",),
    "limb_tips": ("LimbClamp", "LimbClamp_Lower", "MirrorLimbClamp", "MirrorLimbClamp1_Lower"),
    "riser": ("RiserLeft", "RiserRight"),
    "cable_anchor": ("CableKnob",),
    "rear_holder": ("RearLimbHolder",),
}


def judged_note(meta: dict[str, Any], notes: dict[str, dict[str, str]]) -> dict[str, str] | None:
    """The note of one field: its part's (``judged_notes``), said for
    the allowable its own colours use, or a limb case named E35 but solved at the design limb E 37."""
    if "_E35" in str(meta.get("load_case")) and "E37" in str(meta.get("load_applied")):
        return {"level": "limb E 37", "note": f"the case is named {meta['load_case']}, but it was solved at the design limb, "
                "E 37 GPa, and is judged at that limb's stress for 0.77 % strain."}
    a = notes.get(str(meta["part"]).split("#")[0])
    if a and a["level"] == "judged on yield" and meta.get("allowable_MPa") == FATIGUE_7075_25K_MPA:
        # TENSIONER-FIELD's shot and latched pictures are coloured on fatigue already: only the loads differ
        return {"level": "judged at the design loads", "note": a["note"].replace("yield, 460 MPa", "fatigue, 338 MPa", 1)}
    return a


def discover_fe_fields(
    mesh_set: str | None = None,
    build: str | None = None,
    base_dir: Path | None = None,
) -> dict[str, Any]:
    """Auto-discover every ``<part_dir>/<case>.json`` under ``data/fe_fields/`` (skipping ``_archive`` etc.)."""
    base = Path(base_dir or FE_FIELDS_DIR)
    ms_info = active_mesh_info(mesh_set=mesh_set, build=build)
    active_sha = ms_info["glb_sha256"]
    fields: list[dict[str, Any]] = []
    by_part: dict[str, list[dict[str, Any]]] = {}
    accuracy = registry_accuracy(base)
    judged = judged_notes()

    if base.is_dir():
        for part_dir in sorted(base.iterdir()):
            if not part_dir.is_dir() or part_dir.name.startswith("_") or part_dir.name.startswith("."):
                continue
            own = mesh_set_own(part_dir, ms_info["mesh_set"], active_sha)
            for jp in sorted([*part_dir.glob("*.json"), *own]):
                if jp.name.startswith("_") or jp.name.startswith("."):
                    continue
                try:
                    meta = json.loads((part_dir / ms_info["mesh_set"] / jp.name if jp in own else jp).read_text(encoding="utf-8"))
                except (ValueError, OSError):
                    continue
                if meta.get("format") != "px2.fe_field":
                    continue
                stem = jp.stem
                stale = bool(active_sha and meta.get("glb_sha256") and meta.get("glb_sha256") != active_sha)
                # TWIN-FE-PICK: a field stale on the active set is served from that set's own export when there is one
                fdir, frel, variant = part_dir, part_dir.name, None
                if stale or jp in own:
                    variant = mesh_set_variant(part_dir, stem, ms_info["mesh_set"], active_sha)
                    if variant:
                        jp, meta = variant
                        fdir, frel, stale = jp.parent, f"{part_dir.name}/{jp.parent.name}", False
                    elif own:  # solved on another shape of a part this set has its own fields for
                        continue

                def _url(fn: str, _r: str = frel) -> str:
                    return _url_with_k_rel(base, f"{_r}/{fn}")

                files = meta.get("files") or {}
                vm_file = files.get("vm", f"{stem}.vm.f16")
                u_file = files.get("u", f"{stem}.u.f16")
                fid = f"{part_dir.name}/{stem}"
                summary = {
                    "id": fid,
                    "part_dir": part_dir.name,
                    "case_id": stem,
                    "part": meta["part"],
                    "version": meta.get("version", "1.0"),
                    "mesh_set": meta.get("mesh_set"),
                    "glb_sha256": meta.get("glb_sha256"),
                    "stale": stale,
                    "n_vertices": meta.get("n_vertices"),
                    "load_case": meta.get("load_case", stem),
                    "case_group": meta.get("case_group"),
                    "load_applied": meta.get("load_applied"),
                    "allowable_MPa": meta.get("allowable_MPa"),
                    "allowable_name": meta.get("allowable_name"),
                    "scales_linearly": bool(meta.get("scales_linearly", False)),
                    "scaling": meta.get("scaling"),
                    "scaling_note": meta.get("scaling_note"),
                    "governing_peak": meta.get("governing_peak"),
                    "part_max": meta.get("part_max"),
                    "not_converged": meta.get("not_converged") or [],
                    "source_study": meta.get("source_study"),
                    "fe_case": meta.get("fe_case"),
                    "fe_key": meta.get("fe_key"),
                    "label": meta.get("label", "simulated"),
                    "urls": {
                        "meta": _url(jp.name),
                        "vm": _url(vm_file),
                        "u": _url(u_file),
                    },
                }
                sc0 = meta.get("scaling") if isinstance(meta.get("scaling"), dict) else {}
                if sc0.get("mode") == "superposition":
                    # GPU-2: twin-vertex basis tensors (TENSOR_ORDER, MPa) and the shader's 1 / allowable
                    tw = [b.get("tensor_f16") for b in (sc0.get("basis") or []) if isinstance(b, dict)]
                    if tw and all(t and (fdir / t).is_file() for t in tw):
                        summary["urls"]["basis"] = [_url(t) for t in tw]
                    if isinstance(meta.get("allowable_MPa"), (int, float)) and meta["allowable_MPa"] > 0:
                        summary["superposition_inv_allow"] = 1.0 / float(meta["allowable_MPa"])
                    summary["tensor_order"] = meta.get("tensor_order", TENSOR_ORDER)
                if variant:  # the meta file of the variant this summary was built from (compute_fe_scales reads it)
                    summary["meta_rel"] = f"{frel}/{jp.name}"
                    summary["mesh_set_variant"] = (meta.get("mesh_set_variant") or {}).get("source")
                # a variant carries the tag its own study had (tools/fe/meshset_fields.py), never today's registry tag
                acc = meta.get("accuracy") or (None if variant else accuracy.get((meta["part"], meta.get("load_case", stem))))
                if acc:  # VIEW-BLACK: only a field that carries it gets the key (others unchanged)
                    summary["accuracy"] = acc
                jn = judged_note(meta, judged)
                if jn:  # TWIN-HONEST: shown by the same quiet mark where the field has no accuracy tag
                    summary["judged"] = jn
                dfac = display_factor(meta)
                if dfac:  # TWIN-GAB4: display-only allowable (limbs 0.78 %); allowable_MPa still the judged one
                    summary["u_display_factor"], summary["display_note"] = round(dfac[0], 6), dfac[1]
                    summary["display_allowable_pct"] = dfac[2]
                dm_rel = meta.get("display_mesh")
                dmesh_u_file = files.get("dmesh_u")
                if dm_rel and dmesh_u_file and (fdir / dm_rel).is_file() and (fdir / dmesh_u_file).is_file():
                    try:
                        dm_meta = json.loads((fdir / dm_rel).read_text(encoding="utf-8"))
                    except (ValueError, OSError):
                        dm_meta = None
                    if isinstance(dm_meta, dict) and dm_meta.get("format") == "px2.fe_dmesh":
                        dm_files = dm_meta.get("files") or {}
                        dm_pos = dm_files.get("pos")
                        dm_lite = dm_files.get("lite")
                        dm_full = dm_files.get("full")
                        dm_stale = bool(active_sha and dm_meta.get("glb_sha256") and dm_meta.get("glb_sha256") != active_sha)
                        if (not stale and not dm_stale and dm_pos and dm_lite and dm_full
                                and (fdir / dm_pos).is_file()
                                and (fdir / dm_lite).is_file()
                                and (fdir / dm_full).is_file()):
                            dm_urls: dict[str, Any] = {
                                "meta": _url(dm_rel),
                                "pos": _url(dm_pos),
                                "lite": _url(dm_lite),
                                "full": _url(dm_full),
                                "u": _url(dmesh_u_file),
                            }
                            dmesh_vm_file = files.get("dmesh_vm")
                            if dmesh_vm_file and (fdir / dmesh_vm_file).is_file():
                                dm_urls["vm"] = _url(dmesh_vm_file)
                            sc_meta = meta.get("scaling") or {}
                            if sc_meta.get("mode") == "superposition":
                                basis_urls = [
                                    _url(b["dmesh_tensor_f16"])
                                    for b in (sc_meta.get("basis") or [])
                                    if isinstance(b, dict) and b.get("dmesh_tensor_f16")
                                    and (fdir / b["dmesh_tensor_f16"]).is_file()
                                ]
                                if basis_urls:
                                    dm_urls["basis"] = basis_urls
                            summary["display_mesh"] = {
                                "key": dm_meta["key"],
                                "n_lite": dm_meta["n_lite"],
                                "n_full": dm_meta["n_full"],
                                "n_tri_lite": dm_meta["n_tri_lite"],
                                "n_tri_full": dm_meta["n_tri_full"],
                                "index_dtype_lite": dm_meta.get("index_dtype_lite", "u16"),
                                "index_dtype_full": dm_meta.get("index_dtype_full", "u16"),
                                "not_converged": meta.get("dmesh_not_converged") or [],
                                "urls": dm_urls,
                            }
                            light = light_accuracy(meta, acc)
                            if light:  # DMESH-LITE-PEAK: the quiet marker while the light (phone) level is drawn
                                summary["light_accuracy"] = light
                if isinstance(meta.get("scaling"), dict) and meta["scaling"].get("mode") == "moving":
                    mv_files = meta["scaling"].get("files") or {}
                    mv_urls: dict[str, str] = {}
                    for mk in ("coarse", "coarse2", "fine", "fine2", "row"):
                        fn = mv_files.get(mk)
                        if fn:
                            mp, mrel = _resolve_moving_file(fdir, base, fn, frel)
                            if mp.is_file():
                                mv_urls[mk] = _url_with_k_rel(base, mrel)
                    # FE-MOVE2: a fine texture over 45 MB comes as two files (fe_moving.pack_content); both must exist
                    # LIMB-TWIN: likewise a coarse texture over 45 MB (coarse + coarse2)
                    if (all(k in mv_urls for k in ("coarse", "fine", "row"))
                            and all((k2 in mv_urls) == (k2 in mv_files) for k2 in ("fine2", "coarse2"))):
                        summary["moving_urls"] = mv_urls
                        # GPU-MOVE: the shader's 1 / allowable comes from here (the page divides by no allowable)
                        if isinstance(meta.get("allowable_MPa"), (int, float)) and meta["allowable_MPa"] > 0:
                            summary["moving_inv_allow"] = 1.0 / float(meta["allowable_MPa"])
                        summary["urls"]["mv_coarse"] = mv_urls["coarse"]
                        summary["urls"]["mv_fine"] = mv_urls["fine"]
                        summary["urls"]["mv_row"] = mv_urls["row"]
                        if "fine2" in mv_urls:
                            summary["urls"]["mv_fine2"] = mv_urls["fine2"]
                        if "coarse2" in mv_urls:
                            summary["urls"]["mv_coarse2"] = mv_urls["coarse2"]
                fields.append(summary)
                by_part.setdefault(meta["part"], []).append(summary)

    return {
        "mesh_set": ms_info["mesh_set"],
        "glb_sha256": active_sha,
        "parts": by_part,
        "fields": fields,
    }


def _sample_coord(sample: dict[str, Any] | None, coord_name: str | None,
                  loads: dict[str, Any] | None = None) -> float | None:
    if not coord_name:
        return None
    if coord_name in DERIVED_SCALARS:
        return derived_scalar(sample, coord_name)
    if sample is not None:
        if sample.get("coord_name") == coord_name and sample.get("coord_value") is not None:
            v = float(sample["coord_value"])
            return v if math.isfinite(v) else None
        sc = (sample.get("scalars") or {}).get(coord_name)
        if isinstance(sc, dict) and sc.get("value") is not None:
            v = float(sc["value"])
            return v if math.isfinite(v) else None
        if coord_name == "rear_pin_x_B":
            origin = ((sample.get("poses") or {}).get("carriage") or {}).get("origin_B")
            if isinstance(origin, (list, tuple)) and len(origin) >= 1 and origin[0] is not None:
                v = float(origin[0])
                return v if math.isfinite(v) else None
    if loads and coord_name in loads:
        item = loads[coord_name]
        raw = item.get("value") if isinstance(item, dict) else item
        if raw is not None:
            v = float(raw)
            return v if math.isfinite(v) else None
    return None


def _sample_scalar(sample: dict[str, Any] | None, loads: dict[str, Any], name: str | None) -> float | None:
    if not name:
        return None
    if name in DERIVED_SCALARS:
        return derived_scalar(sample, name)
    if sample is not None:
        sc = (sample.get("scalars") or {}).get(name)
        if isinstance(sc, dict) and sc.get("value") is not None:
            v = float(sc["value"])
            return v if math.isfinite(v) else None
    if name in loads:
        item = loads[name]
        raw = item.get("value") if isinstance(item, dict) else item
        if raw is not None:
            v = float(raw)
            return v if math.isfinite(v) else None
    return None


def _off_the_nut(sample: dict[str, Any] | None, loads: dict[str, dict[str, Any]]) -> bool:
    """True when the string puts no load on the nut at this sample. While hooks and nut share it (holder ``carriage`` with
    a force on the nut: the hand-over on the way back from the rear stop) the nut's share is its load (TWINCODE-2)."""
    holder = (sample or {}).get("string_holder")
    if holder in (None, "nut"):
        return False
    return not (holder == "carriage" and float((loads.get("nut_string_N") or {}).get("value") or 0.0) > 0.0)


def _moving_pins_for_sample(
    scaling: dict[str, Any],
    sample: dict[str, Any] | None,
    loads: dict[str, dict[str, Any]],
) -> list[tuple[float, float]]:
    pins: list[tuple[float, float]] = []
    for ld in scaling.get("loads") or []:
        f_spec = ld.get("force") or {}
        if f_spec.get("scalar") == "nut_string_N" and _off_the_nut(sample, loads):
            continue  # TWIN-FE-TIME: a latch-chain pin is off once the string leaves the nut (as the latch fields)
        val = _sample_scalar(sample, loads, f_spec.get("scalar"))
        if val is None or val == 0.0:
            continue
        sign = f_spec.get("sign", "positive")
        if sign == "positive" and val <= 0.0:
            continue
        if sign == "negative" and val >= 0.0:
            continue
        # FE-MOVE3: a load proportional to another one (latched pins from the string on the nut): scale and offset
        force_mag = abs(float(val)) * float(f_spec.get("scale", 1.0)) + float(f_spec.get("offset_N", 0.0))
        if force_mag <= 0.0:
            continue

        path = ld.get("path") or {}
        s0 = float(path.get("station0", 0))
        n = int(path.get("n", 1))
        step = float(path.get("step_mm", 0.0))
        p_spec = ld.get("position")
        if n <= 1 or step == 0.0 or not isinstance(p_spec, dict) or not p_spec.get("coord"):
            q = s0
        else:
            c_val = _sample_coord(sample, p_spec["coord"], loads=loads)
            if c_val is None:
                continue
            p = c_val + float(p_spec.get("offset_mm", 0.0))
            p0 = float(path["p0_mm"])
            q_raw = s0 + (p - p0) / step
            q_lo, q_hi = s0, s0 + (n - 1)
            if q_raw < q_lo - 0.5 or q_raw > q_hi + 0.5:
                continue
            q = min(max(q_raw, q_lo), q_hi)
        pins.append((float(q), force_mag))
    return pins


def _moving_valid_mask(meta: dict[str, Any], n_verts: int) -> np.ndarray | None:
    nc_list = meta.get("dmesh_not_converged")
    if nc_list is None:
        nc_list = meta.get("not_converged") or []
    if not nc_list:
        return None
    valid = np.ones(n_verts, dtype=bool)
    any_masked = False
    for nc in nc_list:
        for vi in nc.get("vertices") or []:
            iv = int(vi)
            if 0 <= iv < n_verts:
                valid[iv] = False
                any_masked = True
    return valid if any_masked else None


def _moving_entry_from_pins(
    pins: list[tuple[float, float]],
    u_peak: float,
    valid_u_max: float,
    ref_val: float | None,
    u_ref: float,
) -> dict[str, Any]:
    if not pins:
        return {
            "scale": 1.0,
            "pins": [],
            "live_load_N": None,
            "ref_load_N": ref_val,
            "u_peak_live": round(u_ref, 4),
            "status": "no_load",
            "reason": "no live pin load in this phase: showing the reference position",
        }
    if u_peak > valid_u_max:
        status = "past_yield"
        reason = "linear extrapolation past yield"
    else:
        status = "scaled"
        reason = "moving load: pins at the live positions"
    return {
        "scale": 1.0,
        "pins": [[round(q, 6), round(f, 6)] for q, f in pins],
        "live_load_N": None,
        "ref_load_N": ref_val,
        "u_peak_live": round(u_peak, 4),
        "status": status,
        "reason": reason,
    }


def _moving_no_pin(entry: dict[str, Any], sample: dict[str, Any] | None) -> dict[str, Any]:
    """TWIN-FE-TIME: a moving-load field's sample without a pin load. The string at brace or free (the shot, the
    ring-down): the slots and pivots carry no string load, rest colour (scale 0; the status stays no_load, the page's
    mode-1 path). Held by the nut: these fields model no latched pin, so the field's reference picture is shown,
    labelled approximate. A sample without a string holder keeps the old answer."""
    if entry.get("pins") or sample is None:
        return entry
    holder = sample.get("string_holder")
    if holder in FREE_HOLDERS:
        return {**entry, "scale": 0.0, "u_peak_live": 0.0, "live_load_N": 0.0,
                "reason": f"no pin load: the string is {holder}, off the carriage and the nut - rest colour"}
    if holder == "nut":
        return {**entry, "reason": "approximate: no pin load modelled while the nut holds the string; the field's "
                                   "reference picture (its cocking load), not this sample's load"}
    if holder == "carriage":
        return {**entry, "reason": "approximate: the sims give no carriage load at this sample (rear-stop range gap); "
                                   "the field's reference picture (its cocking load), not this sample's load"}
    return entry


# ---------------------------------------------------------------- GPU-2: multi-load (superposition) fields
# Copied from docs/fe/twin_gpu/fe_backend_reference.py (verified there against brute force within 1.1e-7).
# von Mises squared is a quadratic form: vM^2(s) = s^T M s, s = [xx, yy, zz, xy, yz, zx] (TENSOR_ORDER).
# For s = sum_k w_k s_k:  vM^2 = sum_ij w_i w_j <s_i, s_j>_M: the K x K products per vertex are built once per field,
# every sample is then one small matrix product.
TENSOR_ORDER = ["xx", "yy", "zz", "xy", "yz", "zx"]
TENSOR_UNITS = "MPa"
_M = np.zeros((6, 6))
_M[:3, :3] = 1.5 * np.eye(3) - 0.5      # 1 on the diagonal, -0.5 off it
_M[3:, 3:] = 3.0 * np.eye(3)
REVERSED_REASON = "load direction reversed: field not valid for this sample"
NO_TENSOR_REASON = "multi-load field without basis tensors: shown at its baked load"


def gram(B: np.ndarray, allow: float):
    """B (K, V, 6) basis stresses in MPa. Returns the packed upper triangle (V, K(K+1)/2), already divided by
    allowable^2 and with off-diagonal terms doubled, plus the index pairs. Pass only the vertices that count."""
    K = B.shape[0]
    iu, ju = np.triu_indices(K)
    BM = B @ _M                                               # (K, V, 6)
    G = np.einsum("pva,pva->pv", BM[iu], B[ju]).T / allow**2   # (V, P)
    mult = np.where(iu == ju, 1.0, 2.0)
    return (G * mult).astype(np.float32), iu, ju


def peak_u(Gp: np.ndarray, iu, ju, W: np.ndarray, chunk: int = 32):
    """W (S, K) signed weights per sample. Returns the peak u per sample (S,) and the vertex index where it sits
    (index into the rows of Gp, i.e. the kept vertices)."""
    W = np.asarray(W, float)
    Phi = (W[:, iu] * W[:, ju]).astype(np.float32)            # (S, P)
    pk = np.empty(len(W))
    at = np.empty(len(W), int)
    for a in range(0, len(W), chunk):                         # chunked: (chunk, V) floats at a time
        u2 = Phi[a:a + chunk] @ Gp.T
        at[a:a + chunk] = u2.argmax(1)
        pk[a:a + chunk] = np.sqrt(np.maximum(u2.max(1), 0.0))
    return pk, at


def vm_of(s: np.ndarray) -> np.ndarray:
    """Brute-force von Mises of (..., 6) stresses in TENSOR_ORDER (tests and the export self-check)."""
    d = s[..., :3] - np.roll(s[..., :3], -1, axis=-1)
    return np.sqrt(0.5 * (d**2).sum(-1) + 3.0 * (s[..., 3:] ** 2).sum(-1))


def superposition_weights(scaling: dict[str, Any], loads: dict[str, Any]) -> tuple[list[float], bool, list[str]]:
    """Per basis entry: live load / ref_load_N. A basis entry with "signed": true keeps the load's sign; without it
    the weight is the magnitude, and a negative load on it is listed in the third value (load reversed)."""
    weights: list[float] = []
    any_present = False
    reversed_chs: list[str] = []
    for b in scaling.get("basis") or []:
        mix = b.get("mix")
        if isinstance(mix, dict) and mix:
            # TWIN-FE-TIME: a basis solve whose weight mixes several channels (two solves of one part at two load
            # states: w = sum coeff x |load|, signed by construction); every channel must be live, else weight 0
            if all(c in loads for c in mix):
                any_present = True
                weights.append(round(sum(float(k) * abs(float(loads[c]["value"])) for c, k in mix.items()), 6))
            else:
                weights.append(0.0)
            continue
        ch = b["channel"]
        ref_b = float(b["ref_load_N"])
        if ch in loads and ref_b > 0:
            any_present = True
            val = float(loads[ch]["value"])
            if b.get("signed"):
                weights.append(round(val / ref_b, 6))
            else:
                if val < 0.0 and abs(val) > 1e-9 * ref_b:
                    reversed_chs.append(ch)
                weights.append(round(abs(val) / ref_b, 6))
        else:
            weights.append(0.0)
    return weights, any_present, reversed_chs


def reference_weights(scaling: dict[str, Any]) -> list[float]:
    """The weights of the exported reference field (.u/.vm): each basis entry's "ref_weight", default 1 (the basis
    was solved at its ref_load_N and the reference field is their sum)."""
    return [float(b.get("ref_weight", 1.0)) for b in scaling.get("basis") or []]


def superposition_entry(scaling: dict[str, Any], weights: list[float], any_present: bool, reversed_chs: list[str],
                        u_peak: float | None, u_ref: float, has_tensors: bool) -> dict[str, Any]:
    """One sample's answer. "scale" is the largest weight (kept for old readers), not a peak factor: the peak is
    u_peak_live, exact over the field's kept vertices (gram/peak_u)."""
    valid_u_max = float(scaling.get("valid_u_max", 1.0))
    if not any_present:
        return {
            "scale": 1.0,
            "weights": reference_weights(scaling),
            "live_load_N": None,
            "ref_load_N": None,
            "u_peak_live": round(u_ref, 4),
            "status": "no_load",
            "reason": "no live superposition loads in this phase — showing baked reference",
        }
    max_w = max((abs(w) for w in weights), default=1.0)
    if not has_tensors:
        return {
            "scale": round(max_w, 6),
            "weights": weights,
            "live_load_N": None,
            "ref_load_N": None,
            "u_peak_live": round(u_ref, 4),
            "status": "not_scalable",
            "reason": NO_TENSOR_REASON,
        }
    if reversed_chs:
        return {
            "scale": round(max_w, 6),
            "weights": weights,
            "live_load_N": None,
            "ref_load_N": None,
            "u_peak_live": None,
            "status": "ratio_drift",
            "reason": REVERSED_REASON,
        }
    up = float(u_peak if u_peak is not None else 0.0)
    if up > valid_u_max:
        status, reason = "past_yield", "linear extrapolation past yield"
    else:
        status, reason = "scaled", "linear superposition weights"
    return {
        "scale": round(max_w, 6),
        "weights": weights,
        "live_load_N": None,
        "ref_load_N": None,
        "u_peak_live": round(up, 4),
        "status": status,
        "reason": reason,
    }


def _vertex_mask_lists(meta: dict[str, Any], dmesh: bool) -> list[int]:
    """Vertices left out of the live peak: not_converged entries and, when the field lists them, held-face vertices
    ("held_vertices" / "dmesh_held_vertices": plain index lists)."""
    nc = meta.get("dmesh_not_converged" if dmesh else "not_converged") or []
    out = {int(v) for e in nc if isinstance(e, dict) for v in (e.get("vertices") or [])}
    out |= {int(v) for v in (meta.get("dmesh_held_vertices" if dmesh else "held_vertices") or [])}
    return sorted(out)


def superposition_tensor_files(meta: dict[str, Any], part_dir: Path) -> tuple[list[Path], bool] | None:
    """The basis tensor files the live peak uses: the display-mesh ones when the field has a display mesh and every
    basis entry has one, else the twin-vertex ones; None when a basis entry has no tensor file (v1.1 field)."""
    basis = (meta.get("scaling") or {}).get("basis") or []
    if not basis:
        return None
    if meta.get("display_mesh"):
        ps = [part_dir / b["dmesh_tensor_f16"] for b in basis if isinstance(b, dict) and b.get("dmesh_tensor_f16")]
        if len(ps) == len(basis) and all(p.is_file() for p in ps):
            return ps, True
    ps = [part_dir / b["tensor_f16"] for b in basis if isinstance(b, dict) and b.get("tensor_f16")]
    if len(ps) == len(basis) and all(p.is_file() for p in ps):
        return ps, False
    return None


_SUP_GRAM_CACHE: "OrderedDict[tuple, dict[str, Any] | None]" = OrderedDict()
_SUP_GRAM_MAX = 8
_SUP_LOCK = threading.Lock()


def superposition_gram(meta: dict[str, Any], part_dir: Path) -> dict[str, Any] | None:
    """Load a field's basis tensors once (cached by file path, size and mtime, allowable and mask) and build gram()
    over the kept vertices (finite in every basis, not not_converged, not held). None without tensor files."""
    found = superposition_tensor_files(meta, Path(part_dir))
    al = meta.get("allowable_MPa")
    if found is None or not isinstance(al, (int, float)) or al <= 0:
        return None
    paths, dmesh = found
    masked = _vertex_mask_lists(meta, dmesh)
    key = (tuple((str(p.resolve()), p.stat().st_size, p.stat().st_mtime_ns) for p in paths), float(al), tuple(masked))
    with _SUP_LOCK:
        if key in _SUP_GRAM_CACHE:
            _SUP_GRAM_CACHE.move_to_end(key)
            return _SUP_GRAM_CACHE[key]
    arrs = [np.fromfile(p, dtype="<f2") for p in paths]
    if any(a.size % 6 for a in arrs) or len({a.size for a in arrs}) != 1:
        rec = None
    else:
        B = np.stack([a.reshape(-1, 6).astype(np.float64) for a in arrs])   # (K, V, 6) MPa, TENSOR_ORDER
        keep = np.isfinite(B).all(axis=(0, 2))
        if masked:
            mi = np.asarray([v for v in masked if 0 <= v < B.shape[1]], dtype=int)
            keep[mi] = False
        idx = np.nonzero(keep)[0]
        if len(idx) == 0:
            rec = None
        else:
            Gp, iu, ju = gram(B[:, idx], float(al))
            rec = {"Gp": Gp, "iu": iu, "ju": ju, "vertices": idx, "dmesh": dmesh, "K": B.shape[0], "key": key}
        del B
    with _SUP_LOCK:
        _SUP_GRAM_CACHE[key] = rec
        _SUP_GRAM_CACHE.move_to_end(key)
        while len(_SUP_GRAM_CACHE) > _SUP_GRAM_MAX:
            _SUP_GRAM_CACHE.popitem(last=False)
    return rec


def _superposition_samples(meta: dict[str, Any], part_dir: Path, per_sample: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """All samples of one superposition field with ONE peak_u call (cached by gram key and weight rows)."""
    scaling = meta.get("scaling") or {}
    u_ref = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)
    g = superposition_gram(meta, part_dir)
    rows = [superposition_weights(scaling, sl) for sl in per_sample]
    live = [i for i, (w, present, rev) in enumerate(rows) if present and not rev]
    peaks: dict[int, float] = {}
    if g is not None and live:
        W = np.asarray([rows[i][0] for i in live], dtype=float)
        ck = ("sup", g["key"], W.tobytes(), W.shape)
        hit = _mv_cache_get(ck)
        if hit is None:
            pk, _ = peak_u(g["Gp"], g["iu"], g["ju"], W)
            hit = [{"u": float(v)} for v in pk]
            _mv_cache_put(ck, hit)
        peaks = {i: e["u"] for i, e in zip(live, hit)}
    return [superposition_entry(scaling, w, present, rev, peaks.get(i), u_ref, g is not None)
            for i, (w, present, rev) in enumerate(rows)]



# TWIN-GAB4 (Gabriel 12-11, "the sear shows big and persistent stress right after shooting"): the latch chain's
# channels. latch_contact exports N_ns_N (nut on sear) and N_st_N (sear on trigger roller) on every sample where the
# sear holds the nut (latch pull-away, stow, trigger pull) and nut_string_N where the string sits on the nut. Outside
# those samples the chain carries no string load: before the latch closes the nut is open, and from the release frame
# on the sear has tipped off the nut (the nut turns free, then the string leaves it). An absent latch channel there
# is a zero load, not "show the baked 600 N reference" (the old no_load fallback, which painted the sear at u 0.70 from
# the release through the whole after-shot, twice its latched 0.35). The springs left on the sear and trigger are a
# few newtons against the 380-1012 N references (under 1 % of the scale): shown as unloaded, the rest colour.
LATCH_CHANNELS = ("N_ns_N", "N_st_N", "nut_string_N")


def _latch_unloaded(ch: str, loads: dict, sample: dict | None) -> str | None:
    """Why a latch-chain field is unloaded at this sample, or None when it carries load."""
    if ch not in LATCH_CHANNELS:
        return None
    if ch not in loads:
        return f"latch unloaded: no {ch} in this phase (sear not holding the nut) - rest colour"
    if ch == "nut_string_N" and _off_the_nut(sample, loads):
        return f"latch unloaded: the string is off the nut (string holder '{sample.get('string_holder')}') - rest colour"
    return None


def _unloaded_entry(ref: Any, why: str) -> dict[str, Any]:
    return {"scale": 0.0, "live_load_N": 0.0, "ref_load_N": round(float(ref), 3) if isinstance(ref, (int, float)) else None,
            "u_peak_live": 0.0, "status": "unloaded", "reason": why}


# TWIN-FE-TIME (Gabriel 12-13/12-14: colours follow the loads at every moment). Three honest rules for a sample where
# a field's channel is absent or its load pattern changes; before them such a sample showed the field's baked reference
# at 1.0x (the plates at their rear-stop cocking load through the whole shot, the riser frozen at its release-snap
# load through the shot and the ring-down).
# - The carriage chain (hooks, midarm, lever hand, slot pins: carriage_statics, cocking only) carries no string load
#   once the string is off the hooks: at brace, held by the nut, or free in the shot. Rest colour there.
# - Anywhere else an absent channel is a range gap of the sims (the rear-stop over-travel samples carry no string
#   force): "no data", the part keeps its own colour and the panel says why. Never the baked reference.
# - A sample's limb strain on the rear-stop samples is draw_force's over-travel strain (the limbs already use it).
CARRIAGE_CHANNELS = ("hook_N", "midarm_N", "hand_N", "slot_front_N", "slot_rear_N")
OFF_CARRIAGE_HOLDERS = ("brace", "free", "nut")
FREE_HOLDERS = ("brace", "free")


def fe_sample_loads(sample: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The FE view of one sample's loads: ``sample_loads`` plus limb_strain_pct from limb_strain_overtravel_pct where
    the sample has only the over-travel strain (the effort rows keep their range-gap hold there; the FE fields scale
    on the strain the limb really has, as limb_load.js does)."""
    ld = sample_loads(sample)
    if "limb_strain_pct" not in ld:
        x = (sample.get("scalars") or {}).get("limb_strain_overtravel_pct")
        v = x.get("value") if isinstance(x, dict) else x
        if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0:
            ld["limb_strain_pct"] = {"value": float(v), "source": (x or {}).get("source") if isinstance(x, dict) else None,
                                     "basis": "limb_strain_overtravel_pct (draw_force over-travel)", "provenance": None}
    return ld


def _no_data_entry(ref: Any, why: str) -> dict[str, Any]:
    """No valid value at this sample. The status word stays "no_load" (the answer's status vocabulary, which the
    scaling tests read); "no_data": true tells the page to show the part without FE colour, never the reference."""
    return {"scale": None, "live_load_N": None, "ref_load_N": round(float(ref), 3) if isinstance(ref, (int, float)) else None,
            "u_peak_live": None, "status": "no_load", "reason": why, "no_data": True}


def _absent_channel_entry(ch: str, ref: Any, sample: dict[str, Any] | None) -> dict[str, Any] | None:
    """A linear field's channel is absent at a sample with a known string holder: rest colour on the carriage chain
    off the hooks, else no data. None (keep the old no_load answer) for a sample without a string holder."""
    holder = (sample or {}).get("string_holder")
    if holder is None:
        return None
    if ch in CARRIAGE_CHANNELS and holder in OFF_CARRIAGE_HOLDERS:
        return _unloaded_entry(ref, f"carriage chain unloaded: the string is {'on the nut' if holder == 'nut' else holder}, "
                                    f"off the hooks (no {ch}) - rest colour")
    return _no_data_entry(ref, f"no data: the sims give no {ch} at this sample (string holder '{holder}', a range gap) "
                               "- part shown without FE colour")


def _approx_follow(meta: dict[str, Any], loads: dict[str, dict[str, Any]], sample: dict[str, Any] | None) -> dict[str, Any] | None:
    """A field baked at one load because its contact is nonlinear (LimbClamps, NutV2) follows its channel, labelled
    approximate, while it stays elastic (baked u <= valid_u_max); a mode-none field with no twin channel at all
    (EccentricBush) is no data. None: keep the old answer (elastic-plastic, limbs' beam fields, no string holder)."""
    sc = meta.get("scaling") or {}
    if sc.get("mode") != "none" or meta.get("field_kind") == "beam" or meta.get("case_group") == "dry_fire" or sample is None             or sample.get("string_holder") is None:  # dry fire keeps TWIN-DRYFIRE's rule (_dry_fire_follow)
        return None
    ch, ref = sc.get("channel"), sc.get("ref_load_N")
    if not ch:  # no twin channel: unloaded where the field says its load is absent (scaling.unloaded_holders), else no data
        if sample.get("string_holder") in (sc.get("unloaded_holders") or ()):
            return _unloaded_entry(ref, f"unloaded: {sc.get('unloaded_note') or 'no load at this string holder'} - rest colour")
        return _no_data_entry(ref, f"no data: {sc.get('note') or 'the load has no twin channel'}")
    if not isinstance(ref, (int, float)) or ref <= 0:
        return None
    u_ref = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)
    valid = float(sc.get("valid_u_max", 1.0))
    if u_ref > valid:
        return None
    if ch not in loads:
        return _absent_channel_entry(ch, ref, sample)
    live = abs(float(loads[ch]["value"]))
    f = live / float(ref)
    return {"scale": round(f, 6), "live_load_N": round(live, 3), "ref_load_N": round(float(ref), 3),
            "u_peak_live": round(u_ref * f, 4), "status": "past_yield" if u_ref * f > valid else "approximate",
            "reason": f"approximate: nonlinear contact baked at {float(ref):.1f} N, scaled {f:.2f}x with live {ch}"}


def _dry_fire_follow(meta: dict[str, Any], entry: dict[str, Any], loads: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """TWIN-DRYFIRE: a dry-fire field baked at one load (mode none) follows its channel frame by frame.

    Before, every sample of a dry fire got scale 1.0 (the field's baked peak) for the whole cycle. Now:
    - an elastic field (baked u <= valid_u_max: riser, rear limb holders, baked at the event's load pair) is scaled by
      live / ref of its channel, labelled approximate (the load pair is not exactly proportional off the peak);
    - an elastic-plastic field (baked u > valid_u_max: cams, tensioner) is valid only at its reference load and is
      not scaled (1.0). The page shows it only at the samples where the part's linear shot field passes yield
      (fe_stress.js pickSummary); below that the linear field, which follows the load, is shown;
    - no live channel at a sample: zero load (rest colour), not the baked peak."""
    if entry.get("status") != "not_scalable":
        return entry
    scaling = meta.get("scaling") or {}
    ch, ref = scaling.get("channel"), scaling.get("ref_load_N")
    if not ch or not isinstance(ref, (int, float)) or ref <= 0:
        return entry
    if ch not in loads:
        return _unloaded_entry(ref, f"dry fire: no live {ch} at this sample - rest colour")
    u_ref = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)
    valid = float(scaling.get("valid_u_max", 1.0))
    live = abs(float(loads[ch]["value"]))
    f = live / float(ref)
    if u_ref > valid:
        return {**entry, "live_load_N": round(live, 3),
                "reason": f"elastic-plastic, baked at {float(ref):.1f} N (not scaled); shown where the linear shot field passes yield"}
    u_live = u_ref * f
    return {"scale": round(f, 6), "live_load_N": round(live, 3), "ref_load_N": round(float(ref), 3),
            "u_peak_live": round(u_live, 4), "status": "past_yield" if u_live > valid else "approximate",
            "reason": f"approximate: baked at {float(ref):.1f} N, scaled {f:.2f}x with live {ch} (dry fire, follows the load)"}


def evaluate_field_scale(
    meta: dict[str, Any],
    loads: dict[str, dict[str, Any]],
    *,
    sample: dict[str, Any] | None = None,
    base_dir: Path | None = None,
    part_dir: Path | None = None,
) -> dict[str, Any]:
    """Compute live scale factor and honesty guard status for one FE field at one set of loads."""
    scaling = meta.get("scaling")
    scales_lin = bool(meta.get("scales_linearly", False))
    u_ref = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)

    if not scales_lin or (isinstance(scaling, dict) and scaling.get("mode") == "none"):
        ref = scaling.get("ref_load_N") if isinstance(scaling, dict) else None
        why = _latch_unloaded(scaling.get("channel"), loads, sample) if isinstance(scaling, dict) and scaling.get("channel") else None
        if why:  # TWIN-GAB4: a latch-chain field off its load is at rest, not at its baked reference
            return _unloaded_entry(ref, why)
        follow = _approx_follow(meta, loads, sample) if isinstance(scaling, dict) else None
        if follow is not None:  # TWIN-FE-TIME
            return follow
        ref_txt = f"{float(ref):.1f}" if isinstance(ref, (int, float)) else "reference"
        return {
            "scale": 1.0,
            "live_load_N": None,
            "ref_load_N": float(ref) if isinstance(ref, (int, float)) else None,
            "u_peak_live": round(u_ref, 4),
            "status": "not_scalable",
            "reason": f"baked at {ref_txt} N (nonlinear — not scaled)",
        }

    if not isinstance(scaling, dict):
        return {
            "scale": 1.0,
            "live_load_N": None,
            "ref_load_N": None,
            "u_peak_live": round(u_ref, 4),
            "status": "exact",
            "reason": "v1.0 baked field (no scaling block)",
        }

    mode = scaling.get("mode")
    valid_u_max = float(scaling.get("valid_u_max", 1.0))

    if mode == "linear":
        ch = scaling["channel"]
        ref = float(scaling["ref_load_N"])
        why = _latch_unloaded(ch, loads, sample)
        if why:  # TWIN-GAB4: the latch chain off its load is at rest (was: no_load, the baked reference at 1.0x)
            return _unloaded_entry(ref, why)
        if ch not in loads:
            absent = _absent_channel_entry(ch, ref, sample)  # TWIN-FE-TIME: rest colour or no data, not the reference
            if absent is not None:
                return absent
            return {
                "scale": 1.0,
                "live_load_N": None,
                "ref_load_N": round(ref, 3),
                "u_peak_live": round(u_ref, 4),
                "status": "no_load",
                "reason": f"no live {ch} in this phase — showing baked reference",
            }
        live = abs(float(loads[ch]["value"]))
        scale = live / ref if ref > 0 else 1.0
        u_peak_live = u_ref * scale

        drifted = False
        rc = scaling.get("ratio_check")
        if isinstance(rc, dict) and rc.get("other_channel") in loads and live > 1e-9:
            other = abs(float(loads[rc["other_channel"]]["value"]))
            actual_ratio = other / live
            ref_ratio = float(rc["ref_ratio"])
            tol = float(rc.get("tol", 0.15))
            if abs(ref_ratio) > 1e-12:
                drifted = abs(actual_ratio - ref_ratio) / abs(ref_ratio) > tol
            else:
                drifted = abs(actual_ratio - ref_ratio) > tol

        if u_peak_live > valid_u_max:
            status = "past_yield"
            reason = "linear extrapolation past yield"
        elif drifted:
            status = "ratio_drift"
            reason = "approximate (load ratio shifted)"
        elif abs(scale - 1.0) <= 0.01:
            status = "exact"
            reason = "at reference load"
        else:
            status = "scaled"
            reason = f"linearly scaled ({scale:.2f}x from {ref:.1f} N)"

        return {
            "scale": round(scale, 6),
            "live_load_N": round(live, 3),
            "ref_load_N": round(ref, 3),
            "u_peak_live": round(u_peak_live, 4),
            "status": status,
            "reason": reason,
        }

    if mode == "superposition":
        # GPU-2: the exact peak over the field's kept vertices (gram/peak_u), never u_ref times a weight
        weights, any_present, reversed_chs = superposition_weights(scaling, loads)
        g = superposition_gram(meta, Path(part_dir)) if part_dir is not None else None
        u_peak = None
        if g is not None and any_present and not reversed_chs:
            u_peak = float(peak_u(g["Gp"], g["iu"], g["ju"], np.asarray([weights], float))[0][0])
        return superposition_entry(scaling, weights, any_present, reversed_chs, u_peak, u_ref, g is not None)

    if mode == "moving":
        ref = scaling.get("ref_load_N")
        ref_val = round(float(ref), 3) if isinstance(ref, (int, float)) else None
        pins = _moving_pins_for_sample(scaling, sample, loads)
        if not pins:
            return _moving_no_pin(_moving_entry_from_pins([], 0.0, valid_u_max, ref_val, u_ref), sample)
        base = Path(base_dir or FE_FIELDS_DIR)
        pdir = Path(part_dir) if part_dir is not None else base
        mv_files = scaling.get("files") or {}
        axis = scaling.get("axis") or {}
        c_path, _ = _resolve_moving_file(pdir, base, mv_files["coarse"])
        f_path, _ = _resolve_moving_file(pdir, base, mv_files["fine"])
        r_path, _ = _resolve_moving_file(pdir, base, mv_files["row"])
        enc = load_moving_encoded(c_path, f_path, r_path, axis)
        al = float(meta["allowable_MPa"])
        valid_mask = _moving_valid_mask(meta, int(enc["meta"]["n_vertices"]))
        u_peak = live_u_peaks(enc, [pins], 1.0 / al, valid_mask=valid_mask)[0]
        return _moving_entry_from_pins(pins, u_peak, valid_u_max, ref_val, u_ref)

    return {
        "scale": 1.0,
        "live_load_N": None,
        "ref_load_N": None,
        "u_peak_live": round(u_ref, 4),
        "status": "not_scalable",
        "reason": f"unknown scaling mode {mode!r} (nonlinear — not scaled)",
    }


def _peak_loads_for_field(
    meta: dict[str, Any],
    per_sample: list[dict[str, dict[str, Any]]],
    per_point: list[dict[str, dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    scaling = meta.get("scaling") or {}
    ch = scaling.get("channel")
    if not ch and scaling.get("mode") == "superposition":
        basis = scaling.get("basis") or []
        ch = basis[0]["channel"] if basis else None
    if not ch:
        return {}
    best_loads: dict[str, dict[str, Any]] = {}
    best_val = -1.0
    for ld in (*per_point, *per_sample):
        if ch in ld:
            v = abs(float(ld[ch]["value"]))
            if v > best_val:
                best_val = v
                best_loads = ld
    return best_loads


# Moving-load sample evaluations kept across requests (FE-MOVE): the live peaks are a pure function of the
# field files (path, size, mtime), the field's scaling block and the per-sample pins, all in the key. The viewer asks
# the same timeline more than once (shot answer, /api/fe_fields/scale fallback), and the peaks are about 70 % of
# that request's time; a 16-entry LRU (each entry: one list of per-sample dicts) answers repeats at once.
_MV_EVAL_CACHE: "OrderedDict[tuple, list[dict[str, Any]]]" = OrderedDict()
_MV_EVAL_CACHE_MAX = 16
_MV_EVAL_LOCK = threading.Lock()


def _mv_cache_get(key: tuple) -> list[dict[str, Any]] | None:
    with _MV_EVAL_LOCK:
        hit = _MV_EVAL_CACHE.get(key)
        if hit is not None:
            _MV_EVAL_CACHE.move_to_end(key)
        return hit


def _mv_cache_put(key: tuple, value: list[dict[str, Any]]) -> None:
    with _MV_EVAL_LOCK:
        _MV_EVAL_CACHE[key] = value
        _MV_EVAL_CACHE.move_to_end(key)
        while len(_MV_EVAL_CACHE) > _MV_EVAL_CACHE_MAX:
            _MV_EVAL_CACHE.popitem(last=False)


def compute_fe_scales(
    payload: dict[str, Any],
    sample_index: int | None = None,
    include_samples: bool = True,
    mesh_set: str | None = None,
    build: str | None = None,
    base_dir: Path | None = None,
) -> dict[str, Any]:
    """Compute live FE scale factors across a twin timeline payload for all discovered FE fields."""
    base = Path(base_dir or FE_FIELDS_DIR)
    cat = discover_fe_fields(mesh_set=mesh_set, build=build, base_dir=base)
    samples = payload.get("samples") or []
    per_sample = [fe_sample_loads(s) for s in samples]  # TWIN-FE-TIME: over-travel limb strain on the rear-stop samples
    per_point = [point_loads(pr) for pr in (payload.get("point_results") or [])]
    dry = (payload.get("shot") or {}).get("mode") == "dry_fire"

    out_fields: dict[str, Any] = {}
    for summary in cat["fields"]:
        # TWIN-FE-PICK: a mesh-set variant's meta and files sit in <part_dir>/<mesh_set>/ (meta_rel)
        jp = base / summary["meta_rel"] if summary.get("meta_rel") else base / summary["part_dir"] / f"{summary['case_id']}.json"
        part_dir = jp.parent
        meta = json.loads(jp.read_text(encoding="utf-8"))
        scaling = meta.get("scaling") or {}
        if bool(meta.get("scales_linearly", False)) and isinstance(scaling, dict) and scaling.get("mode") == "moving":
            mv_files = scaling.get("files") or {}
            c_path, _ = _resolve_moving_file(part_dir, base, mv_files["coarse"])
            f_path, _ = _resolve_moving_file(part_dir, base, mv_files["fine"])
            r_path, _ = _resolve_moving_file(part_dir, base, mv_files["row"])
            nc_src = meta.get("dmesh_not_converged")
            if nc_src is None:
                nc_src = meta.get("not_converged") or []
            nc_key = tuple(sorted({int(v) for nc in nc_src for v in (nc.get("vertices") or [])}))
            u_ref_val = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)
            pins_list = [_moving_pins_for_sample(scaling, s, sl) for s, sl in zip(samples, per_sample)]
            mv_key = (
                tuple((str(fp.resolve()), fp.stat().st_size, fp.stat().st_mtime_ns) for fp in (c_path, f_path, r_path)),
                float(meta["allowable_MPa"]),
                float(scaling.get("valid_u_max", 1.0)),
                scaling.get("ref_load_N"),
                u_ref_val,
                json.dumps(scaling.get("loads") or [], sort_keys=True),
                nc_key,
                tuple(tuple(p) for p in pins_list),
            )
            cached_eval = _mv_cache_get(mv_key)
            if cached_eval is not None:
                samples_eval = [dict(e) for e in cached_eval]
            else:
                al = float(meta["allowable_MPa"])
                valid_u_max = float(scaling.get("valid_u_max", 1.0))
                ref = scaling.get("ref_load_N")
                ref_val = round(float(ref), 3) if isinstance(ref, (int, float)) else None
                active_idx = [i for i, p in enumerate(pins_list) if p]
                if active_idx:
                    enc = load_moving_encoded(c_path, f_path, r_path, scaling.get("axis") or {})
                    valid_mask = _moving_valid_mask(meta, int(enc["meta"]["n_vertices"]))
                    peaks = live_u_peaks(enc, [pins_list[i] for i in active_idx], 1.0 / al, valid_mask=valid_mask)
                else:
                    peaks = []
                peak_by_idx = dict(zip(active_idx, peaks))
                samples_eval = [
                    _moving_entry_from_pins(
                        pins_list[i],
                        peak_by_idx.get(i, 0.0),
                        valid_u_max,
                        ref_val,
                        u_ref_val,
                    )
                    for i in range(len(samples))
                ]
                _mv_cache_put(mv_key, [dict(e) for e in samples_eval])
            samples_eval = [_moving_no_pin(e, smp) for e, smp in zip(samples_eval, samples)]  # TWIN-FE-TIME
            live_entries = [e for e in samples_eval if e.get("pins")]
            peak_entry = (
                max(live_entries, key=lambda e: float(e.get("u_peak_live") or 0.0))
                if live_entries
                else (
                    samples_eval[0]
                    if samples_eval
                    else evaluate_field_scale(meta, {}, base_dir=base, part_dir=part_dir)
                )
            )
            entry = {"peak": peak_entry}
            if include_samples:
                entry["samples"] = samples_eval
            if sample_index is not None and 0 <= sample_index < len(samples_eval):
                entry["sample"] = samples_eval[sample_index]
            out_fields[summary["id"]] = entry
            continue
        if bool(meta.get("scales_linearly", False)) and isinstance(scaling, dict) and scaling.get("mode") == "superposition":
            # GPU-2: one peak_u call for all samples; the peak entry is the sample with the highest live peak
            samples_eval = _superposition_samples(meta, part_dir, per_sample)
            # TWIN-FE-TIME: a sample of a real timeline without the field's loads is a range gap: no data, never the
            # baked reference (a sample without a string holder keeps the old no_load answer)
            samples_eval = [_no_data_entry(None, "no data: the sims give none of this field's loads at this sample "
                                                 f"(string holder '{smp.get('string_holder')}', a range gap)")
                            if e.get("status") == "no_load" and not e.get("no_data") and smp.get("string_holder") is not None else e
                            for e, smp in zip(samples_eval, samples)]
            ranked = [e for e in samples_eval if isinstance(e.get("u_peak_live"), (int, float)) and e["status"] != "no_load"]
            if ranked:
                peak_entry = max(ranked, key=lambda e: float(e["u_peak_live"]))
            else:
                pk_loads = _peak_loads_for_field(meta, per_sample, per_point)
                peak_entry = evaluate_field_scale(meta, pk_loads, base_dir=base, part_dir=part_dir)
            entry = {"peak": peak_entry}
            if include_samples:
                entry["samples"] = samples_eval
            if sample_index is not None and 0 <= sample_index < len(samples_eval):
                entry["sample"] = samples_eval[sample_index]
            out_fields[summary["id"]] = entry
            continue
        pk_loads = _peak_loads_for_field(meta, per_sample, per_point)
        entry: dict[str, Any] = {"peak": evaluate_field_scale(meta, pk_loads)}
        if include_samples:  # TWIN-GAB4: the sample goes with its loads (latch-chain fields read its string holder)
            entry["samples"] = [evaluate_field_scale(meta, sl, sample=s) for sl, s in zip(per_sample, samples)]
            if dry and meta.get("case_group") == "dry_fire":  # TWIN-DRYFIRE: follow the load, not the baked peak
                entry["samples"] = [_dry_fire_follow(meta, e, sl) for e, sl in zip(entry["samples"], per_sample)]
        if sample_index is not None and 0 <= sample_index < len(per_sample):
            entry["sample"] = evaluate_field_scale(meta, per_sample[sample_index], sample=samples[sample_index])
            if dry and meta.get("case_group") == "dry_fire":
                entry["sample"] = _dry_fire_follow(meta, entry["sample"], per_sample[sample_index])
        out_fields[summary["id"]] = entry

    return {
        "mesh_set": cat["mesh_set"],
        "glb_sha256": cat["glb_sha256"],
        "shot": payload.get("shot"),
        "n_samples": len(samples),
        "fields": out_fields,
    }


MISSING = "\u0000missing"
_SIG_MEMO: tuple[float, tuple[str, str | None], str] | None = None


def _same(a: Any, b: Any) -> bool:
    return type(a) is type(b) and a == b  # 1 and 1.0 and True stay different: the JSON text must come back equal


def transpose(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """rows -> {"n", "keys", "const", "cols", "dict"}; expand() gives the same rows back, key order included.

    A key missing from a row is not the same as a key holding None, so missing is stored as the marker below (it
    never occurs as a real value). A key whose value is the same in every row goes to "const"; other keys go to
    "cols" (one list of n values). A column of strings is stored as indices into "dict"[key]."""
    n = len(rows)
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    const: dict[str, Any] = {}
    cols: dict[str, list[Any]] = {}
    dic: dict[str, list[str]] = {}
    for k in keys:
        col = [r.get(k, MISSING) for r in rows]
        if all(_same(v, col[0]) for v in col):
            const[k] = col[0]
        elif all(isinstance(v, str) for v in col):
            names: list[str] = []
            index: dict[str, int] = {}
            idx = []
            for v in col:
                if v not in index:
                    index[v] = len(names)
                    names.append(v)
                idx.append(index[v])
            dic[k] = names
            cols[k] = idx
        else:
            cols[k] = col
    return {"n": n, "keys": keys, "const": const, "cols": cols, "dict": dic}


def expand(block: dict[str, Any]) -> list[dict[str, Any]]:
    """The inverse of transpose()."""
    out = []
    for i in range(block["n"]):
        row = {}
        for k in block["keys"]:
            if k in block["const"]:
                v = block["const"][k]
            else:
                v = block["cols"][k][i]
                if k in block["dict"]:
                    v = block["dict"][k][v]
            if v != MISSING:
                row[k] = v
        out.append(row)
    return out


def compact_scales(full: dict[str, Any]) -> dict[str, Any]:
    """compute_fe_scales(payload, include_samples=True) -> the block that rides in the shot answer as "fe_scales".

    Nothing is evaluated here: the numbers are the ones compute_fe_scales made, so a later change to
    evaluate_field_scale (GPU-2's true multi-load peak) needs no change in this function or in the page."""
    return {
        "format": "px2.fe_scales", "version": "1.0",
        "mesh_set": full["mesh_set"], "glb_sha256": full["glb_sha256"], "n_samples": full["n_samples"],
        "fields": {fid: {"peak": e["peak"], "samples_t": transpose(e["samples"])} for fid, e in full["fields"].items()},
    }


def expand_scales(block: dict[str, Any]) -> dict[str, Any]:
    """Back to the shape the page already reads: fields[id] = {"peak", "samples": [...]}."""
    return {
        "mesh_set": block["mesh_set"], "glb_sha256": block["glb_sha256"], "n_samples": block["n_samples"],
        "fields": {fid: {"peak": e["peak"], "samples": expand(e["samples_t"])} for fid, e in block["fields"].items()},
    }


def clear_fields_signature_cache() -> None:
    """Clear the one-second memo on fields_signature (for tests)."""
    global _SIG_MEMO
    _SIG_MEMO = None


def fields_signature(base_dir: Path, glb_sha256: str | None) -> str:
    """Changes when any field .json under base_dir is added, removed or rewritten, or the active mesh set changes.

    Only file names, sizes and modification times are read (no file is opened): kept for 1 s in a module memo."""
    global _SIG_MEMO
    now = time.monotonic()
    memo = _SIG_MEMO
    key = (str(base_dir), glb_sha256)
    if memo is not None and memo[1] == key and (now - memo[0]) < 1.0:
        return memo[2]
    h = hashlib.sha1(str(glb_sha256).encode())
    base = Path(base_dir)
    if base.is_dir():
        for part_dir in sorted(base.iterdir()):
            if not part_dir.is_dir() or part_dir.name.startswith(("_", ".")):
                continue
            # TWIN-FE-PICK: the mesh-set variants' metas (<part_dir>/<mesh_set>/*.json) count too
            for jp in sorted([*part_dir.glob("*.json"), *part_dir.glob("px2_*/*.json")]):
                if jp.name.startswith(("_", ".")):
                    continue
                st = jp.stat()
                h.update(f"{jp.relative_to(base).as_posix()}|{st.st_size}|{st.st_mtime_ns};".encode())
    val = h.hexdigest()[:16]
    _SIG_MEMO = (now, key, val)
    return val


def gz_hit_body(body_without_cache: str, key: str) -> bytes:
    """The bytes to keep in memory per (request key, effort, fe signature) and send as they are on every later hit.

    `body_without_cache` is the answer JSON ending in "}" with the effort and fe_scales blocks already spliced in
    and without the "cache" field. The "cache" field of a kept answer is by definition a memory hit."""
    cache = {"status": "hit (memory)", "seconds": 0.0, "key": key}
    text = body_without_cache[:-1] + ',"cache":' + json.dumps(cache) + "}"
    return gzip.compress(text.encode("utf-8"), compresslevel=6)
