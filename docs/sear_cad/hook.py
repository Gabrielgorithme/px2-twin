"""SEAR-7075D: the R3 trigger hook drawn in frame B (trigger rest frame), packaged, and its sweeps.

The hook is a new branch of both trigger halves (each half carries its own half, |y| 0..5.25): a liner channel arc
concentric with the trigger pivot PT, a 7075 backing behind it, and a "belly" that joins it to the lower edge of the
trigger arm well behind the 2.94 mm neck at B(-200.09, -3.10) that carries the latch. Cross-section along y:
  - centre band |y| <= 3.5: the TPU liner (t_l thick) on the channel floor at R_f = R_s + t_l, backing to R_o;
  - cheek band 3.5 < |y| <= 5.25: lips standing at R_lip = R_s + LIP_RECESS, holding the liner sideways (the sear's
    cheek lugs pass inside the bush radius: they reach R_s + delta - 1.5 at the deepest).
Method: the region the hook may occupy is everything outside the obstacles swept in the trigger's own frame: the sear's
three plates (SEAR-CHK read-back of today's Sear.SLDPRT, bush excluded) over its whole swing (+3.5 .. -48.5 deg) at
every trigger angle (rest -0.81 .. overtravel 19.87 deg); the bush (R 3.5) before its designed contact (+3.5 .. -33.5)
and at the open rest (-31.07) for every trigger angle; TRIG-STOPS' environment (SEAR-7075C's set: Tensioner, coil, leg
sweep, nut sweep, pin C), the close-stop dowel and the frame plates' cross parts, swept with the trigger; all grown by
the 0.2 mm running clearance. The drawn outline (lines and arcs a Ø2 end mill leaves: internal corners >= R1.1) is
checked against that region; the clearances per obstacle are reported.

    python docs/sear_cad/hook.py <t_l> <h_b> <ext> <drop> -> docs/sear_cad/hook.json (SEAR-CAD: constants from design_point.py) (outline, clearances, FE load positions)
Labels: geometry simulated (2D, frame B, CAD read-backs and twin outlines); clearances simulated (2D sweeps).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

PS = (-195.43266, 9.59015)
PT = (-215.89, 6.0)
from design_point import AXLE, TH_REST, TH_OVER, A_LATCH, A_CLOSE, V  # noqa: E402  (SEAR-CAD A1, design_point.py)
R_B = 3.5
CLEAR = 0.2

A_OPEN_REST, A_CONTACT, A_LEG = -31.07, -34.0, -48.5
LIP_RECESS = 1.2
NECK = (-200.09, -3.10)


def place_T(g, th):
    return affinity.rotate(g, -th, origin=PT)


def unplace_T(g, th):
    return affinity.rotate(g, th, origin=PT)


def sear_at(g, a):
    return affinity.rotate(g, -a, origin=PS)


def sear_plates():
    p = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"]
    return {k: Polygon(v["exterior"]).buffer(0) for k, v in p.items()}


def arc(c, r, a0, a1, n=60):
    return [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def sector(r0, r1, a0, a1):
    return Polygon(arc(PT, r0, a0, a1) + arc(PT, r1, a1, a0))


A_DEEP, TH_BREAK_LO, TH_IMP_HI = -43.3, 2.0, 5.0


def states():
    """Coupled (trigger range, sear range) states the hook must clear (twin angles, deg):
    S1 sear latched or at its close stop (A_LATCH .. A_CLOSE), trigger anywhere (dry pull: the sear spring holds it shut);
    S2 cocking: trigger at rest .. break, sear from its open rest to the close stop;
    S3 after the break: trigger from the lowest break (2.0) to overtravel, sear anywhere from the close stop to the
       deepest stop angle (600 N, softest reel, 4.0 mm liner: -43.3) -- the swing, the stop and the bounce."""
    return {"S1": ((TH_REST, TH_OVER), (A_LATCH, A_CLOSE)), "S2": ((TH_REST, TH_BREAK_LO), (A_OPEN_REST, A_CLOSE)),
            "S3": ((TH_BREAK_LO, TH_OVER), (A_DEEP, A_CLOSE))}


def swept(g, th_rng, a_rng, step=0.5, pivot_sear=True):
    ths = np.arange(th_rng[0], th_rng[1] + 1e-6, step)
    if pivot_sear:
        aa = np.arange(a_rng[1], a_rng[0] - 1e-6, -step)
        gs = unary_union([sear_at(g, a) for a in aa])
    else:
        gs = g
    return unary_union([unplace_T(gs, th) for th in ths])


def forbidden(env):
    """Obstacles in the trigger's rest frame over the coupled states, per obstacle (not grown)."""
    P = sear_plates()
    cheeks = unary_union([P["cheek_p"], P["cheek_m"]])
    bush = Point(AXLE).buffer(R_B, 64)
    out = {}
    for name, (thr, ar) in states().items():
        out[f"centre_plate_{name}"] = swept(P["centre"], thr, ar)
        out[f"cheeks_{name}"] = swept(cheeks, thr, ar)
    # the bush: S1, S2 fully; S3 only before its designed contact (trigger break .. impact window) and at open rest
    out["bush_S1"] = swept(bush, *states()["S1"])
    out["bush_S2"] = swept(bush, *states()["S2"])
    out["bush_S3_before_contact"] = swept(bush, (TH_BREAK_LO, TH_IMP_HI), (A_CONTACT + 0.5, A_CLOSE))
    out["bush_open_rest_any_trigger"] = swept(sear_at(bush, A_OPEN_REST), (TH_REST, TH_OVER), None, pivot_sear=False)
    ths_all = (TH_REST, TH_OVER)
    for k, g in env.items():
        out["env_" + k] = swept(g, ths_all, None, pivot_sear=False)
    return out


