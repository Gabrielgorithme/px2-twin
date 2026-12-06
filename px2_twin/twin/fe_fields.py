"""Read-only FE field discovery, path validation, and live parameter scaling for the 3D twin.

No physics here (TWIN-PLAN 3.2): reads pre-baked CalculiX fields from ``data/fe_fields/`` and computes scalar /
superposition scaling factors from the twin timeline's simulated load channels (``effort_timeline.sample_loads`` and
``point_loads``), enforcing honesty guards for nonlinear studies, extrapolation past yield, load-ratio drift, and
stale GLB hashes.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from px2_twin.core.paths import DATA_DIR, WEB_DIR
from px2_twin.twin.effort_timeline import point_loads, sample_loads

FE_FIELDS_DIR = DATA_DIR / "fe_fields"
MESHES_DIR = WEB_DIR / "3d" / "meshes"
ALLOWED_SUFFIXES = {".json", ".f16"}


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
                        "meta": f"/api/fe_fields/{part_dir.name}/{jp.name}",
                        "vm": f"/api/fe_fields/{part_dir.name}/{vm_file}",
                        "u": f"/api/fe_fields/{part_dir.name}/{u_file}",
                    },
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
