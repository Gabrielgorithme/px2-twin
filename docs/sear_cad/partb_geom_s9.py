"""SEAR-CAD session 9: the trigger hook re-derived ON Gabriel's Sketch1 (read 12-18 from his untouched TriggerLeft,
docs/sear_cad/sketch1_rb_s9.json), for one in-place edit of that sketch (coordinator decision 3, Gabriel 12-18).

Session 8's partb_geom.json joined the hook to CAD-D3's chord of the belly, B(-208.0, -10.8)..B(-194.0, -2.5): its
arm_top lay 0.33 mm inside Gabriel's real edge (his belly line Line(5,7) kinks at V2 into the nose run Line(6,8)),
so the hook met his outline with a step. Here the hook loop leaves his outline at his own two vertices:

  V1 = Line(4,6)/Line(5,7) vertex (belly start), V2 = Line(5,7)/Line(6,8) vertex (belly end, nose run start).

His Line(5,7) (V1 -> V2) is replaced by the hook's outer loop, every other hook segment as hook.py sized it
(channel R24.963 / floor R28.963 / backing R37.963 about the trigger pivot, psi -30.60..-1.06, lip R26.163, belly drop
2.0); the only new segment is the hook's inner edge from belly_top_end (B y -6.0 at the channel's low inner corner)
straight to V2, instead of the twin's belly top line to the chord. Re-entrant corners get R1.5 sketch fillets: V1 (a
12 deg kink), V2 (the notch between the hook's inner edge and his nose run), lip0, outer0.

Checks (written to partb_geom_s9.json):
- every hook vertex vs partb_geom.json (unchanged except arm_top -> V2 and arm_low -> V1);
- the swept-obstacle clearances of hook.py (same cached forbidden regions, scratch/searcad_forbidden_v52_r95.pkl) on
  the new body, against hook.json's;
- 2D area added to TriggerLeft per band.

    python docs/sear_cad/partb_geom_s9.py   -> docs/sear_cad/partb_geom_s9.json
Labels: his outline read from the CAD; hook geometry simulated (hook.py sizing); clearances simulated (2D sweeps).
"""
import json
import math
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import hook as HK  # noqa: E402
import partb_geom as PG  # noqa: E402
from shapely import affinity, wkb  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

R_FIL = 1.5