def environment(close_stop):
    import sear_lobe_scan as SL
    E = SL.env_all()
    env = {k: v for k, v in E.items() if k not in ("trigger_sweep", "midarm")}
    env["close_stop_dowel"] = Point(close_stop).buffer(1.5, 64)
    return env


def contact_window(R_s, t_l, delta_max):
    """Trigger-frame angles (deg about PT) the liner must cover: the bush's contact direction over the stop
    (A_CONTACT .. A_DEEP) for a trigger at TH_BREAK_LO .. TH_IMP_HI, plus the contact half-width and 2 deg."""
    phis = []
    for a in np.arange(A_CONTACT, A_DEEP - 0.01, -0.25):
        c = affinity.rotate(Point(AXLE), -a, origin=PS)
        phis.append(math.degrees(math.atan2(c.y - PT[1], c.x - PT[0])))
    R_eff = 1.0 / (1.0 / R_B - 1.0 / R_s)
    half = math.degrees(math.sqrt(2 * R_eff * delta_max) / R_s) + 2.0
    return min(phis) + TH_BREAK_LO - half, max(phis) + TH_IMP_HI + half, (min(phis), max(phis)), half


def outline(R_s, t_l, h_b, psi0, psi1, belly_top_z=-6.0, r_fillet=1.5, ext=0.0, drop=0.0):
    """Hook parts in the trigger rest frame (B coordinates at trigger angle 0). ext (deg): the channel, lips and
    backing extended at both ends so that a full-round channel end (R = t_l/2, one end mill the channel's width)
    leaves the straight floor over the whole contact window; drop (mm): the belly's bottom edge lowered at the
    hook's outer corner (deepens the belly under the channel's lower end, the hook's root)."""
    psi0, psi1 = psi0 - ext, psi1 + ext
    R_f, R_o = R_s + t_l, R_s + t_l + h_b
    liner = sector(R_s, R_f, psi0, psi1)
    if ext > 0:
        liner = liner.buffer(-0.5 * t_l + 0.005, 64).buffer(0.5 * t_l - 0.005, 64)
    lips = sector(R_s + LIP_RECESS, R_f, psi0, psi1)
    back = sector(R_f, R_o, psi0, psi1)
    # belly: from the hook's lower end, under the bush's path (top edge at z = belly_top_z), into the arm's lower edge
    # (the line B(-208.0, -10.8) .. B(-194.0, -2.5) of TriggerLeft's outer face), bottom edge a straight line from the
    # backing's lower outer corner to B(-208.0, -10.8)
    a0 = math.radians(psi0)
    inner0 = (PT[0] + R_s * math.cos(a0), PT[1] + R_s * math.sin(a0))
    outer0 = (PT[0] + R_o * math.cos(a0), PT[1] + R_o * math.sin(a0))
    x_arm = -208.0 + (belly_top_z + 10.8) / ((-2.5 + 10.8) / (-194.0 + 208.0))
    bel = Polygon([(x_arm, belly_top_z), (inner0[0], belly_top_z), inner0, outer0, (outer0[0], outer0[1] - drop),
                   (-208.0, -10.8)]).buffer(0)
    body = unary_union([back, bel, lips]).buffer(0)
    # internal corners: close with the fillet radius (adds material only in re-entrant corners)
    body = body.buffer(r_fillet, 32).buffer(-r_fillet, 32).union(body)
    return {"liner": liner, "lips": lips, "backing": back, "belly": bel, "body": body,
            "R_f": R_f, "R_o": R_o, "x_arm_join": x_arm, "inner0": inner0, "outer0": outer0, "psi_ch": (psi0, psi1)}


def clearances(O, Fb):
    """min distances (mm) between hook parts and each swept obstacle, by y band (centre |y|<=3.5: liner, backing,
    belly; cheek band: lips, backing, belly)."""
    centre_parts = unary_union([O["liner"], O["backing"], O["belly"]])
    cheek_parts = unary_union([O["lips"], O["backing"], O["belly"]])
    metal = unary_union([O["backing"], O["belly"], O["lips"]])
    out = {}
    for k, g in Fb.items():
        if k.startswith("centre_plate"):
            out[k] = centre_parts.distance(g)
        elif k.startswith("cheeks"):
            out[k] = cheek_parts.distance(g)
        elif k == "bush_S3_before_contact" or k == "bush_open_rest_any_trigger":
            out[k] = unary_union([O["liner"], metal]).distance(g)
        elif k.startswith("bush"):
            out[k] = unary_union([O["liner"], metal]).distance(g)
        else:
            out[k] = unary_union([O["liner"], metal]).distance(g)
    return {k: round(float(v), 3) for k, v in out.items()}


