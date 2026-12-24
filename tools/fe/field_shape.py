"""TRIGGER-FIELD: is every registered FE field a solve of the shape the twin shows now?

data/fe_fields/field_shapes.json holds one row per field target: its solve (fe_key), where the solved shape came from, and
that shape's fingerprint: volume, area and the three principal moments of inertia of the part's mesh, the same however the
part is turned, moved or mirrored. check() compares it with the part shown today. A difference means the CAD has changed
since the solve: re-solve and confirm, or mark the row "older" {"note", "until"}: the page then says "older shape" on it.
    python -m tools.fe.field_shape check
    python -m tools.fe.field_shape confirm PART LOAD_CASE (--step FILE | --mesh-set ID) [--note TEXT]
confirm refuses a STEP whose volume is not the accepted CAD part's (0.02 %; the trigger's 0.13 mm trim was 0.07 %).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os

import numpy as np

from . import twin
from .case import REPO, FEError

ROWS = twin.FIELDS / "field_shapes.json"
REFERENCE = REPO / "data" / "cad_sync" / "reference.json"
TOL = 3e-5            # largest change seen between mesh sets on a part the CAD did not touch: 6e-6
STEP_TOL = 2e-4
KEYS = ("volume_mm3", "area_mm2", "inertia_mm5")


def targets() -> list[tuple[dict, str]]:
    """(manifest entry, twin node) of every registered field, mirror parts included."""
    out = []
    for e in twin.manifest_entries():
        out.append((e, e.get("twin_part", e["part"])))
        out += [(e, m if isinstance(m, str) else m["part"]) for m in e.get("mirror_parts", [])]
    return out


def fingerprint(part: str, mesh_set: str | None = None) -> dict:
    m = twin.part_mesh(part, mesh_set)
    return {"volume_mm3": round(abs(float(m.volume)), 4), "area_mm2": round(float(m.area), 4),
            "inertia_mm5": np.round(np.sort(np.abs(m.principal_inertia_components)), 3).tolist()}


def difference(a: dict, b: dict) -> float:
    """Largest relative difference between two fingerprints."""
    va, vb = (np.hstack([np.ravel(f[k]) for k in KEYS]) for f in (a, b))
    return float(np.max(np.abs(va / vb - 1.0)))


def rows() -> dict[tuple[str, str], dict]:
    return {(r["part"], r["load_case"]): r for r in json.loads(ROWS.read_text(encoding="utf-8"))["rows"]}


def check(mesh_set: str | None = None, got: dict | None = None) -> list[str]:
    """One line per field that is wrong: no row, a row of another solve, an older shape not marked, a mark no longer due."""
    got = rows() if got is None else got
    shown: dict[str, dict] = {}
    out, seen = [], set()
    for e, part in targets():
        k = (part, e["load_case"])
        seen.add(k)
        r = got.get(k)
        solve = e.get("fe_key")
        if r is None or r["fe_key"] != solve:
            out.append(f"{part} / {k[1]}: solve {solve} has no row in field_shapes.json (confirm it)")
            continue
        if part not in shown:
            shown[part] = fingerprint(part, mesh_set)
        d = difference(r["shape"], shown[part])
        if d > TOL and not r.get("older"):
            out.append(f"{part} / {k[1]}: solve {solve} is of an older shape ({100 * d:.3f} % off the part shown)")
        elif d <= TOL and r.get("older"):
            out.append(f"{part} / {k[1]}: marked older, but the shape is today's: drop the mark")
    return out + [f"{p} / {c}: row without a registered field" for p, c in got if (p, c) not in seen]


def step_volume(path) -> float:
    import gmsh

    from px2_twin.sims.carriage_statics.plate_notch_round import _restore_process_env
    env0 = dict(os.environ)
    gmsh.initialize()               # cuts the Windows PATH short behind os.environ's back: git is then not found
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        return float(sum(gmsh.model.occ.getMass(3, t) for _, t in gmsh.model.getEntities(3)))
    finally:
        gmsh.finalize()
        _restore_process_env(env0)


def make_row(entry: dict, part: str, step: str | None = None, mesh_set: str | None = None, note: str = "",
             older: dict | None = None) -> dict:
    """The row of one field. step: the solved solid's STEP, checked against the accepted CAD part's volume; the
    fingerprint is then the shown part's. mesh_set: the set whose part was solved, or is identical to the solved CAD."""
    src: dict = {}
    if step:
        name = part.split("#")[0]
        cad = json.loads(REFERENCE.read_text(encoding="utf-8"))["parts"][name]["volume_mm3"]
        v = step_volume(REPO / step)
        if abs(v / cad - 1.0) > STEP_TOL:
            raise FEError(f"{step}: {v:.2f} mm3, the CAD's {name} has {cad:.2f} mm3: not today's shape")
        src = {"step": step, "sha256": hashlib.sha256((REPO / step).read_bytes()).hexdigest()[:16],
               "volume_mm3": round(v, 3), "cad_mm3": cad}
        shape = fingerprint(part)
    elif mesh_set:
        src, shape = {"mesh_set": mesh_set}, fingerprint(part, mesh_set)
    else:
        raise FEError("give the solved shape: a STEP or a mesh set")
    if note:
        src["note"] = note
    row = {"part": part, "load_case": entry["load_case"], "fe_key": entry.get("fe_key"), "source": src, "shape": shape}
    if older:
        row["older"] = older
    return row


def write(new: list[dict]) -> None:
    got = rows() if ROWS.exists() else {}
    got.update({(r["part"], r["load_case"]): r for r in new})
    live = {(p, e["load_case"]) for e, p in targets()}
    out = {"format": "px2.field_shapes", "about": "shape each registered FE field was solved on (tools/fe/field_shape.py)",
           "rows": [got[k] for k in sorted(got) if k in live]}
    ROWS.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.fe.field_shape")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    c = sub.add_parser("confirm")
    c.add_argument("part")
    c.add_argument("load_case")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--step")
    g.add_argument("--mesh-set")
    c.add_argument("--note", default="")
    a = ap.parse_args(argv)
    if a.cmd == "confirm":
        hit = [e for e, p in targets() if (p, e["load_case"]) == (a.part, a.load_case)]
        if not hit:
            raise FEError(f"no registered field {a.part} / {a.load_case}")
        write([make_row(hit[0], a.part, a.step, a.mesh_set, a.note)])
    bad = check()
    print("\n".join(bad) or f"{len(rows())} fields: every shape is the part shown, or marked older")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