def main():
    G = json.loads((HERE / "partb_geom.json").read_text(encoding="utf-8"))
    SK = json.loads((HERE / "sketch1_rb_s9.json").read_text(encoding="utf-8"))
    seg = {tuple(s["id"]): s for s in SK["segments"]}
    V1 = seg[(5, 7)]["p0"][:2]
    V2 = seg[(5, 7)]["p1"][:2]
    assert seg[(4, 6)]["p1"][:2] == V1 and seg[(6, 8)]["p0"][:2] == V2
    P = dict(G["points_centre"])
    P.pop("arm_top"); P.pop("arm_low")
    P["V1"], P["V2"] = V1, V2
    O = [0.0, 0.0]
    Rlip, Ro = 26.163, 37.963
    a_lo = G["model_channel_deg"][0]            # psi -1.06
    a_hi = G["model_channel_deg"][1]            # psi -30.60
    a_cut = G["cheek_cut_model_deg"]            # psi -15.60

    def loop(a_top, tag):
        lip1 = [Rlip * math.cos(math.radians(a_top)), Rlip * math.sin(math.radians(a_top))]
        out1 = [Ro * math.cos(math.radians(a_top)), Ro * math.sin(math.radians(a_top))]
        return [PG.line(V1, P["drop"], f"{tag}: belly bottom (from his vertex V1)"),
                PG.line(P["drop"], P["outer0"], f"{tag}: belly drop 2.0"),
                PG.arc(O, Ro, a_hi, a_top, f"{tag}: backing R{Ro}"),
                PG.line(out1, lip1, f"{tag}: radial end"),
                PG.arc(O, Rlip, a_top, a_hi, f"{tag}: lip face R{Rlip}"),
                PG.line(P["lip0"], P["inner0"], f"{tag}: radial end psi -30.60 (R_lip to R_s)"),
                PG.line(P["inner0"], P["belly_top_end"], f"{tag}: channel low inner corner to belly top"),
                PG.line(P["belly_top_end"], V2, f"{tag}: hook inner edge to his vertex V2 (new)")]

    sketch_loop = loop(a_lo, "sketch1")          # full thickness, replaces Line(5,7)
    cheek_keep = loop(a_cut, "cheek band kept")  # z -1.75..0 after the cheek-band cut
    # his trigger (outer face region is not needed: the hook loop closes on his line V1-V2 for the area)
    closing = PG.line(V2, V1, "his Line(5,7), removed")

    def region(ents):
        pg = PG.sample(ents + [closing])
        pg = pg.buffer(0)
        return pg

    hook_full = region(sketch_loop)
    hook_cheek = region(cheek_keep)
    pocket = PG.sample(G["pocket"]).buffer(0)
    # fillet closing (R1.5) at the re-entrant corners, as hook.py does it (material only in re-entrant corners)
    def closed(g):
        return g.buffer(R_FIL, 32).buffer(-R_FIL, 32).union(g)
    centre_m = closed(hook_full).difference(pocket)
    cheek_m = closed(hook_cheek)

    def toB(g):
        return Polygon([PG.to_B(p) for p in g.exterior.coords]).buffer(0) if g.geom_type == "Polygon" else \
            unary_union([Polygon([PG.to_B(p) for p in q.exterior.coords]) for q in g.geoms])
    liner_B = toB(pocket)
    centre_B = toB(closed(hook_full))           # centre band: metal + liner in the pocket
    cheek_B = toB(cheek_m)
    cache = ROOT / "scratch" / "searcad_forbidden_v52_r95.pkl"
    Fb = {k: wkb.loads(v) for k, v in pickle.loads(cache.read_bytes()).items()}
    cl = {}
    for k, g in Fb.items():
        if k.startswith("centre_plate"):
            d = centre_B.distance(g)
        elif k.startswith("cheeks"):
            d = cheek_B.distance(g)
        else:
            d = unary_union([centre_B, cheek_B, liner_B]).distance(g)
        cl[k] = round(float(d), 3)
    # the bush sweeps restricted to physically possible states: hook.py's state grids include sear/trigger pairs
    # where the Ø7 bush would sit inside Gabriel's real trigger (up to 4.3 mm: e.g. sear open rest -31.07 with the
    # trigger at rest puts the bush centre 0.86 mm inside his nose); such a pair cannot occur (contact stops it).
    # Kept: states whose bush overlaps the edited trigger (his split-face outline from the read-back, plus the hook,
    # minus the liner pocket) by <= 0.05 mm.
    TR = Polygon()
    F = json.loads((HERE / "trigL_faces_rb_s9.json").read_text(encoding="utf-8"))
    TR = unary_union([Polygon([PG.to_B(q) for q in lp["edges"][0]]).buffer(0) for lp in F["-5.25"]
                      if lp["outer"] and len(lp["edges"][0]) > 3])
    TR = unary_union([TR, centre_B]).difference(liner_B)  # the trigger after the edit at the bush's level
    import numpy as np
    from shapely.geometry import Point
    from design_point import AXLE, TH_OVER, TH_REST

    def valid_sweep(thr, ar, step=0.25):
        keep, n = [], 0
        for th in np.arange(thr[0], thr[1] + 1e-6, step):
            for a in np.arange(ar[1], ar[0] - 1e-6, -step):
                c = HK.unplace_T(HK.sear_at(Point(AXLE), a), th)
                n += 1
                pen = HK.R_B + TR.boundary.distance(c) if TR.contains(c) else HK.R_B - TR.boundary.distance(c)
                if pen <= 0.05:
                    keep.append(c.buffer(HK.R_B, 64))
        return unary_union(keep), n, len(keep)
    st = HK.states()
    VB = {"bush_S1": valid_sweep(*st["S1"]), "bush_S2": valid_sweep(*st["S2"]),
          "bush_S3_before_contact": valid_sweep((HK.TH_BREAK_LO, HK.TH_IMP_HI), (HK.A_CONTACT + 0.5, st["S1"][1][1])),
          "bush_open_rest_any_trigger": valid_sweep((TH_REST, TH_OVER), (HK.A_OPEN_REST, HK.A_OPEN_REST))}
    allm = unary_union([centre_B, cheek_B, liner_B])
    cl_valid = {k: {"min_mm": round(float(allm.distance(v[0])), 3), "states": v[1], "possible": v[2]} for k, v in VB.items()}
    for k, v in cl_valid.items():
        print("possible-states", k, v, flush=True)
    old = json.loads((HERE / "hook.json").read_text(encoding="utf-8"))["clearance_mm"]
    rows = {k: {"s9": v, "hook.json": old.get(k), "change": None if old.get(k) is None else round(v - old[k], 3),
                "s9_possible_states_only": cl_valid.get(k)}
            for k, v in cl.items()}
    for k, v in rows.items():
        print(k, v, flush=True)
    # where the hook's new inner edge sits relative to the old one, and the swept forbidden regions near V2
    out = {"_labels": "his outline read from the CAD (Sketch1, 12-18); hook geometry simulated (hook.py sizing); "
                      "clearances simulated (2D sweeps, hook.py's cached forbidden regions)",
           "frame": G["frame"], "his_vertices_model": {"V1": V1, "V2": V2,
                                                       "replaced_segment": "Line(5,7) id [5, 7] of Sketch1"},
           "sketch1_loop": sketch_loop, "cheek_band_loop_kept": cheek_keep, "pocket": G["pocket"],
           "cheek_cut_model_deg": a_cut, "fillet_R_mm": R_FIL,
           "fillet_vertices_model": {"V1": V1, "V2": V2, "lip0": P["lip0"], "outer0": P["outer0"]},
           "z_bands_model": G["z_bands_model"],
           "area_added_mm2": {"centre band z -5.25..-1.75 (metal, pocket removed)": round(centre_m.area, 2),
                              "cheek band z -1.75..0": round(cheek_m.area, 2),
                              "pocket": round(pocket.area, 2)},
           "volume_added_mm3_est": round(centre_m.area * 3.5 + cheek_m.area * 1.75, 1),
           "clearances_mm": rows, "min_clearance_mm_twin_states": min(cl.values()),
           "min_clearance_mm": min([v for k, v in cl.items() if not k.startswith("bush")] +
                                   [v["min_mm"] for v in cl_valid.values()]),
           "clearance_rule": "0.2 mm running clearance (hook.py CLEAR); bush rows on physically possible states",
           "vs_partb_geom": {"arm_top -> V2 (mm)": round(math.dist(G["points_centre"]["arm_top"], V2), 3),
                             "arm_low -> V1 (mm)": round(math.dist(G["points_centre"]["arm_low"], V1), 3)}}
    (HERE / "partb_geom_s9.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("area", out["area_added_mm2"], "vol", out["volume_added_mm3_est"], "min", out["min_clearance_mm"],
          "min twin states", out["min_clearance_mm_twin_states"])


if __name__ == "__main__":
    main()
