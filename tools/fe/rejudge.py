"""Re-judge the exported FE fields at a new allowable without touching a stress (ALLOWABLE-7075, 12-21).

`twin.export_all` re-maps a field from its solve when the manifest's allowable changes. Two kinds of field do not need
that, or cannot have it:
- the variants kept on an older mesh set (data/fe_fields/<part>/<mesh_set>/, tools/fe/meshset_fields.py): export_all
  never writes them;
- the moving-load fields: a new allowable only changes how finely the texture *may* be rounded (eps = 0.5 % of the
  allowable), so a re-export would add 60 MB of new textures holding the same stresses. A texture made for a lower
  allowable is finer than needed, and is kept.
For these: u = vm / allowable from the field's own vm file, and the allowable, its name and every u in the meta. The vm
and tensor files are never written. The allowable and its name are the registered study's (manifest.json, manifest.d).

    python -m tools.fe.rejudge [--check]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .twin import FIELDS, _safe, manifest_entries


def registered() -> dict[tuple[str, str], tuple[float, str]]:
    """(part folder, load case) -> (allowable, name) of every registered study and its mirrors."""
    out = {}
    for e in manifest_entries():
        if e.get("beam_field") or e.get("allowable_MPa") is None:
            continue
        for p in [e["part"], *(m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", []))]:
            out[(_safe(p), e["load_case"])] = (float(e["allowable_MPa"]), e["allowable_name"])
    return out


def _requote(meta: dict, al: float, name: str) -> None:
    old = float(meta["allowable_MPa"])
    meta["allowable_MPa"], meta["allowable_name"] = al, name
    gp = meta.get("governing_peak") or {}
    if "twin_u" in gp:
        gp["twin_u"] = round(gp["twin_vm_MPa"] / al, 4)
    up = meta.get("unmasked_part_max") or {}
    if up.get("u") is not None:
        up["u"] = round(float(up["u"]) * old / al, 4)


def rejudge(fields: Path = FIELDS, check_only: bool = False, moving_only_main: bool = True) -> list[dict]:
    reg = registered()
    done = []
    for jp in sorted(fields.glob("*/*.json")) + sorted(fields.glob("*/px2_*/*.json")):
        rel = jp.relative_to(fields)
        if rel.parts[0].startswith(("_", "manifest")) or jp.name.startswith("dmesh_"):
            continue
        variant = len(rel.parts) == 3
        want = reg.get((rel.parts[0], jp.stem))
        if want is None:
            continue
        raw = jp.read_text(encoding="utf-8")
        meta = json.loads(raw)
        if meta.get("format") != "px2.fe_field" or (float(meta["allowable_MPa"]), meta["allowable_name"]) == want:
            continue
        if not str(meta["allowable_name"]).startswith(("6061", "7075")):
            continue   # another material: the 12-14 sear was a 4140 plate sear, solved and judged as steel
        if not variant and moving_only_main and (meta.get("scaling") or {}).get("mode") != "moving":
            continue   # export_all's job
        rec = dict(field=rel.as_posix(), old=float(meta["allowable_MPa"]), new=want[0],
                   u_old=(meta.get("governing_peak") or {}).get("twin_u"))
        _requote(meta, *want)
        rec["u_new"] = (meta.get("governing_peak") or {}).get("twin_u")
        done.append(rec)
        if check_only:
            continue
        for v, u in (("vm", "u"), ("dmesh_vm", "dmesh_u")):
            if v in meta["files"]:
                vm = np.frombuffer((jp.parent / meta["files"][v]).read_bytes(), "<f2").astype(float)
                (jp.parent / meta["files"][u]).write_bytes((vm / want[0]).astype("<f2").tobytes())
        jp.write_text(json.dumps(meta, indent=1) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8", newline="\n")
    return done


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="list the fields that would change, write nothing")
    for r in rejudge(check_only=ap.parse_args().check):
        print(f"{r['field']}: {r['old']:g} -> {r['new']:g} MPa, u {r['u_old']} -> {r['u_new']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
