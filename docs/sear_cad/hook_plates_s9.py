"""SEAR-CAD session 9: the hook's cheek band and Gabriel's trigger against the frame plates READ TODAY from his
untouched CAD (docs/sear_cad/plates_rb_s9.json, PX2.SLDASM Load, read-only), not the 11-30 snapshot hw_geom.plates()
loads (it predates the STOPS-CAD boss).

The trigger half TriggerLeft spans y_B 0..5.25 (part z -5.25..0); the mid plate SliderBody_MidPlateV2 spans y_B
3.5..7.5 (its mirror -7.5..-3.5 faces TriggerRight the same way). So only the band y_B 3.5..5.25 (part z -1.75..0, the
hook's "cheek band") can meet a mid plate; the centre band (y_B 0..3.5) meets no plate. Each part is swept over the
trigger's travel (rest -0.95 to overtravel 19.871 deg, 0.25 deg steps, rotation about the trigger pivot).

    python docs/sear_cad/hook_plates_s9.py [hook_json]   -> docs/sear_cad/hook_plates_s9.json
hook_json: a partb_geom-style file with "cheek" and "centre" loops in model mm (default partb_geom.json).
Labels: plate and trigger outlines read from the CAD (SolidWorks face triangulation, chord error about 0.01 mm);
hook outline simulated (hook.py / partb_geom.py); clearances simulated (2D sweeps).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import partb_geom as PG  # noqa: E402
from design_point import TH_OVER, TH_REST  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, shape  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

PT = tuple(PG.T)


def to_B_poly(pts_m):
    return Polygon([PG.to_B(p) for p in pts_m]).buffer(0)


def trig_levels(path, zmin, zmax):
    """Union of the outer regions of the trigger's z-faces with zmin <= z <= zmax, in B at twin trigger angle 0."""
    F = json.loads(Path(path).read_text(encoding="utf-8"))
    polys = []
    for z, loops in F.items():
        if zmin - 1e-6 <= float(z) <= zmax + 1e-6:
            polys += [to_B_poly(lp["edges"][0]) for lp in loops if lp["outer"] and len(lp["edges"][0]) > 3]
    return unary_union(polys)


def sweep_dist(g, plate):
    best = (1e9, None)
    for th in np.arange(TH_REST, TH_OVER + 1e-6, 0.25):
        d = affinity.rotate(g, -th, origin=PT).distance(plate)
        if d < best[0]:
            best = (float(d), float(th))
    return {"min_mm": round(best[0], 3), "at_trigger_deg": round(best[1], 2)}


def main():
    hook_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "partb_geom.json"
    G = json.loads(hook_path.read_text(encoding="utf-8"))
    P = json.loads((HERE / "plates_rb_s9.json").read_text(encoding="utf-8"))["plates"]
    env = json.loads((ROOT / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json").read_text())
    old = {n["name"]: unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0)
                                   for q in n["silhouette_B_clipped"]]) for n in env["neighbours"]}
    # the plate's material inside the band y_B 3.5..5.25: the regions of its y-facing faces at levels 3.5 <= y < 5.25
    # (inner face 3.5, a 4.1 step); over the recess (floor y 5.5) the plate starts 0.25 mm beyond the trigger's face
    MP = P["SliderBody_MidPlateV2-1"]
    band = [q for q in MP["y_faces"] if 3.5 - 1e-6 <= q["y_B"] < 5.25]
    mid_now = unary_union([shape(q["region_B_xz"]) for q in band])
    recess = [q["y_B"] for q in MP["y_faces"] if 5.25 <= q["y_B"] < 7.5]
    mid_old = old["SliderBody_MidPlateV2-1"]
    cheek = PG.sample(G["cheek"])
    cheek_B = Polygon([PG.to_B(p) for p in cheek.exterior.coords]).buffer(0)
    centre = PG.sample(G["centre"])
    centre_B = Polygon([PG.to_B(p) for p in centre.exterior.coords]).buffer(0)
    trig_cheek_band = trig_levels(HERE / "trigL_faces_rb_s9.json", -1.75, 0.0)
    rows = {
        "Gabriel's TriggerLeft, band y_B 3.5..5.25 (faces z -1.75..0) vs MidPlateV2 now (band material)": sweep_dist(trig_cheek_band, mid_now),
        "hook cheek band (as drawn: psi -30.60..-15.60) vs MidPlateV2 now": sweep_dist(cheek_B, mid_now),
        "hook cheek band vs MidPlateV2 11-30 snapshot (whole silhouette, as hw_geom used it)": sweep_dist(cheek_B, mid_old),
        "hook centre loop if it were full thickness (no cheek-band cut) vs MidPlateV2 now": sweep_dist(centre_B, mid_now),
    }
    for k, v in rows.items():
        print(k, v, flush=True)
    ys = {k: v["y_range_B"] for k, v in P.items()}
    out = {"_labels": "plates and trigger read from Gabriel's CAD 12-18 (simulated sweep, 2D), hook outline simulated",
           "hook_file": hook_path.name, "trigger_range_deg": [TH_REST, TH_OVER], "plate_y_ranges_B": ys,
           "centre_band_y_B": [0.0, 3.5], "cheek_band_y_B": [3.5, 5.25], "rows": rows,
           "mid_plate_levels_in_band_y_B": [q["y_B"] for q in band], "mid_plate_recess_floor_y_B": recess,
           "y_gap_trigger_face_to_recess_mm": round(min(recess) - 5.25, 3) if recess else None,
           "plate_change_vs_1130": {k: v.get("vs_1130") for k, v in P.items()}}
    out_name = sys.argv[2] if len(sys.argv) > 2 else "hook_plates_s9.json"
    (HERE / out_name).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