def main():
    import pickle
    from stop_dyn import geometry
    t_l = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
    h_b = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    ext = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0       # 2.0 with the full-round (Ø t_l end mill) channel ends
    drop = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    R_s = geometry(t_l * 1e-3)["R_s"] * 1e3
    dyn = json.loads((HERE / "stop_dyn.json").read_text())["cases"]
    d_max = max(v["strain"] for k, v in dyn.items() if k.startswith(f"t{t_l}_") and "static" in k) * t_l
    psi0, psi1, phis, half = contact_window(R_s, t_l, d_max)
    cache = ROOT / "scratch" / f"searcad_forbidden_v{abs(V) * 100:.0f}_r{abs(TH_REST) * 100:.0f}.pkl"
    if cache.exists():
        from shapely import wkb
        Fb = {k: wkb.loads(v) for k, v in pickle.loads(cache.read_bytes()).items()}
    else:
        Fb = forbidden(environment((-202.0, 14.0)))
        cache.write_bytes(pickle.dumps({k: v.wkb for k, v in Fb.items()}))
    O = outline(R_s, t_l, h_b, psi0, psi1, ext=ext, drop=drop)
    cl = clearances(O, Fb)
    res = {"_labels": __doc__.split("Labels:")[1].strip(), "t_liner_mm": t_l, "h_backing_mm": h_b,
           "R_s_mm": round(R_s, 3), "R_f_mm": round(O["R_f"], 3), "R_o_mm": round(O["R_o"], 3),
           "R_lip_mm": round(R_s + LIP_RECESS, 3), "delta_max_mm": round(d_max, 3),
           "contact_dir_deg_B": [round(v, 2) for v in phis], "half_width_plus_2_deg": round(half, 2),
           "psi_deg": [round(psi0, 2), round(psi1, 2)], "ext_deg": ext, "belly_drop_mm": drop,
           "psi_channel_deg": [round(v, 2) for v in O["psi_ch"]],
           "r_channel_end_mm": round(0.5 * t_l, 3) if ext > 0 else 1.0, "states": states(), "clearance_mm": cl,
           "min_clearance_mm": min(cl.values()), "x_arm_join": round(O["x_arm_join"], 3),
           "corners_B": {"liner_inner_low": [round(v, 3) for v in O["inner0"]],
                         "backing_outer_low": [round(v, 3) for v in O["outer0"]]},
           "outline_body_B": [[round(x, 3), round(z, 3)] for x, z in O["body"].exterior.coords],
           "outline_liner_B": [[round(x, 3), round(z, 3)] for x, z in O["liner"].exterior.coords],
           "area_body_mm2": round(O["body"].area, 2),
           "mass_added_g_both_halves_est": round(O["body"].area * 10.5 * 2.81e-3, 2)}
    # continuation 1: the body mid plates (y 3.5..7.5, 11-30 trigger-zone envelope) start at z_B 0 near the hook; that
    # envelope's section also overlaps today's trigger (141 mm2), so it cannot clear or condemn the hook. Design rule
    # instead: the hook's cheek-band parts (lips, and the backing and belly at 3.5 < |y| <= 5.25) end at z_B <= Z_CHEEK
    # with the trigger at its highest pose (rest, design_point.TH_REST); above it only the centre band |y| <= 3.5 (inside the 7.0 mm
    # gap between the mid plates) carries the channel and the backing. Reported: where the cut falls (psi), the liner
    # length left without lips, and the centre band's share of the 2D section above the cut (3.5 of 5.25 mm per half).
    Z_CHEEK, TH_HI = -0.3, TH_REST
    a_cut = None
    for psi in np.arange(res["psi_channel_deg"][0], res["psi_channel_deg"][1] + 1e-6, 0.05):
        z_hi = max(PT[1] + r * math.sin(math.radians(psi + (-TH_HI))) for r in (R_s, O["R_o"]))
        if z_hi > Z_CHEEK:
            a_cut = round(float(psi - 0.05), 2)
            break
    res["cheek_band_rule"] = {"z_cheek_max_B": Z_CHEEK, "trigger_highest_deg": TH_HI, "cheek_band_ends_at_psi_deg": a_cut,
                              "liner_without_lips_deg": round(res["psi_channel_deg"][1] - a_cut, 2) if a_cut is not None else 0.0,
                              "centre_band_section_share": round(3.5 / 5.25, 3)}
    (HERE / "hook.json").write_text(json.dumps(res, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("outline")}, indent=1))


if __name__ == "__main__":
    main()
