"""CAD-RESYNC-1219: cylindrical faces of a plate near a point, in Gabriel's file and in SEAR-CAD's pre-edit archive copy
(read-only, nothing saved). Answers what the r 0.9 cylinder at part (-21.04, 69.73) of SliderBody_MidPlateV2 became.

    python docs/cad/CAD-RESYNC-1219/sw_cyl_check.py <out.json> <file1> <file2> ...
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, ".")
from tools import cad_sync_sw as S  # noqa: E402

P = (-21.0394, 69.7286)


def cyls(doc, r_max=3.0, near=12.0):
    out = []
    for b in S._bodies(doc):
        for f in b.GetFaces() or ():
            f = S.cast(f, "IFace2")
            s = S.cast(f.GetSurface(), "ISurface")
            if not s.IsCylinder():
                continue
            cp = list(s.CylinderParams)
            c = [v * 1e3 for v in cp[0:3]]
            r = cp[6] * 1e3
            if r <= r_max and math.dist(c[:2], P) <= near:
                out.append({"r": round(r, 4), "c": [round(v, 4) for v in c], "ax": [round(v, 4) for v in cp[3:6]],
                            "area_mm2": round(f.GetArea() * 1e6, 4)})
    return out


def main(out, *files):
    before = S.cad_file_list()
    sw = S.connect()
    res = {}
    for fp in files:
        doc = S.open_part(sw, Path(fp))
        try:
            res[fp] = {"volume_mm3": S._mass_props(doc)["volume_mm3"], "cyl_near": cyls(doc)}
        finally:
            S.close_doc(sw, doc)
    after = S.cad_file_list()
    res["_cad_identical_after"] = before == after
    Path(out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
