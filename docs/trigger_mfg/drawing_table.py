"""TRIG-MFG: frame-B lines and arcs of the changed trigger features, for the CAD-D drawing table.

    python docs/trigger_mfg/drawing_table.py   -> docs/trigger_mfg/drawing_table.json (+ markdown rows on stdout)
Geometry only (nut_geom.NEWD, block_geom 'pin'); every value is a drawing value, nothing simulated or measured.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import block_geom as BG  # noqa: E402
import nut_geom as NG  # noqa: E402

OUT = HERE / "drawing_table.json"


def fmt(p):
    return f"({p[0]:.4f}, {p[1]:.4f})"


def nut_rows():
    rows = []
    for part, o in zip(("insert", "nut pocket"), NG.outlines(NG.NEWD)):
        for kind, p0, p1, c, r, tag in o.prims:
            if not tag or tag == "above the catch face":
                continue
            row = {"part": part, "feature": tag, "type": kind, "start_B": NG.to_B(*p0).round(4).tolist(),
                   "end_B": NG.to_B(*p1).round(4).tolist()}
            if kind == "arc":
                row["centre_B"] = NG.to_B(*c).round(4).tolist()
                row["R"] = round(r, 4)
            rows.append(row)
    return rows


def block_rows():
    K = BG.to_B(BG.U_END, 0.0)
    rows = [
        {"part": "trigger pocket", "feature": "floor/end-wall corner fillet R0.60 (Ø1 end mill)", "type": "arc",
         "start_B": BG.to_B(BG.U_END - BG.R_K, 0.0).round(4).tolist(), "end_B": BG.to_B(BG.U_END, BG.R_K).round(4).tolist(),
         "centre_B": BG.to_B(BG.U_END - BG.R_K, BG.R_K).round(4).tolist(), "R": BG.R_K},
        {"part": "trigger pocket", "feature": "end wall stops; chamfer to the 7075 face (removes the 0.04-0.18 sliver)",
         "type": "line", "start_B": BG.to_B(BG.U_END, BG.V_TOP).round(4).tolist(),
         "end_B": BG.to_B(BG.U_END + BG.U_CH, 1.85).round(4).tolist()},
        {"part": "release block", "feature": "lower back corner chamfer 0.65 x 45 deg (clears the R0.60 fillet)",
         "type": "line", "start_B": BG.to_B(BG.U_END - BG.CH_K, 0.0).round(4).tolist(),
         "end_B": BG.to_B(BG.U_END, BG.CH_K).round(4).tolist()},
        {"part": "release block", "feature": "dowel hole Ø1.05 +0.01/0 through 7.0 (wire, start hole)", "type": "circle",
         "centre_B": BG.to_B(*BG.PIN_UV).round(4).tolist(), "R": BG.PIN_HOLE / 2},
        {"part": "trigger halves", "feature": "block recess: each half cut from its inner face (y 0) to the recess floor "
         "|y| 3.50 +0.01/0 over the block footprint; 7075 cheek |y| 3.50-5.25 (half 0-5.25 at the pad)", "type": "note"},
        {"part": "trigger halves", "feature": "dowel hole Ø1.000 H7 (+0.010/0), 1.20 +0.05/0 deep measured from the recess "
         "floor |y| 3.50 (bottom at |y| 4.70-4.75), flat bottom (Ø1 end-mill plunge, same set-up as the recess); "
         "wall to the outer face |y| 5.25: 0.50-0.55", "type": "circle", "centre_B": BG.to_B(*BG.PIN_UV).round(4).tolist(),
         "R": 0.5, "y_from": 3.50, "y_to": [4.70, 4.75]},
        {"part": "dowel", "feature": "Ø1 m6 hardened dowel (58-62 HRC), L 9.30 -0.05/0 (ISO 8734 Ø1 x 10 ground to "
         "length, or a configurable-length pin); end play 0.09-0.25, engagement 1.00-1.25 per side", "type": "note"},
    ]
    rows.append({"part": "reference", "feature": "corner K (floor line meets end-wall line)", "type": "point",
                 "start_B": K.round(4).tolist()})
    return rows


def main():
    rows = nut_rows() + block_rows()
    OUT.write_text(json.dumps({"doc": __doc__.split("\n\n")[0], "rows": rows}, indent=1) + "\n", encoding="utf-8",
                   newline="\n")
    for r in rows:
        geo = (f"{fmt(r['start_B'])} -> {fmt(r['end_B'])}" if "end_B" in r else
               (fmt(r["start_B"]) if "start_B" in r else ""))
        if r["type"] == "note":
            geo = "-"
        if "centre_B" in r:
            geo += f", centre {fmt(r['centre_B'])} R{r['R']:.4f}".lstrip(", ")
        print(f"| {r['part']} | {r['feature']} | {r['type']} | {geo} |")


if __name__ == "__main__":
    main()
