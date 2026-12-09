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
import time
from functools import lru_cache
from pathlib import Path
from typing import Any

from px2_twin.core.paths import DATA_DIR, WEB_DIR
from px2_twin.twin.effort_timeline import point_loads, sample_loads

FE_FIELDS_DIR = DATA_DIR / "fe_fields"
MESHES_DIR = WEB_DIR / "3d" / "meshes"
ALLOWED_SUFFIXES = {".json", ".f16", ".f32", ".u16", ".u32"}


@lru_cache(maxsize=8)
def _glb_sha256(glb_path: str) -> str:
    return hashlib.sha256(Path(glb_path).read_bytes()).hexdigest()


def active_mesh_info(mesh_set: str | None = None, build: str | None = None) -> dict[str, str | None]:
    """Return active mesh_set id and its px2.glb SHA-256 (matching tools/fe/twin.py mesh_set_info)."""
    idx_path = MESHES_DIR / "index.json"
    if not idx_path.exists():
        return {"mesh_set": mesh_set, "glb_sha256": None}
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    ms = mesh_set or idx.get("builds", {}).get(build or "p2_pick") or idx.get("default")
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


def registry_accuracy(base_dir: Path | None = None) -> dict[tuple[str, str], dict[str, str]]:
    """VIEW-BLACK: ``(part, load_case) -> {"level", "note"}`` for every registered study whose manifest entry carries
    ``"accuracy"`` (DESIGN_LOCK: a field Gabriel lets in despite a failed accuracy check), read from ``manifest.json``
    and ``manifest.d/*.json`` (tools/fe/twin.py ``manifest_entries`` format), mirror parts included. Tolerant: an
    unreadable file is skipped (the exporter is the one that refuses bad registries)."""
    base = Path(base_dir or FE_FIELDS_DIR)
    files = [base / "manifest.json"]
    d = base / "manifest.d"
    if d.is_dir():
        files += sorted(d.glob("*.json"))
    out: dict[tuple[str, str], dict[str, str]] = {}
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
            for part in [e.get("part"), *(e.get("mirror_parts") or [])]:
                if isinstance(part, dict):  # dict form {part, mirror_y, mirror_z} (tools/fe/twin.py, LimbClamp entry)
                    part = part.get("part")
                if isinstance(part, str) and part and e.get("load_case"):
                    out[(part, e["load_case"])] = tag
    return out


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

    if base.is_dir():
        for part_dir in sorted(base.iterdir()):
            if not part_dir.is_dir() or part_dir.name.startswith("_") or part_dir.name.startswith("."):
                continue
            for jp in sorted(part_dir.glob("*.json")):
                if jp.name.startswith("_") or jp.name.startswith("."):
                    continue
                try:
                    meta = json.loads(jp.read_text(encoding="utf-8"))
                except (ValueError, OSError):
                    continue
                if meta.get("format") != "px2.fe_field":
                    continue
                stem = jp.stem
                files = meta.get("files") or {}
                vm_file = files.get("vm", f"{stem}.vm.f16")
                u_file = files.get("u", f"{stem}.u.f16")
                stale = bool(active_sha and meta.get("glb_sha256") and meta.get("glb_sha256") != active_sha)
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
                        "meta": _url_with_k(part_dir, jp.name),
                        "vm": _url_with_k(part_dir, vm_file),
                        "u": _url_with_k(part_dir, u_file),
                    },
                }
                acc = meta.get("accuracy") or accuracy.get((meta["part"], meta.get("load_case", stem)))
                if acc:  # VIEW-BLACK: only a field that carries it gets the key (others unchanged)
                    summary["accuracy"] = acc
                dm_rel = meta.get("display_mesh")
                dmesh_u_file = files.get("dmesh_u")
                if dm_rel and dmesh_u_file and (part_dir / dm_rel).is_file() and (part_dir / dmesh_u_file).is_file():
                    try:
                        dm_meta = json.loads((part_dir / dm_rel).read_text(encoding="utf-8"))
                    except (ValueError, OSError):
                        dm_meta = None
                    if isinstance(dm_meta, dict) and dm_meta.get("format") == "px2.fe_dmesh":
                        dm_files = dm_meta.get("files") or {}
                        dm_pos = dm_files.get("pos")
                        dm_lite = dm_files.get("lite")
                        dm_full = dm_files.get("full")
                        dm_stale = bool(active_sha and dm_meta.get("glb_sha256") and dm_meta.get("glb_sha256") != active_sha)
                        if (not stale and not dm_stale and dm_pos and dm_lite and dm_full
                                and (part_dir / dm_pos).is_file()
                                and (part_dir / dm_lite).is_file()
                                and (part_dir / dm_full).is_file()):
                            dm_urls: dict[str, Any] = {
                                "meta": _url_with_k(part_dir, dm_rel),
                                "pos": _url_with_k(part_dir, dm_pos),
                                "lite": _url_with_k(part_dir, dm_lite),
                                "full": _url_with_k(part_dir, dm_full),
                                "u": _url_with_k(part_dir, dmesh_u_file),
                            }
                            dmesh_vm_file = files.get("dmesh_vm")
                            if dmesh_vm_file and (part_dir / dmesh_vm_file).is_file():
                                dm_urls["vm"] = _url_with_k(part_dir, dmesh_vm_file)
                            sc_meta = meta.get("scaling") or {}
                            if sc_meta.get("mode") == "superposition":
                                basis_urls = [
                                    _url_with_k(part_dir, b["dmesh_tensor_f16"])
                                    for b in (sc_meta.get("basis") or [])
                                    if isinstance(b, dict) and b.get("dmesh_tensor_f16")
                                    and (part_dir / b["dmesh_tensor_f16"]).is_file()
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
                fields.append(summary)
                by_part.setdefault(meta["part"], []).append(summary)

    return {
        "mesh_set": ms_info["mesh_set"],
        "glb_sha256": active_sha,
        "parts": by_part,
        "fields": fields,
    }


def evaluate_field_scale(meta: dict[str, Any], loads: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Compute live scale factor and honesty guard status for one FE field at one set of loads."""
    scaling = meta.get("scaling")
    scales_lin = bool(meta.get("scales_linearly", False))
    u_ref = float((meta.get("governing_peak") or {}).get("twin_u") or 0.0)

    if not scales_lin or (isinstance(scaling, dict) and scaling.get("mode") == "none"):
        ref = scaling.get("ref_load_N") if isinstance(scaling, dict) else None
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
        if ch not in loads:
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
        basis = scaling.get("basis") or []
        weights: list[float] = []
        any_present = False
        for b in basis:
            ch = b["channel"]
            ref_b = float(b["ref_load_N"])
            if ch in loads and ref_b > 0:
                any_present = True
                weights.append(round(abs(float(loads[ch]["value"])) / ref_b, 6))
            else:
                weights.append(0.0)
        if not any_present:
            return {
                "scale": 1.0,
                "weights": [1.0 if i == 0 else 0.0 for i in range(len(basis))],
                "live_load_N": None,
                "ref_load_N": None,
                "u_peak_live": round(u_ref, 4),
                "status": "no_load",
                "reason": "no live superposition loads in this phase — showing baked reference",
            }
        max_w = max(weights) if weights else 1.0
        u_peak_live = u_ref * max_w
        if u_peak_live > valid_u_max:
            status, reason = "past_yield", "linear extrapolation past yield"
        else:
            status, reason = "scaled", "linear superposition weights"
        return {
            "scale": round(max_w, 6),
            "weights": weights,
            "live_load_N": None,
            "ref_load_N": None,
            "u_peak_live": round(u_peak_live, 4),
            "status": status,
            "reason": reason,
        }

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
    per_sample = [sample_loads(s) for s in samples]
    per_point = [point_loads(pr) for pr in (payload.get("point_results") or [])]

    out_fields: dict[str, Any] = {}
    for summary in cat["fields"]:
        jp = base / summary["part_dir"] / f"{summary['case_id']}.json"
        meta = json.loads(jp.read_text(encoding="utf-8"))
        pk_loads = _peak_loads_for_field(meta, per_sample, per_point)
        entry: dict[str, Any] = {"peak": evaluate_field_scale(meta, pk_loads)}
        if include_samples:
            entry["samples"] = [evaluate_field_scale(meta, sl) for sl in per_sample]
        if sample_index is not None and 0 <= sample_index < len(per_sample):
            entry["sample"] = evaluate_field_scale(meta, per_sample[sample_index])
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
            for jp in sorted(part_dir.glob("*.json")):
                if jp.name.startswith(("_", ".")):
                    continue
                st = jp.stat()
                h.update(f"{part_dir.name}/{jp.name}|{st.st_size}|{st.st_mtime_ns};".encode())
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
