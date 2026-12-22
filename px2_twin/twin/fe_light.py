"""DMESH-LITE-PEAK: how much the light (phone) level of an FE display mesh reads under the full one.

The light level draws the corner nodes of the FE surface only (tools/fe/twin.py ``fe_surface``), so a peak on a C3D10
mid-side node is not on it. ``light_level`` measures that from a field's exported files; the exporter stores the result
in the field's JSON as ``light_level``. ``light_accuracy`` turns it into the quiet "≈" marker (web/3d/fe_accuracy.js)
shown only while the light level is the one drawn. Nothing here changes a field, a mesh or a colour.

``python -m px2_twin.twin.fe_light`` adds the block to the exported fields that do not carry it (metadata only).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.twin.fe_moving import live_u_peaks, load_moving_encoded

LIGHT_TOL_PCT = 0.1    # a light level that reads its peak lower than this carries the marker (DMESH-LITE-PEAK acceptance)
PEAK_RADIUS_MM = 1.0   # the governing peak's own spot: farther nodes can belong to another stress concentration


def light_level(field_dir: Path, meta: dict[str, Any], base_dir: Path | None = None) -> dict[str, Any] | None:
    """The ``light_level`` block of a field with a display mesh (None without one).

    ``reads_low_pct``: the highest light vertex within 1 mm of the governing FE peak against that peak, at the exported
    load. ``moving_reads_low_pct_max``: moving-load fields only, the worst case over the pin positions, one load at a
    time, of the part's highest light vertex against its highest full one (the ratio does not depend on the force)."""
    if not meta.get("display_mesh"):
        return None
    d = Path(field_dir)
    base = Path(base_dir) if base_dir is not None else d.parent
    dm = json.loads((d / meta["display_mesh"]).read_text(encoding="utf-8"))
    n_lite, n_full = int(dm["n_lite"]), int(dm["n_full"])
    vm = np.fromfile(d / meta["files"]["dmesh_vm"], dtype="<f2").astype(float)
    pos = np.fromfile(d / dm["files"]["pos"], dtype="<f4").reshape(-1, 3).astype(float)
    valid = np.ones(n_full, dtype=bool)
    for nc in meta.get("dmesh_not_converged") or []:
        valid[np.asarray(nc.get("vertices") or [], dtype=int)] = False
    peak = float(meta["governing_peak"]["fe_vm_MPa"])
    dist = np.linalg.norm(pos - np.asarray(meta["governing_peak"]["fe_at_B"], float), axis=1)
    lite_ok = valid[:n_lite]
    near = lite_ok & (dist[:n_lite] <= PEAK_RADIUS_MM)
    if not near.any():     # coarser than 1 mm there: the nearest light vertex is what the picture shows
        near = np.zeros(n_lite, dtype=bool)
        near[int(np.argmin(np.where(lite_ok, dist[:n_lite], np.inf)))] = True
    shown = float(vm[:n_lite][near].max())
    out: dict[str, Any] = {
        "governing_vm_MPa": round(peak, 2),
        "light_vm_MPa": round(shown, 2),
        "reads_low_pct": round(100.0 * (1.0 - shown / peak), 2) if peak > 0 else 0.0,
    }
    sc = meta.get("scaling") or {}
    if sc.get("mode") == "moving":
        files = {k: (d / v if (d / v).is_file() else base / v) for k, v in sc["files"].items()}
        enc = load_moving_encoded(files["coarse"], files["fine"], files["row"], sc["axis"])
        pins = []
        for ld in sc["loads"]:
            s0, n = int(ld["path"]["station0"]), int(ld["path"]["n"])
            pins += [[(float(q), 1.0)] for q in range(s0, s0 + n)]
        full = np.asarray(live_u_peaks(enc, pins, 1.0, valid_mask=valid))
        lite = np.asarray(live_u_peaks(enc, pins, 1.0, valid_mask=valid & (np.arange(n_full) < n_lite)))
        on = full > 0.0
        out["moving_reads_low_pct_max"] = round(float(100.0 * (1.0 - lite[on] / full[on]).max()), 2) if on.any() else 0.0
        out["n_positions"] = int(on.sum())
    return out


def light_accuracy(meta: dict[str, Any], accuracy: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """The marker of the light level, {"level", "note"} (the field's own accuracy tag, when it has one, comes first in
    the same mark), or None when the light level shows the peak within ``LIGHT_TOL_PCT`` at every load it can draw."""
    ll = meta.get("light_level")
    if not ll:
        return None
    here, moving = float(ll["reads_low_pct"]), float(ll.get("moving_reads_low_pct_max") or 0.0)
    if max(here, moving) <= LIGHT_TOL_PCT:
        return None
    said = []
    if here > LIGHT_TOL_PCT:
        said.append(f"at the reference load the peak reads {ll['light_vm_MPa']:.0f} instead of {ll['governing_vm_MPa']:.0f} MPa "
                    f"({here:.1f} % low)")
    if moving > LIGHT_TOL_PCT:
        said.append(f"with a pin elsewhere along its path the highest value reads up to {moving:.1f} % low")
    note = f"Light (phone) picture, fewer points than the full one: {'; '.join(said)}. Full detail shows the peak."
    if accuracy:
        return {"level": accuracy["level"], "note": f"{note} {accuracy.get('note', '')}".strip()}
    return {"level": "reads low", "note": note}


def main() -> int:
    from px2_twin.twin.fe_fields import FE_FIELDS_DIR as root

    for jp in sorted([*root.glob("[!_.]*/*.json"), *root.glob("[!_.]*/px2_*/*.json")]):
        text = jp.read_text(encoding="utf-8")
        meta = json.loads(text)
        if meta.get("format") != "px2.fe_field" or not meta.get("display_mesh") or meta.get("light_level"):
            continue
        meta["light_level"] = light_level(jp.parent, meta, base_dir=root)
        jp.write_text(json.dumps(meta, indent=1) + ("\n" if text.endswith("\n") else ""), encoding="utf-8", newline="\n")
        print(jp.relative_to(root).as_posix(), meta["light_level"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
