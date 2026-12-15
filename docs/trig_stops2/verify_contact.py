"""TRIG-STOPS2 step 1: which sear plates does design S's sleeve meet? Checked on the CAD readback (CAD-D2 Sketch1 =
centre plate, CheekSketch = cheeks; docs/cad/CAD-D2/sear_readback.json) and on the twin's sear silhouette
(hw_geom.sear_B, the TRIG-FIX table that TRIG-STOPS swept, with the same lobe step), at design S's sleeve Ø6.5 on B(-202.25, 14.5).
    python docs/trig_stops2/verify_contact.py -> docs/trig_stops2/verify_contact.json
"""
import json
import math
import sys
from pathlib import Path

from shapely import affinity
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "docs" / "cad" / "CAD-D2", ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trig_stops"):
    sys.path.insert(0, str(p))
import check_sear_outline as CSO  # noqa: E402
import hw_geom as H  # noqa: E402

PS = H.PIV["sear"]
C_SL, R_SL, D_PIN = (-202.25, 14.5), 3.25, 3.0


def plates_B():
    rb = json.loads((ROOT / "docs/cad/CAD-D2/sear_readback.json").read_text(encoding="utf-8"))
    tbl = json.loads((ROOT / "docs/cad/CAD-D/trigfix_lines_arcs.json").read_text(encoding="utf-8"))["parts"]["sear"]
    S = tbl["pivot_B"]
    out = {}
    for name, key in (("centre", "Sketch1"), ("cheek", "CheekSketch")):
        segs = [CSO._to_B(s, S) for s in rb["sketches"][key]["segs"]]
        out[name] = CSO._chain([s for s in segs if s["t"] != "circle"])
    return out, S


def rot(g, deg):            # twin angle (sear - = opening): rotation by -deg about the pivot, as hw_geom.place
    return affinity.rotate(g, -deg, origin=PS, use_radians=False)


def first_contact(g, circ, a0, a1, step=0.01):
    n = int(round(abs(a1 - a0) / step))
    s = math.copysign(step, a1 - a0)
    for k in range(n + 1):
        a = a0 + k * s
        if rot(g, a).intersects(circ):
            return round(a, 2)
    return None


def main():
    import sear_lobe_scan as SL
    P, S = plates_B()
    # design S's lobe step (TRIG-STOPS sear_session4.trim): the sleeve grown by 0.2 swept from the head contact to 0 deg,
    # inside the lobe box, cut from the -y cheek and the centre plate (only the +y cheek keeps the corner: the rib)
    cut = SL.LOBE_BOX.intersection(SL.sweep_in_sear_frame(Point(C_SL).buffer(R_SL + 0.2, 192), -33.975, 0.0, step=0.1))
    P = {k: g.difference(cut) for k, g in P.items()}
    sl = Point(C_SL).buffer(R_SL, 256)
    pin = Point(C_SL).buffer(D_PIN / 2, 256)
    tw = H.sear_B().difference(cut)
    res = {"pivot_table_B": S, "pivot_hw_B": list(PS),
           "centre_plate_top_z_rest": round(P["centre"].bounds[3], 3), "cheek_top_z_rest": round(P["cheek"].bounds[3], 3)}
    a_ch = first_contact(P["cheek"], sl, 0.0, -60.0)
    a_cp = first_contact(P["centre"], sl, 0.0, -80.0)
    a_tw = first_contact(tw, sl, 0.0, -60.0)
    res["first_contact_deg"] = {"cheeks_CAD": a_ch, "centre_plate_CAD": a_cp, "twin_silhouette": a_tw}
    for a in (a_ch, -40.0, -46.5, -48.5):
        res[f"gap_at_{a}"] = {"centre_plate_to_sleeve_mm": round(rot(P["centre"], a).distance(sl), 3),
                              "cheek_to_sleeve_mm": round(rot(P["cheek"], a).distance(sl), 3)}
    g = rot(P["cheek"], a_ch)
    pt = g.intersection(Point(C_SL).buffer(R_SL + 0.02, 256)).centroid
    back = affinity.rotate(pt, a_ch, origin=PS)           # contact point back in the latch-pose frame
    res["contact_rest_frame_B"] = [round(back.x, 3), round(back.y, 3)]
    res["contact_height_above_pivot_mm"] = round(back.y - PS[1], 3)
    cz = rot(P["centre"], 0.0).intersection(Point(back.x, back.y).buffer(20)).bounds
    # top of the centre plate at the contact's x (rest frame)
    from shapely.geometry import LineString
    v = LineString([(back.x, -50), (back.x, 50)]).intersection(P["centre"])
    res["centre_plate_top_at_contact_x_rest"] = round(v.bounds[3], 3) if not v.is_empty else None
    res["centre_plate_below_contact_mm"] = round(back.y - v.bounds[3], 3) if not v.is_empty else None
    res["bare_dowel_first_contact_deg"] = {"cheeks": first_contact(P["cheek"], pin, 0.0, -80.0),
                                           "centre_plate": first_contact(P["centre"], pin, 0.0, -90.0)}
    res["y_bands"] = {"cheek_minus_y": [-5.25, -3.5], "centre_plate": [-3.5, 3.5], "cheek_plus_y": [3.5, 5.25],
                      "sleeve_loaded": [-5.25, 2.85], "rib": [3.25, 5.25],
                      "source": "CAD-D2 snapshot: cheeks part z 0..1.75 and 8.75..10.5, centre 1.75..8.75; B y = 5.25 - z"}
    res["sleeve_on_cheek_width_mm"] = 1.75
    print(json.dumps(res, indent=1))
    (HERE / "verify_contact.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
