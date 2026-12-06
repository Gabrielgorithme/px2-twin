"""CAD-SYNC: the Tensioner FE runs behind the handoff, summarised into docs/cad/CAD-SYNC/fe_summary.json.

Three series of docs/tens_root/sync_fe.py (records in scratch/cad_sync/fe/, not committed: 50 kB each):
- WLmodel (L0 only): TENS-ROOT2's own WL model (geom_occ, root2.SERIES["WL"]) written as a STEP in the part frame by
  `export_model` below and sent through the STEP pipeline: the check that import, placement, half cut, mesh and
  solve reproduce TENS-ROOT2 (its WL|clamp|L0 record in docs/tens_root/fe_runs2.jsonl, same level, same cases);
- A3 (L0-L2): the Tensioner as CAD-A3 drew it (data/cad_exports/2026-12-05_CAD-SYNC_raw/Tensioner_2026-12-04_CAD-A3.step);
- Tensioner_2026-12-05_sim (L0-L2): the part after Gabriel's 12-04 touch-up, exported by `cad_sync sim Tensioner`.

    python docs/cad/CAD-SYNC/fe_summary.py export <out.step>   # TENS-ROOT2's model as a STEP (part frame)
    python docs/cad/CAD-SYNC/fe_summary.py                     # writes fe_summary.json from the records
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs" / "tens_root"))
sys.path.insert(0, str(REPO / "docs" / "tens_opt"))
import sync_fe  # noqa: E402


def export_model(out):
    import gmsh
    import geom_occ
    import root2
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.add("m")
        geom_occ.build_occ(root2.SERIES["WL"]["geom"])
        gmsh.model.occ.synchronize()
        v = gmsh.model.getEntities(3)
        ox, oy, oz = sync_fe.PART_ORIGIN_B
        gmsh.model.occ.translate(v, -ox, -oy, -oz)
        gmsh.model.occ.rotate(v, 0, 0, 0, 1, 0, 0, -math.pi / 2)
        gmsh.model.occ.synchronize()
        gmsh.write(str(out))
    finally:
        gmsh.finalize()
    print(out, sync_fe.placed_half(out))


def peaks(rec):
    return {f"{c}|{r}": dict(per_kN=v["regions"][r][0]["vm"], at=v["regions"][r][0]["at"])
            for c, v in rec["cases"].items() for r in ("root", "wing")}


def main():
    fe = sync_fe.OUT_DIR
    wl0 = next(json.loads(s) for s in (REPO / "docs/tens_root/fe_runs2.jsonl").read_text().splitlines()
               if json.loads(s)["job"]["tag"] == "WL|clamp|L0")
    out = dict(about=__doc__.split("\n\n")[0], label="simulated (linear FE, TET10; E, nu and yields assumed as TENS-ROOT2)")
    m0 = sync_fe.records(fe / "WLmodel.jsonl")[0]
    pw, pm = peaks(wl0), peaks(m0)
    out["pipeline_check_L0"] = {k: dict(tens_root2_L0=pw[k]["per_kN"], step_pipeline_L0=pm[k]["per_kN"],
                                        diff_pct=round(100 * (pm[k]["per_kN"] / pw[k]["per_kN"] - 1), 1),
                                        at_tens_root2=pw[k]["at"], at_pipeline=pm[k]["at"])
                                for k in pw if k in pm}
    out["n_tet_L0"] = dict(tens_root2=wl0["n_tet"], step_pipeline=m0["n_tet"])
    for tag in ("A3", "Tensioner_2026-12-05_sim"):
        recs = sync_fe.records(fe / f"{tag}.jsonl")
        if recs:
            out[tag] = sync_fe.verdict(recs)
    p = Path(__file__).with_name("fe_summary.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("wrote", p)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        export_model(sys.argv[2])
    else:
        main()
