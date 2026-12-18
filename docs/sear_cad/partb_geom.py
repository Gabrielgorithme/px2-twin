"""SEAR-CAD Part B: the trigger-half hook, liner pocket, cheek-band profile and close-stop pad point as true lines and
arcs in TriggerLeft model coordinates (CAD-D3 frame), from hook.json and close_cad.json.

Frame (docs/cad/CAD-D3/trigger_d3_entities.json): B = T + Rot(PHI) (x_m, -y_m), T = trigger pivot B(-215.89, 6.0) =
model origin, part z = B y - 5.25 (z 0 outer face, z -5.25 the split face). hook.json is in the trigger rest frame
(B at trigger angle 0, the CAD's as-built pose). Model angle about the origin = PHI - psi.

Profiles (all closed loops, model mm, arcs centred on the origin unless stated):
  centre  : hook body (lips + backing + belly) for the centre band, z -5.25..-1.75 (B |y| 0..3.5);
  cheek   : the same body cut by the radial line at psi = cheek_band_ends_at_psi_deg (hook.json), z -1.75..0;
  pocket  : the liner channel R_s..R_f, full-round R t_l/2 ends, cut 3.5 deep from the split face (z -5.25..-1.75).
The loops close along the arm's lower edge B(-208.0, -10.8)..B(-194.0, -2.5), inside the existing trigger: the boss
merges with Boss-Extrude1. R1.5 re-entrant corners are applied as Fillet features on the vertical edges listed in
`fillet_points`. Labels: geometry from simulated 2D outlines (hook.py); the check against outline_body_B is hand.
Run: python docs/sear_cad/partb_geom.py  -> docs/sear_cad/partb_geom.json
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FR = json.loads((ROOT / "docs" / "cad" / "CAD-D3" / "trigger_d3_entities.json").read_text(encoding="utf-8"))["frame"]
PHI = FR["PHI_deg"]
T = np.array(FR["T_B"])
H = json.loads((HERE / "hook.json").read_text(encoding="utf-8"))
CL = json.loads((HERE / "close_cad.json").read_text(encoding="utf-8"))


def to_m(pB):
    d = np.asarray(pB, float) - T
    c, s = math.cos(math.radians(PHI)), math.sin(math.radians(PHI))
    return [float(c * d[0] + s * d[1]), float(s * d[0] - c * d[1])]


def to_B(pm):
    c, s = math.cos(math.radians(PHI)), math.sin(math.radians(PHI))
    x, y = pm[0], -pm[1]
    return [float(c * x - s * y + T[0]), float(s * x + c * y + T[1])]


def pol(r, psi):
    """Point at radius r, hook angle psi (deg, rest frame B), in model coordinates."""
    return to_m([T[0] + r * math.cos(math.radians(psi)), T[1] + r * math.sin(math.radians(psi))])


def m_ang(psi):
    return PHI - psi


def line(p0, p1, tag):
    return {"t": "line", "tag": tag, "p0": p0, "p1": p1}


def arc(c, r, a0, a1, tag):
    """Arc from model angle a0 to a1 (deg) about c (model); ccw if a1 > a0."""
    p0 = [c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0))]
    p1 = [c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1))]
    return {"t": "arc", "tag": tag, "c": list(c), "R": r, "a0_deg": a0, "a1_deg": a1, "p0": p0, "p1": p1,
            "ccw": a1 > a0}


def sample(ents, n=80):
    pts = []
    for e in ents:
        if e["t"] == "line":
            pts += [e["p0"]]
        else:
            for a in np.linspace(e["a0_deg"], e["a1_deg"], n)[:-1]:
                pts.append([e["c"][0] + e["R"] * math.cos(math.radians(a)), e["c"][1] + e["R"] * math.sin(math.radians(a))])
    return Polygon(pts)


def body_loop(psi_top, tag):
    R_s, R_f, R_o, R_lip = H["R_s_mm"], H["R_f_mm"], H["R_o_mm"], H["R_lip_mm"]
    psi0 = H["psi_channel_deg"][0]
    drop = H["belly_drop_mm"]
    x_arm = H["x_arm_join"]
    inner0 = [T[0] + R_s * math.cos(math.radians(psi0)), T[1] + R_s * math.sin(math.radians(psi0))]
    outer0 = [T[0] + R_o * math.cos(math.radians(psi0)), T[1] + R_o * math.sin(math.radians(psi0))]
    P = {"arm_top": to_m([x_arm, -6.0]), "belly_top_end": to_m([inner0[0], -6.0]), "inner0": to_m(inner0),
         "lip0": pol(R_lip, psi0), "lip1": pol(R_lip, psi_top), "out1": pol(R_o, psi_top), "outer0": to_m(outer0),
         "drop": to_m([outer0[0], outer0[1] - drop]), "arm_low": to_m([-208.0, -10.8])}
    O = [0.0, 0.0]
    ents = [line(P["arm_top"], P["belly_top_end"], f"{tag}: belly top z_B -6.0"),
            line(P["belly_top_end"], P["inner0"], f"{tag}: belly to the channel's low inner corner"),
            line(P["inner0"], P["lip0"], f"{tag}: radial end psi0 (R_s to R_lip)"),
            arc(O, R_lip, m_ang(psi0), m_ang(psi_top), f"{tag}: lip face R{R_lip}"),
            line(P["lip1"], P["out1"], f"{tag}: radial end psi {psi_top}"),
            arc(O, R_o, m_ang(psi_top), m_ang(psi0), f"{tag}: backing R{R_o}"),
            line(P["outer0"], P["drop"], f"{tag}: belly drop {drop}"),
            line(P["drop"], P["arm_low"], f"{tag}: belly bottom to B(-208.0, -10.8)"),
            line(P["arm_low"], P["arm_top"], f"{tag}: closing line on the arm's lower edge (inside the trigger)")]
    return ents, P


def pocket_loop():
    R_s, R_f = H["R_s_mm"], H["R_f_mm"]
    r = 0.5 * (R_f - R_s)
    Rm = R_s + r
    psi0, psi1 = H["psi_channel_deg"]
    # full-round ends tangent to the channel's radial ends (the end mill of the channel's width, sector shrunk and
    # grown by r): the end centre on R_m at the angle where its distance to the radial end line is r
    d = math.degrees(math.asin(r / Rm))
    a_lo, a_hi = m_ang(psi1 - d), m_ang(psi0 + d)   # model angles (a_lo < a_hi)
    O = [0.0, 0.0]
    c_lo = [Rm * math.cos(math.radians(a_lo)), Rm * math.sin(math.radians(a_lo))]
    c_hi = [Rm * math.cos(math.radians(a_hi)), Rm * math.sin(math.radians(a_hi))]
    ents = [arc(O, R_s, a_lo, a_hi, f"pocket: inner R{R_s}"),
            arc(c_hi, r, a_hi, a_hi + 180.0, f"pocket: end R{r} (low end, psi {psi0})"),
            arc(O, R_f, a_hi, a_lo, f"pocket: floor R{R_f}"),
            arc(c_lo, r, a_lo + 180.0, a_lo + 360.0, f"pocket: end R{r} (high end, psi {psi1})")]
    return ents, {"R_m": Rm, "end_centres_m": [c_lo, c_hi], "slot_model_deg": [a_lo, a_hi]}


def main():
    psi0, psi1 = H["psi_channel_deg"]
    psi_cut = H["cheek_band_rule"]["cheek_band_ends_at_psi_deg"]
    centre, Pc = body_loop(psi1, "centre")
    cheek, Pk = body_loop(psi_cut, "cheek")
    pocket, pk = pocket_loop()
    # check: the centre loop against hook.json's body outline (which carries the R1.5 fillets and the arm-side
    # closure): symmetric difference outside the fillet bands must be small
    ref = Polygon([to_m(p) for p in H["outline_body_B"]]).buffer(0)
    mine = sample(centre).buffer(0)
    chk = {"area_ref_mm2": round(ref.area, 2), "area_loop_mm2": round(mine.area, 2),
           "hausdorff_mm": round(ref.exterior.hausdorff_distance(mine.exterior), 3)}
    contact_m = to_m(CL["contact_B"])
    # re-entrant corners for the R1.5 fillets (vertical edges, model x, y), both bands
    # lip0 and outer0 are the corners hook.py closes with R1.5 (its body.buffer(1.5).buffer(-1.5): 1.40 mm2 at lip0,
    # a sliver at outer0); arm_top / arm_low are where the belly meets the arm (the edit list's R1.5 re-entrant corners)
    fil = {"centre band (z -5.25..-1.75)": [Pc["arm_top"], Pc["arm_low"], Pc["lip0"], Pc["outer0"]],
           "cheek band (z -1.75..0)": [Pk["arm_top"], Pk["arm_low"], Pk["lip0"], Pk["outer0"]]}
    out = {"_labels": "geometry from simulated 2D outlines (hook.json, close_cad.json); frame map hand (CAD-D3).",
           "frame": FR, "z_bands_model": {"centre": [-5.25, -1.75], "cheek": [-1.75, 0.0], "pocket": [-5.25, -1.75]},
           "psi_channel_deg": [psi0, psi1], "model_channel_deg": [m_ang(psi1), m_ang(psi0)],
           "cheek_cut_psi_deg": psi_cut, "cheek_cut_model_deg": m_ang(psi_cut),
           "centre": centre, "cheek": cheek, "pocket": pocket, "pocket_info": pk, "points_centre": Pc,
           "fillet_R_mm": 1.5, "fillet_points": fil,
           "pad": {"thickness_mm": 0.74, "contact_B": CL["contact_B"], "contact_model": contact_m,
                   "rule": "trigger edge grown 0.74 within 1.5 mm of the contact point (close_cad.py), face cut with the "
                           "pivot bore in one clamping"},
           "check_vs_outline_body_B": chk}
    (HERE / "partb_geom.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("model_channel_deg", "cheek_cut_model_deg", "pocket_info", "fillet_points",
                                          "pad", "check_vs_outline_body_B")}, indent=1))


if __name__ == "__main__":
    main()
