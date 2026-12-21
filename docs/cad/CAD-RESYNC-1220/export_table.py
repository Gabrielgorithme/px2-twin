"""CAD-RESYNC-1220: every FE field exported on a mesh set, with its self-check numbers as the exporter stored them
(vertex check: governing peak twin vs FE, nearest-vertex distances; display-mesh self-check: closed surface, area vs the
twin part, corner distance to the twin surface). Nothing is recomputed or masked: a field without a display mesh is
listed with the reason its manifest entry gives.

    python docs/cad/CAD-RESYNC-1220/export_table.py px2_2026-12-21 -> docs/cad/CAD-RESYNC-1220/export_selfcheck.json
"""
import glob
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main(mesh_set):
    rows = []
    for p in sorted(glob.glob(str(REPO / "data" / "fe_fields" / "*" / "*.json"))):
        if os.path.basename(p).startswith("dmesh_"):
            continue
        try:
            f = json.loads(Path(p).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if not isinstance(f, dict) or f.get("mesh_set") != mesh_set:
            continue
        ck = f.get("check", {})
        r = dict(field=Path(p).relative_to(REPO / "data" / "fe_fields").as_posix(), part=f.get("part"),
                 fe_key=f.get("fe_key"), kind=f.get("field_kind", "fe"),
                 governing_twin_MPa=(f.get("governing_peak") or {}).get("twin_vm_MPa"),
                 governing_fe_MPa=(f.get("governing_peak") or {}).get("fe_vm_MPa"),
                 twin_u=(f.get("governing_peak") or {}).get("twin_u"),
                 peak_diff_pct=ck.get("peak_value_diff_pct"), within_5pct=ck.get("peak_value_within_5pct"),
                 max_vertex_to_fe_mm=ck.get("max_vertex_to_fe_mm"), allow_cad_mismatch=f.get("allow_cad_mismatch"),
                 cad_mismatch_note=f.get("cad_mismatch_note"))
        if f.get("display_mesh"):
            dj = json.loads((Path(p).parent / f["display_mesh"]).read_text(encoding="utf-8"))
            r["dmesh"] = {k: v for k, v in dj.items() if not isinstance(v, (list, dict)) or k in ("self_check", "check",
                                                                                                    "region_check")}
        else:
            r["dmesh"] = None
        rows.append(r)
    out = {"mesh_set": mesh_set, "n_fields": len(rows),
           "n_with_display_mesh": sum(1 for r in rows if r["dmesh"]), "fields": rows}
    (HERE / "export_selfcheck.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8",
                                                 newline="\n")
    print(out["n_fields"], "fields,", out["n_with_display_mesh"], "with a display mesh")
    for r in rows:
        if not r["dmesh"]:
            print("  no display mesh:", r["field"], r["kind"], r["allow_cad_mismatch"], r["peak_diff_pct"])
    return out


if __name__ == "__main__":
    main(sys.argv[1])
