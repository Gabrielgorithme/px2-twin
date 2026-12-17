"""SEAR-CHK: the sear's three plate profiles as read from the CAD (SolidWorks, Sear.SLDPRT opened read-only 2026-12-16
14:4x, file saved 2026-12-16 09:33 by SEAR-BUSH session 2; nothing saved). The largest planar face of each body was
tessellated (chord 1 um) by the SolidWorks API into scratch/sear_chk_profiles_raw.json (git-ignored, raw read);
this script turns it into polygons in frame B at the part's own pose (B = sear pivot - part xy: checked on the lock pin
B(-199.4734, 11.0608) and the nose dowel B(-192.1337, 15.1907)) and writes docs/sear_chk/cad_profiles.json.

    python docs/sear_chk/cad_profiles.py
Labels: measured (CAD geometry read back)."""
import json
from pathlib import Path

from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PS = (-195.4327, 9.5901)                 # sear pivot, frame B (CAD-D)
NAMES = {"Sear centre plate": "centre", "Sear cheek -Y": "cheek_m", "Sear cheek +Y": "cheek_p"}


def to_B(p):
    return (round(PS[0] - p[0], 5), round(PS[1] - p[1], 5))


def main():
    raw = json.loads((ROOT / "scratch" / "sear_chk_profiles_raw.json").read_text())
    out = {"_labels": "measured: CAD read-back of Sear.SLDPRT (SEAR-BUSH session 2 save, 2026-12-16 09:33), frame B, "
                      "part pose (the old latch pose; SEAR-BUSH latches it 2.79 deg further closed in the assembly)",
           "pivot_B": PS, "plates": {}}
    for name, d in raw.items():
        lines = [LineString([to_B(p) for p in e["seg"]]) for lp in d["loops"] for e in lp["edges"] if len(e["seg"]) > 1]
        polys = list(polygonize(unary_union(lines)))
        poly = max(polys, key=lambda g: g.area)
        mp = d["mass_props"]
        out["plates"][NAMES[name]] = {
            "face_area_cad_mm2": round(d["area_mm2"], 4), "area_polygon_mm2": round(poly.area, 4),
            "thickness_mm": {"centre": 7.0}.get(NAMES[name], 1.75),
            "mass_g_steel_7850": round(mp[5] * 1e3, 4),
            "centroid_B": to_B((mp[0] * 1e3, mp[1] * 1e3)),
            "Izz_centroid_kg_m2": mp[8], "volume_mm3": round(mp[3] * 1e9, 3),
            "exterior": [list(c) for c in poly.exterior.coords],
            "holes": [[list(c) for c in r.coords] for r in poly.interiors]}
        print(NAMES[name], "area poly %.4f vs CAD %.4f, holes %d" % (poly.area, d["area_mm2"], len(poly.interiors)))
    (HERE / "cad_profiles.json").write_text(json.dumps(out, indent=0) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
