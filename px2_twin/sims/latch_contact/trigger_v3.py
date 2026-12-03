"""Parametric, as-machined generator for the PX2 trigger & latch v3 (brief v2, Gate 2).

Every outline is built from named features, never from hand-placed vertex lists:

  nut      = CAD NutV2 outline (claws, groove, front: unchanged, imported from the CAD snapshot)
             + periphery sector (radius R_p about the nut pivot) that holds the sear out while the nut is open
             - notch (recess on the CW side of the catch face) the sear dowel drops into
             + hardened blade insert on the catch face (flat; load presses it into its pocket)
  sear     = pivot boss + nose arm + tail arm (7075) + two hardened Ø3 ground dowels (the crowns)
  trigger  = CAD trigger outline below z_cut (finger lever, unchanged) + pivot boss + arm to the blade
             + hardened blade insert (flat) + safety-pin lug

Geometry intent (Frame B, latched pose, all parts at sim angle 0):
  - The nut-sear contact sits on the nut's catch face at angle `ns_phi_deg` about the nut pivot. The force on the
    sear is the CW tangent there, tilted by `ns_face_tilt_deg`. The sear pivot is placed so that the sear radius
    to the dowel is `ns_r_sear_mm` at `ns_beta_deg` from that force (release angle).
  - The sear-trigger contact sits on the Thales circle of the sear and trigger pivots at `st_r_trig_mm` from the
    trigger pivot (sear arm perpendicular to the contact normal); the normal is tilted by `st_hold_deg` (R6).
As-machined: inside corners of 7075 bodies are closed with the end-mill radius `tool_r_mm`; outside corners get
`edge_break_mm`. Blade pockets with square ends are engrave+file features (flagged in `features`).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

QS = 24  # quad segments for arcs (~3.75 deg per segment)

DEFAULTS: dict[str, Any] = {
    "nut_pivot_B": [-185.99, 16.0],
    # Base outline of the nut (claws, groove, front), placed at nut_pivot_B (TRIG-14):
    #   "sim"        CadSnapshot.latch.nut_poly_rel, the simulator's STEP-derived nut drawn about B z 17.0. Placed at
    #                nut_pivot_B z 16.0 it sits 1.0 mm below where it was drawn (the committed v3 candidate).
    #   "cad_nutv2"  the CAD NutV2-1 outline given in `nut_base_outline_B` (frame B points, as the CAD has it: TRIG-14
    #                passes the face y +3.4 of data/cad_snapshots/2026-12-01_asbuilt.json), kept where it is in frame B
    #                whatever nut_pivot_B is: the pivot moves, the outline does not.
    "nut_base": "sim",
    "nut_base_outline_B": None,
    "trigger_pivot_B": [-215.89, 6.0],
    "tool_r_mm": 1.05,
    "edge_break_mm": 0.1,
    "blade_t_mm": 0.65,
    "blade_pocket_depth_mm": 0.50,
    "dowel_d_mm": 3.0,
    "tail_dowel_d_mm": None,
    # The three sear plates are locked in rotation by a second pin through all of them, in a lobe on the rear side
    # of the boss (the arms of the cheeks and of the centre plate point in opposite directions, and the centre arm
    # is too narrow for a pin with R11 walls). None = no lobe (geometry before Gate 3).
    "sear_lock_pin": None,           # {"dir_deg": a (B, CCW from +x, about the sear pivot), "r": dist, "d": pin dia}         # sear tail dowel (sear-trigger contact); None = dowel_d_mm
    "dowel_exposure_mm": 0.6,       # dowel stands proud of its seat by this much toward the contact
    "dowel_seat_wall_mm": 1.0,
    "boss_r_mm": 3.0,               # Ø3 bore + 1.5 wall (R11)
    # nut-sear
    "ns_phi_deg": 187.5,            # angle of the dowel centre about the nut pivot
    "ns_R_periphery_mm": 8.0,
    "ns_notch_depth_mm": 3.3,       # radial drop of the dowel into the notch (= nut-sear engagement)
    "ns_face_tilt_deg": -5.0,
    "ns_beta_deg": 30.0,
    "ns_r_sear_mm": 6.5,
    "ns_periphery_span_deg": 60.0,  # periphery arc CCW of the catch face (nut opens 46 deg)
    "ns_recess_span_deg": 45.0,     # notch angular width CW of the catch face
    "ns_recess_floor_r_mm": 3.3,
    "ns_blade_len_in_mm": 1.6,      # blade length from the contact toward the nut pivot
    # Outboard retention of the nut catch blade (TRIG-03, review B3). At release the nose dowel slides outward over
    # the catch edge and friction drags the blade outward; the pocket is open at that end (the dowel must roll round
    # the blade's outboard corner onto the periphery, so no 7075 may stand beyond it). With this set, the pocket
    # floor steps up by h_mm over the last len_mm of the blade and the blade has the matching rebate on its back:
    # the 7075 step lies entirely under the blade tip (never in the dowel's path) and backs the blade's rebate
    # shoulder in the outboard direction. None = open outboard end (geometry up to TRIG-03).
    "ns_blade_end_step": None,      # {"len_mm": L, "h_mm": h}
    # Thickness of the nut catch insert alone (TRIG-03 option A, Gabriel 2026-12-01: hardened ground insert >= 1.0
    # thick, tip step 0.35 so the tip stays 0.65). The face position, the 0.15 proud land and the recess stay as set
    # by blade_t_mm / blade_pocket_depth_mm; only the pocket floor goes deeper. None = blade_t_mm (shared with the
    # trigger insert, geometry up to TRIG-03).
    "ns_blade_t_mm": None,
    # Land relief over the inboard end of a long nut blade (TRIG-03 option A). When the blade runs inboard past the
    # old land, its proud part would be buried under the notch fillet: a closed slot nothing can cut, or a 7075 lip
    # over the blade face. True = the land (blade_t - pocket depth below the face) is FILED flat inboard to
    # ns_land_relief_clear_mm past the blade end, ending in a square shoulder up to the notch fillet (ENGRAVE + FILE).
    # Not a Ø2 pass: a cutter whose arc clears the blade face up to s_in 2.88 leaves the pivot bore wall at
    # 1.38-1.43 (< R11 1.5), docs/trigger_v3/trig03_optA.py.
    "ns_land_relief": False,
    "ns_land_relief_clear_mm": 0.05,
    # sear-trigger
    "st_r_trig_mm": 16.0,
    "st_hold_deg": -3.5,
    "st_engagement_mm": 0.85,       # flat land from the contact to the start of the release-edge break
    "st_blade_len_below_mm": 1.6,
    "trig_arm_w_mm": 5.0,
    "trig_cad_z_cut_B": -3.0,       # CAD trigger kept below this z (finger lever)
    "trig_backing_mm": 1.2,
    # TRIG-FIX: trigger release block. A rolled release surface replaces the stoned edge at the end of the flat
    # land: an arc of st_release_r_mm tangent to the face at the end of st_engagement_mm (R3 / R4 still read to that
    # tangent point), turning onto the block's spine. The block may be thicker than the old 0.65 blade
    # (st_blade_t_mm) and sits st_blade_t - st_blade_pocket_depth proud of the 7075. None = the shared values
    # (edge_break_mm, blade_t_mm, blade_pocket_depth_mm): geometry up to TRIG-03 unchanged.
    "st_release_r_mm": None,
    "st_blade_t_mm": None,
    "st_blade_pocket_depth_mm": None,
    # TRIG-FIX: clear the trigger 7075 for the tail roller itself over the coupled motion (every sear angle in
    # coupled_sear_deg with every trigger angle in coupled_trig_deg, roller positions that do not penetrate the steel
    # block), buffered sear_clear_mm; the block is re-added after. False = the near zone is left to the sim (TRIG-03).
    "st_roller_clear": False,
    # TRIG-FIX: the trigger block's ground face as a convex arc of this radius, tangent at the latched contact to the
    # face line the hold angle defines (the hold at latch is unchanged); the release arc is tangent to it at the end
    # of st_engagement_mm. None = flat face.
    "st_face_r_mm": None,
    # safety pin (existing plate hole)
    "safety_pin_B": [-201.14, 8.25],
    "cheek_hole_wall_mm": 1.0,
    "step_x_B": -189.5,
    "step_clear_mm": 0.3,
    "safety_lug": False,             # deferred (Gabriel 2026-11-30): safety pin added later
    "safety_gap_mm": 0.15,
    "safety_lug_back_mm": 1.6,
    "safety_lug_fwd_mm": 1.0,
    "safety_lug_h_mm": 2.0,
    "sear_sweep_deg": [0.0, 2.0],    # sim (N-frame) sear angles cleared statically (latch + engage overtravel); the coupled disengage motion is checked by the sim
    "sear_clear_mm": 0.3,
    "bridge_gap_mm": 0.3,
    "coupled_sear_deg": [-42.0, 2.0, 2.0],
    "coupled_trig_deg": [0.0, 16.0, 2.0],
    "coupled_keepout_r_mm": 3.5,
    "face_plane_clear_r_mm": 3.5,
    "tail_trim_mm": 0.0,             # sear centre plate stops this far past the tail dowel centre (away from pivot)
    # midarm keep-out (R13): region the midarm plates sweep near the rear stop, in each part's rest frame
    # (docs/trigger_v2/build_midarm_keepout.py). Cut from the sear plates and from the material ADDED to the trigger.
    "midarm_keepout_file": None,     # file name under data/cad_snapshots/, None = no cut
    "midarm_clear_mm": 0.3,
    # The same keep-out as plain sketch geometry (for CAD: lines and arcs only), fitted to the swept envelope so it
    # covers it with the clearance included. When set they replace the swept keep-out for that part.
    "sear_front_arc": None,          # {"c": [x, z], "r": R}: centre-plate material inside this circle is removed
    "trigger_pad_cut_line": None,
    # Web under the hook: fills between the pad, the bridge and today's body (convex hull within web_r of the
    # contact), minus the tail dowel's whole coupled motion (+ sear_clear) and below the given lines (midarm
    # keep-out as chords). None = pad + bridge only (Gate 3 geometry).
    "trigger_web": None,             # {"r": R, "z_max": z, "hull_points": [[x, z], ...],
                                     #  "cut_lines": [{"p": [x, z], "dir": [dx, dz], "side": [nx, nz]}, ...]}    # {"p": [x, z], "dir": [dx, dz], "side": [nx, nz]}: pad/bridge material on the
                                     # side (x - p).side > 0 is removed
    # closer face (R12): the closer rod pushes the nut's front face to the end of the stroke; on the CAD NutV2 it
    # drives the nut to ~-12 deg, where the push angle flattens (19 deg, 15 deg with the nut pivot 0.05 forward).
    # Setting that face back by ns_closer_face_trim_mm (in -x, ramped to zero over ~2 mm) ends the closing earlier.
    "ns_closer_face_trim_mm": 0.0,
    "ns_closer_face_pt_rel": [5.32, -0.39],   # closer contact at the rear stop, nut rest frame, rel. to the pivot
    "ns_closer_face_r_mm": 1.5,               # full set-back within this radius, ramp to zero over the next 2 mm
    # as-built deviations (Gate 3 tolerance runs; all zero = nominal). Faces: + = insert face proud of nominal.
    "tol_ns_face_mm": 0.0,           # nut catch insert face, along its normal (pocket depth + seating)
    "tol_st_face_mm": 0.0,           # trigger blade insert face, along its normal
    "tol_nose_dowel_B": [0.0, 0.0],  # sear nose cross dowel centre (hole position)
    "tol_tail_dowel_B": [0.0, 0.0],  # sear tail dowel centre (seat position)
    "tol_offset_mm": {"nut": 0.0, "sear": 0.0, "trigger": 0.0},  # milled 7075 outline offset (+ = more material)
}


def _keepout(p, key: str, piv) -> Polygon | None:
    """Midarm keep-out for one layer, placed at the part's pivot (None when no keep-out file is set)."""
    if not p.get("midarm_keepout_file"):
        return None
    import json
    from pathlib import Path
    path = Path(__file__).resolve().parents[3] / "data" / "cad_snapshots" / p["midarm_keepout_file"]
    data = json.loads(path.read_text())["keepout_rel"][key]
    polys = [Polygon(r["exterior"], r.get("interiors", [])).buffer(0) for r in data]
    return affinity.translate(unary_union(polys), float(piv[0]), float(piv[1])).buffer(p["midarm_clear_mm"])


# ---------------- small geometry helpers ----------------
def _u(a_deg: float) -> np.ndarray:
    a = math.radians(a_deg)
    return np.array([math.cos(a), math.sin(a)])


def _rot(v: np.ndarray, deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c])


def _cross(a, b) -> float:
    return float(a[0] * b[1] - a[1] * b[0])


def _circle(c, r) -> Polygon:
    return Point(float(c[0]), float(c[1])).buffer(r, quad_segs=QS)


def _hull(*geoms) -> Polygon:
    return unary_union(list(geoms)).convex_hull


def _halfplane(p0, n, big=200.0) -> Polygon:
    """Region {x : (x - p0) . n <= 0}."""
    n = np.asarray(n, float) / np.linalg.norm(n)
    t = np.array([-n[1], n[0]])
    p0 = np.asarray(p0, float)
    pts = [p0 + t * big, p0 - t * big, p0 - t * big - n * big, p0 + t * big - n * big]
    return Polygon(pts)


def _rect_on_face(p_mid, t_dir, n_out, length_a, length_b, thick) -> Polygon:
    """Rectangle lying on a face: from p_mid - t*length_a to p_mid + t*length_b, from the face plane inward by thick
    (inward = -n_out)."""
    t = np.asarray(t_dir, float) / np.linalg.norm(t_dir)
    n = np.asarray(n_out, float) / np.linalg.norm(n_out)
    a = p_mid - t * length_a
    b = p_mid + t * length_b
    return Polygon([a, b, b - n * thick, a - n * thick])


def _sector(c, r, a0, a1) -> Polygon:
    n = max(4, int(abs(a1 - a0) / 2.0))
    pts = [tuple(c)] + [tuple(np.asarray(c) + r * _u(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return Polygon(pts)


def _close(g, r):  # fill inside corners below radius r (end-mill radius)
    return g.buffer(r, quad_segs=QS, join_style=1).buffer(-r, quad_segs=QS, join_style=1)


def _break(g, r):  # round outside corners to radius r (edge break)
    return g.buffer(-r, quad_segs=QS, join_style=1).buffer(r, quad_segs=QS, join_style=1)


def _largest(g) -> Polygon:
    if g.geom_type == "Polygon":
        return g
    return max(g.geoms, key=lambda p: p.area)


def _thales_point(S, T, r_t, lower=True):
    d = float(np.linalg.norm(S - T))
    u = (S - T) / d
    n = np.array([-u[1], u[0]])
    r_s = math.sqrt(d * d - r_t * r_t)
    base = T + u * (r_t * r_t / d)
    h = r_t * r_s / d
    p1, p2 = base + n * h, base - n * h
    return (p1 if p1[1] < p2[1] else p2) if lower else (p1 if p1[1] > p2[1] else p2)


# ---------------- derivation of the layout ----------------
def _st_blade_dims(p) -> tuple[float, float, float]:
    """(release radius, block thickness, pocket depth) of the trigger blade (TRIG-FIX; None = shared values)."""
    r_rel = float(p.get("st_release_r_mm") or p["edge_break_mm"])
    tb = float(p.get("st_blade_t_mm") or p["blade_t_mm"])
    dp = float(p.get("st_blade_pocket_depth_mm") or p["blade_pocket_depth_mm"])
    return r_rel, tb, dp


def _st_curved_face(p, C, t_face, d) -> dict[str, Any]:
    """TRIG-FIX: points of a convex face arc (st_face_r_mm) and the release arc tangent to it (frame B)."""
    Rf, r_rel = float(p["st_face_r_mm"]), _st_blade_dims(p)[0]
    Cc = C + d * Rf                                                      # face arc centre (inside the block)
    u = lambda ps: -d * math.cos(ps) + t_face * math.sin(ps)            # outward normal at face angle ps
    ps_e = p["st_engagement_mm"] / Rf
    ps_a = -p["st_blade_len_below_mm"] / Rf
    f1 = Cc + Rf * u(ps_e)
    ce = f1 - r_rel * u(ps_e)                                            # release arc centre
    face = [Cc + Rf * u(ps_a + (ps_e - ps_a) * k / 40) for k in range(41)]
    rel = [ce + r_rel * u(ps_e + (math.pi / 2 - ps_e) * k / 40) for k in range(41)]
    return {"Cc": Cc, "ce": ce, "f1": f1, "a": face[0], "face": face, "rel": rel, "spine0": rel[-1], "ps_e": ps_e,
            "ps_a": ps_a}


def _st_blade_poly(p, C, t_face, d) -> tuple[Polygon, np.ndarray, np.ndarray]:
    """Trigger blade: face from a to the release tangent, release arc, spine; other corners broken edge_break_mm."""
    r_rel, tb, _ = _st_blade_dims(p)
    eb = p["edge_break_mm"]
    a = C - t_face * p["st_blade_len_below_mm"]
    b = C + t_face * (p["st_engagement_mm"] + r_rel)
    if p.get("st_face_r_mm"):
        g = _st_curved_face(p, C, t_face, d)
        back_hi = g["spine0"] + d * (tb - float(np.dot(g["spine0"] - C, d)))
        back_lo = g["a"] + d * (tb - float(np.dot(g["a"] - C, d)))
        poly = Polygon([*g["face"], *g["rel"][1:], back_hi, back_lo]).buffer(0)
        return _break(poly, eb), g["a"], g["spine0"] - d * float(np.dot(g["spine0"] - C, d))
    if r_rel <= eb + 1e-12:
        return _break(Polygon([a, b, b + d * tb, a + d * tb]), eb), a, b
    f1 = b - t_face * r_rel                                              # end of the flat land (tangent point)
    c = f1 + d * r_rel
    ang0 = math.atan2(-d[1], -d[0])
    ang1 = math.atan2(t_face[1], t_face[0])
    da = (ang1 - ang0 + math.pi) % (2 * math.pi) - math.pi
    arc = [c + r_rel * np.array([math.cos(ang0 + da * k / 48), math.sin(ang0 + da * k / 48)]) for k in range(49)]
    poly = Polygon([a, *arc[:-1], b + d * r_rel, b + d * tb, a + d * tb]).buffer(0)
    return _break(poly, eb), a, b


def _rt(p) -> float:
    """Tail dowel radius."""
    return (p["tail_dowel_d_mm"] or p["dowel_d_mm"]) / 2.0


def derive(p: dict[str, Any]) -> dict[str, Any]:
    N = np.array(p["nut_pivot_B"], float)
    T = np.array(p["trigger_pivot_B"], float)
    rd = p["dowel_d_mm"] / 2.0
    Rd = p["ns_R_periphery_mm"] + rd - p["ns_notch_depth_mm"]          # dowel centre radius at latch
    P_n = N + Rd * _u(p["ns_phi_deg"])
    d_ns = _rot(_u(p["ns_phi_deg"] - 90.0), p["ns_face_tilt_deg"])      # force ON the sear from the nut
    C_ns = P_n - d_ns * rd                                              # contact point
    S = P_n - p["ns_r_sear_mm"] * _rot(d_ns, -p["ns_beta_deg"])
    C_st = _thales_point(S, T, p["st_r_trig_mm"], lower=True)
    r_t = C_st - T
    d_t = _rot(r_t / np.linalg.norm(r_t), p["st_hold_deg"])            # force ON the trigger from the sear
    if _cross(r_t, d_t) < 0:                                            # self-closing: CCW torque on trigger
        d_t = _rot(r_t / np.linalg.norm(r_t), -p["st_hold_deg"])
    P_t = C_st - d_t * _rt(p)
    return {"N": N, "S": S, "T": T, "P_n": P_n, "C_ns": C_ns, "d_ns": d_ns, "P_t": P_t, "C_st": C_st, "d_t": d_t,
            "Rd": Rd}


def _nut_base_rel(p, N, sim_rel):
    """Nut base outline relative to the pivot N (see DEFAULTS["nut_base"])."""
    if p.get("nut_base", "sim") == "sim":
        return sim_rel
    if p["nut_base"] != "cad_nutv2":
        raise ValueError(f"nut_base {p['nut_base']!r}: 'sim' or 'cad_nutv2'")
    if not p.get("nut_base_outline_B"):
        raise ValueError("nut_base 'cad_nutv2' needs nut_base_outline_B (frame B points of the CAD NutV2 outline)")
    return (np.asarray(p["nut_base_outline_B"], float) - np.asarray(N, float)).tolist()


# ---------------- parts ----------------
def _nut(p, L, cad_nut_rel) -> tuple[Polygon, list[dict]]:
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    feats = []
    base = Polygon([tuple(N + np.asarray(q)) for q in cad_nut_rel]).buffer(0)
    feats.append({"feature": "nut_base_outline", "nut_base": p.get("nut_base", "sim"),
                  "source": ("CadSnapshot.latch.nut_poly_rel (simulator nut drawn about B z 17.0)" if p.get("nut_base", "sim") == "sim"
                             else "CAD NutV2-1 face y +3.4, 2026-12-01_asbuilt.json"),
                  "note": "claws, groove, front unchanged"})
    # periphery sector: from the catch face CCW
    phi_face = math.degrees(math.atan2(C[1] - N[1], C[0] - N[0]))
    a0, a1 = phi_face, phi_face + p["ns_periphery_span_deg"]
    periph = _sector(N, p["ns_R_periphery_mm"], a0 - 2.0, a1)
    body = unary_union([base, periph])
    feats.append({"feature": "periphery_sector", "R": p["ns_R_periphery_mm"], "from_deg": a0, "to_deg": a1})
    # face plane: through C, outward normal (from nut toward the dowel) = +d? force on sear = d, so nut face
    # pushes along d: outward normal of the nut face = d.
    t_face = np.array([-d[1], d[0]])
    if np.dot(t_face, C - N) < 0:
        t_face = -t_face                                                # t_face points radially outward
    face_body = C - d * (p["blade_t_mm"] - (p["blade_t_mm"] - p["blade_pocket_depth_mm"]))  # body face = blade back plane + pocket
    # recess: everything on the dowel side of the face plane, within the recess wedge, beyond the floor radius
    wedge = _sector(N, 30.0, phi_face - p["ns_recess_span_deg"], phi_face + 0.01)
    keep_face = _halfplane(C - d * p["blade_t_mm"] + d * 0.0 + d * (p["blade_t_mm"] - p["blade_pocket_depth_mm"]), d)
    recess = wedge.difference(keep_face).difference(_circle(N, p["ns_recess_floor_r_mm"]))
    body = body.difference(recess)
    # remove the strip between the body face and the blade face (blade stands proud by t - depth)
    body = body.difference(_halfplane(C - d * (p["blade_t_mm"] - p["blade_pocket_depth_mm"]), -d).intersection(_circle(N, p["ns_R_periphery_mm"] + 0.5)).intersection(_sector(N, 40, phi_face - 10, phi_face + 10)))
    feats.append({"feature": "notch_recess", "span_deg": p["ns_recess_span_deg"], "floor_r": p["ns_recess_floor_r_mm"]})
    if p["ns_closer_face_trim_mm"]:
        P0 = N + np.asarray(p["ns_closer_face_pt_rel"], float)
        n = 8
        for k in range(n):
            mask = _circle(P0, p["ns_closer_face_r_mm"] + 2.0 * (n - 1 - k) / (n - 1))
            shifted = affinity.translate(body, -p["ns_closer_face_trim_mm"] * (k + 1) / n, 0.0)
            body = body.difference(mask.difference(shifted))
        feats.append({"feature": "closer_face_setback", "mm": p["ns_closer_face_trim_mm"], "at_rel_pivot": p["ns_closer_face_pt_rel"]})
    body = _largest(_break(_close(body, p["tool_r_mm"]), p["edge_break_mm"]))
    if p.get("ns_land_relief"):
        # filed after milling, so the tool-radius fill above must not round its square shoulder
        tin = -t_face
        proud = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
        s_end = p["ns_blade_len_in_mm"] + p["ns_land_relief_clear_mm"]
        q0, q1 = C - d * proud - tin * 0.2, C - d * proud + tin * s_end
        relief = Polygon([q0, q1, q1 + d * (proud + 0.6), q0 + d * (proud + 0.6)])   # up into the notch fillet only
        body = _largest(_break(body.difference(relief), p["edge_break_mm"]))
        L["_nut_land_relief"] = {"land_end": q1, "s_end": s_end, "land_below_face_mm": proud}
        feats.append({"feature": "catch_land_relief", "method": "ENGRAVE + FILE: land filed flat, square shoulder",
                      "land_below_face_mm": proud, "land_to_s_mm": round(s_end, 3),
                      "why": "opens the proud inboard end of the long catch blade (no closed slot, no 7075 lip)"})
    # blade: from the contact inward (toward the pivot) by blade_len_in, outward to the periphery edge
    r_c = float(np.linalg.norm(C - N))
    out_len = p["ns_R_periphery_mm"] - r_c - 0.05
    blade = _rect_on_face(C, t_face, p["ns_blade_len_in_mm"], out_len, p["blade_t_mm"], ) if False else None
    t_in = -t_face
    a = C + t_in * p["ns_blade_len_in_mm"]
    b = C - t_in * out_len
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])             # nut insert thickness (face at C, back at C - d tb)
    blade = Polygon([a, b, b - d * tb, a - d * tb])
    step = p.get("ns_blade_end_step")
    shift = d * p["tol_ns_face_mm"]                                     # as-built: + = face proud (toward the dowel)
    full = affinity.translate(_break(blade, p["edge_break_mm"]), *shift)   # blade footprint = pocket
    step_body = None
    if step:
        # rebate on the blade's back at its outboard end; the 7075 left in the pocket footprint there is the step
        # wall. It is clipped to the R_p periphery sector (audit TRIG-03.2 F1), so the nut's outline outside the
        # pocket does not grow.
        # Optional (both default 0 = geometry of audit TRIG-03.2): root_r_mm = radius of the rebate's inside corner on
        # the insert (bending root of the tip); top_break_mm = round on the step's top inboard edge, >= root_r_mm so
        # the two clear. Drawn seated: rebate depth = step height = h_mm (the fit band is in the feature text).
        Ls, hs = float(step["len_mm"]), float(step["h_mm"])
        r_i, c_top = float(step.get("root_r_mm", 0.0)), float(step.get("top_break_mm", 0.0))
        s0 = b + t_in * Ls                                              # shoulder line on the face, Ls inboard of b
        m = 0.2                                                         # overshoot so the cut leaves no sliver
        rebate = Polygon([s0 - d * (tb - hs), b - t_in * m - d * (tb - hs),
                          b - t_in * m - d * (tb + m), s0 - d * (tb + m)])
        rebate = affinity.translate(rebate, *shift)
        cut = blade.difference(affinity.translate(rebate, *(-shift)))
        if r_i > 0:
            cut = _close(cut, r_i)                                      # fillet in the rebate's inside corner only
        broken = _break(cut, p["edge_break_mm"])
        sb = step.get("shoulder_break_mm")                              # insert's shoulder-bottom edge, if specified
        if sb is not None:
            Q = s0 - d * tb                                             # shoulder-bottom corner of the insert
            zone = _circle(Q, 0.15)
            broken = _largest(unary_union([broken.difference(zone), _break(cut, float(sb)).intersection(zone)])
                              .buffer(1e-7).buffer(-1e-7))
        k_e = float(step.get("end_back_chamfer_mm", 0.0))
        if k_e > 0:
            # TRIG-03 rework 5 (A7): 45 deg ground chamfer on the insert's outboard end, back corner. A tip thicker
            # than the released 0.65 would put that corner outside the released outline (R from the nut pivot 8.088
            # vs 8.055 at tip 0.75); a leg >= tip - 0.65 brings it back inside. Beyond the contact path, on the back.
            E = b - d * (tb - hs)
            t_out = -t_in
            broken = _largest(broken.difference(Polygon([E + (t_out - d) * 0.01, E + d * k_e, E - t_out * k_e]))
                              .buffer(1e-7).buffer(-1e-7))
            L["_nut_end_chamfer"] = {"corner": E + shift, "k": k_e}
        g_r = float(step.get("groove_r_mm", 0.0))
        if g_r > 0:
            # TRIG-03 rework 3 (audit TRIG-03.3 F1/F2): radiused relief groove in the insert's tip back at the rebate
            # root, cut before hardening: centre on the tip back plane, g_r outboard of the shoulder line, so the
            # groove is tangent to the shoulder face and replaces the sharp inside corner. The 7075 step's top
            # inboard corner sits under it and needs no break to clear a root fillet.
            gc = s0 - t_in * g_r - d * (tb - hs)
            blade_g = broken.difference(_circle(gc, g_r))
            broken = _largest(blade_g.buffer(1e-7).buffer(-1e-7))
            L["_nut_groove"] = {"centre": gc + shift, "r": g_r}
        blade = affinity.translate(broken, *shift)
        if step.get("clip_to_periphery", True):
            # the same R_p sector polygon the body was built from: the step cannot stand outside the periphery
            step_body = full.intersection(rebate).intersection(_sector(N, p["ns_R_periphery_mm"], a0 - 2.0, a1))
        else:
            step_body = full.intersection(rebate)
        if c_top > 0:
            P = s0 - d * (tb - hs) + shift                              # step top inboard corner (7075, convex)
            q = Polygon([P, P - t_in * c_top, P - t_in * c_top - d * c_top, P - d * c_top])
            step_body = _largest(step_body.difference(q.difference(_circle(P - t_in * c_top - d * c_top, c_top))))
        c_ch = float(step.get("top_chamfer_mm", 0.0))
        if c_ch > 0:
            # TRIG-03 rework 4: 45 deg filed chamfer (leg c_ch) on the step's top inboard edge instead of a round; it
            # clears the insert's ground root radius (clearance with the tip bond line g: c >= (2 - sqrt2) r - g)
            P = s0 - d * (tb - hs) + shift
            step_body = _largest(step_body.difference(Polygon([P + t_in * 0.01 + d * 0.01, P - t_in * c_ch,
                                                                 P - d * c_ch])))
            L["_nut_step_chamfer"] = {"corner": P, "c": c_ch}
        nt = step.get("root_notch")
        if nt:
            # TRIG-03 rework 6 (audit TRIG-03.4 F1): the root clearance is a milled notch on the step's top inboard
            # corner, not a filed chamfer: land depth_mm below the step top (its height read by the DTI against the
            # deep floor), square riser len_mm outboard of the step face. Cut in a second setup with the Ø2 axis
            # normal to the deep floor (docs/trigger_v3/trig03_rework6.md).
            P = s0 - d * (tb - hs) + shift
            cn, ln = float(nt["depth_mm"]), float(nt["len_mm"])
            step_body = _largest(step_body.difference(Polygon([P + t_in * 0.01 + d * 0.01, P - t_in * ln + d * 0.01,
                                                                 P - t_in * ln - d * cn, P + t_in * 0.01 - d * cn])))
            L["_nut_step_notch"] = {"corner": P, "depth": cn, "len": ln}
        L["_nut_step"] = {"shoulder_face_pt": s0 + shift, "len_mm": Ls, "h_mm": hs, "poly": step_body,
                          "root_r_mm": r_i, "top_break_mm": c_top}
    else:
        blade = full
    body = body.buffer(p["tol_offset_mm"]["nut"], join_style=2) if p["tol_offset_mm"]["nut"] else body
    pocket = full.buffer(0.0)
    L["_nut_blade"] = blade
    body = body.difference(pocket)
    if step_body is not None:
        body = _largest(unary_union([body, step_body]).buffer(1e-6).buffer(-1e-6))
    fr = (step or {}).get("floor_relief")
    if fr:
        # TRIG-03 rework 3 (audit TRIG-03.3 F3c): the strips of the deep floor that the Ø2 profile pass cannot reach
        # (its R1.0 corner next to the step face and the inboard wall) are filed as reliefs below the milled floor,
        # not as seating faces. The step face and the inboard wall are filed square down into them.
        depth = float(fr["depth_mm"])
        s0f = b + t_in * float(step["len_mm"])
        a_ = C + t_in * p["ns_blade_len_in_mm"]
        floor = -d * tb
        strips = [(s0f, s0f + t_in * float(fr["step_side_len_mm"])), (a_ - t_in * float(fr["wall_side_len_mm"]), a_)]
        for q0, q1 in strips:
            rel = Polygon([q0 + floor + d * 1e-4, q1 + floor + d * 1e-4, q1 + floor - d * depth, q0 + floor - d * depth])
            body = _largest(body.difference(affinity.translate(rel, *shift)))
        L["_nut_floor_relief"] = {"depth_mm": depth, "strips": [(q0 + floor + shift, q1 + floor + shift)
                                                                  for q0, q1 in strips]}
    feats.append({"feature": "catch_blade_insert", "material": "SK5/1095 ~Rc60, ground face = contact",
                  "len_mm": p["ns_blade_len_in_mm"] + out_len, "thick_mm": tb,
                  "pocket": f"{tb - (p['blade_t_mm'] - p['blade_pocket_depth_mm']):.2f} deep, square ends: ENGRAVE + FILE (±0.05)", "contact_to_outer_edge_mm": out_len,
                  "contact_to_inner_edge_mm": p["ns_blade_len_in_mm"]})
    if step:
        Ls, hs = float(step["len_mm"]), float(step["h_mm"])
        r_i, c_top = float(step.get("root_r_mm", 0.0)), float(step.get("top_break_mm", 0.0))
        sb = step.get("shoulder_break_mm")
        sb = float(p["edge_break_mm"] if sb is None else sb)
        land = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
        feats.append({"feature": "catch_blade_outboard_step",
                      "len_mm": Ls, "h_mm": hs, "root_r_mm": r_i, "top_break_mm": c_top, "shoulder_break_mm": sb,
                      "shoulder_from_latched_contact_mm": round(out_len - Ls, 3),
                      "pocket": (f"deep floor {tb - land:.2f} below the land, step top {hs:g} above the deep floor over the "
                                 f"last {Ls:g} mm, clipped to the R{p['ns_R_periphery_mm']:g} periphery (nothing outside the "
                                 "released outline). Deep floor and step top: Ø2 profile finishing pass (D12 milled outline "
                                 f"+-0.02 each; step measured after milling). Step face, its root (<= 0.03) and the inboard "
                                 f"wall root: ENGRAVE + FILE. Step top inboard edge broken {c_top:g} (filed)"),
                      "blade": (f"rebate {hs:g} deep x {Ls:g} long on the back of the outboard end, tip {tb - hs:.2f} thick; "
                                f"rebate root radius {r_i:g} (as milled before hardening); shoulder-bottom edge broken "
                                f"{sb:g} (stoned); back long edges deburred <= 0.05"),
                      "seat": ("drawn seated: rebate depth = step height. Fitted at assembly: the tip back is lapped after "
                               "hardening until rebate - measured step = 0.00 to +0.02 (the insert does not rock when "
                               "pressed on the tip; a 0.02 shim does not enter under the tip). The deep floor sets the face "
                               "position; the tip bond line is 0.00-0.02 thicker than the deep one"),
                      "assembly": ("pocket walls and floors buttered; insert seated and pushed outboard against the step "
                                   "face while the bond cures; squeeze-out at both ends"),
                      "why": "7075 wall backs the blade in the outboard drag direction at release (R9c, review B3)"})
        g_r, fr = float(step.get("groove_r_mm", 0.0)), step.get("floor_relief")
        if g_r > 0 or fr or step.get("root_notch"):
            # rework 3 (audit TRIG-03.3): reliefs instead of toleranced breaks; fit sequence step first, rebate to it.
            # Build spec in full: docs/trigger_v3/trig03_rework3.md
            f = feats[-1]
            f.update({"groove_r_mm": g_r, "floor_relief": fr})
            f["pocket"] = (f"deep floor {tb - land:.2f} below the land, step top {hs:g} above the deep floor over the last "
                           f"{Ls:g} mm, clipped to the R{p['ns_R_periphery_mm']:g} periphery. Deep floor: Ø2 profile "
                           "finishing pass. Floor reliefs filed {:g} below the milled floor over {:g} in front of the step "
                           "face and {:g} in front of the inboard wall (not seating faces); step face and inboard wall "
                           "filed square down into them. Step top: left high, measured, skimmed until the step reads "
                           "0.35-0.37 (DTI). Step top inboard edge sharp, deburred only (no visible facet at 10x)"
                           ).format(*(fr["depth_mm"], fr["step_side_len_mm"], fr["wall_side_len_mm"]) if fr else (0, 0, 0))
            f["blade"] = (f"rebate {hs:g} nominal (= measured step + 0.00..0.02 after lapping) x {Ls:g} long; R {g_r:g} "
                          "groove in the tip back tangent to the shoulder face, cut before hardening; shoulder-bottom "
                          "edge sharp, deburred only (no visible facet at 10x); tip >= 0.61 (micrometer); back long "
                          "edges deburred <= 0.05")
            f["seat"] = ("drawn seated: rebate depth = step height. Rebate milled 0.02 shallow of the measured step before "
                         "hardening, tip back lapped after hardening until the insert seats without rocking and a 0.02 "
                         "feeler does not enter under the tip (rebate - step 0.00..+0.02)")
            if step.get("process") == "ground_prehardened":
                # rework 4 (SUP 18:40, Gabriel SUP-1796142134): insert cut from stock bought hardened and ground to
                # shape; nothing milled or heat treated in it; radii and reliefs in the 7075 where possible.
                # Full build and inspection spec: docs/trigger_v3/trig03_rework4.md
                c_ch = float(step.get("top_chamfer_mm", 0.0))
                f["material"] = ("bought already hardened (grade and hardness assumed, see the build spec); "
                                 "no heat treatment")
                for fi in feats:
                    if fi["feature"] == "catch_blade_insert":
                        fi["material"] = ("bought hardened flat stock (HSS / tool steel, HRC 56-64 assumed), surface "
                                          "ground to shape, no heat treatment; ground face = contact")
                f["pocket"] = (f"deep floor {tb - land:.2f} below the land, step top above the deep floor over the "
                               f"last {Ls:g} mm, clipped to the R{p['ns_R_periphery_mm']:g} periphery; profile cut "
                               "through the full plate width. Step top milled high, measured with a DTI against the "
                               "deep floor and skimmed until it reads 0.35-0.37. Floor reliefs filed {:g} (0.02-0.05: a "
                               "0.02 feeler enters under the dry-fitted heel, a 0.05 does not) below the milled floor "
                               "over {:g} in front of the step face and {:g} in front of the inboard wall; step face and "
                               "inboard wall filed square down into them. Step top inboard edge: 45 deg filed chamfer "
                               f"{c_ch:g} drawn (0.02-0.05, seen beside a 0.05 feeler)"
                               ).format(*(fr["depth_mm"], fr["step_side_len_mm"], fr["wall_side_len_mm"]) if fr else (0, 0, 0))
                f["blade"] = (f"surface ground from {tb:.2f} flat stock bought hardened; rebate {hs:g} nominal (= measured step "
                              f"+ 0.00..0.02, ground to fit) x {Ls:g} long; root radius = dressed wheel corner, "
                              f"{r_i:g} drawn, >= 0.03 (witness profile beside a 0.10 reference); shoulder-bottom edge "
                              "as ground, burr stoned off the faces; tip >= 0.61 (micrometer)")
                f["seat"] = ("drawn seated: rebate depth = step height. Pocket first; rebate ground in 0.01 passes and "
                             "dry-fitted until the insert does not rock and a 0.02 feeler enters neither under the heel "
                             "nor under the tip (rebate - step 0.00..+0.02; the root radius clears the chamfer)")
                if step.get("fit") == "insert_first":
                    # TRIG-03 rework 5 (SUP 22:45, variant A7): the insert is ground first to a measured tip, the 7075
                    # step is skimmed to its rebate. Full spec: docs/trigger_v3/trig03_rework5_A7.md section 4.
                    tr = step.get("tip_read_mm", [tb - hs, tb - hs + 0.01])
                    rb = step.get("root_r_band_mm", [r_i, r_i])
                    cb = step.get("chamfer_band_mm", [c_ch, c_ch])
                    f["fit"] = "insert_first"
                    f["pocket"] = (f"deep floor {tb - land:.2f} below the land (to the measured insert thickness), step "
                                   f"top above the deep floor over the last {Ls:g} mm, clipped to the "
                                   f"R{p['ns_R_periphery_mm']:g} periphery; profile cut through the full plate width. "
                                   "Step top milled high, then skimmed in 0.01 passes until it reads (DTI against the deep "
                                   "floor) the insert's measured rebate - 0.01, and accepted on the dry fit (feelers). "
                                   "Floor reliefs filed {:g} (0.02-0.05) below the milled floor over {:g} in front of the "
                                   "step face and {:g} in front of the inboard wall; step face and inboard wall filed "
                                   f"square down into them. Step top inboard edge: 45 deg filed chamfer, {c_ch:g} drawn, "
                                   f"{cb[0]:g}-{cb[1]:g}: filed until the dry-fitted heel seats (lower bound), not wider "
                                   f"than a {cb[1]:g} feeler held edge-on beside it under the microscope (upper bound)"
                                   ).format(*(fr["depth_mm"], fr["step_side_len_mm"], fr["wall_side_len_mm"]) if fr else (0, 0, 0))
                    f["blade"] = (f"surface ground from flat stock bought hardened: faces to {tb:.2f}-{tb + 0.01:.2f} "
                                  f"(micrometer); rebate x {Ls:g} long ground first, tip {tr[0]:g}-{tr[1]:g} (micrometer "
                                  f"reading, anvils overhanging the end so they touch the tip only), rebate {hs:g} "
                                  f"nominal = thickness - tip; root radius = dressed wheel corner, {r_i:g} drawn, "
                                  f"{rb[0]:g}-{rb[1]:g}: insert face down on the surface plate, a ground parallel on the "
                                  f"tip back pushed against the shoulder, a {rb[0]:g} feeler (or stack) enters between the parallel "
                                  f"and the shoulder face (r >= {rb[0]:g} whatever the parallel's edge), a {rb[1]:g} does "
                                  "not; shoulder-bottom edge as ground, burr stoned off the faces")
                    f["seat"] = ("drawn seated: rebate depth = step height. Insert first; step skimmed to it; dry fit "
                                 "accepted when the insert does not rock and a 0.02 feeler enters neither under the heel "
                                 "nor under the tip (rebate - step 0.00..+0.02; the root radius clears the chamfer)")
                    nt = step.get("root_notch")
                    if nt:
                        # TRIG-03 rework 6 (audit TRIG-03.4 F1, F2). Full spec: docs/trigger_v3/trig03_rework6.md.
                        cdb = nt.get("c_plus_d_band_mm", [nt["depth_mm"], nt["depth_mm"]])
                        lb = nt.get("len_band_mm", [nt["len_mm"], nt["len_mm"]])
                        f["root_clearance"] = "milled_notch"
                        f["pocket"] = (f"deep floor {tb - land:.2f} below the land (to the measured insert thickness), "
                                       f"step top above the deep floor over the last {Ls:g} mm, clipped to the "
                                       f"R{p['ns_R_periphery_mm']:g} periphery. Setup 1 (Ø2 axis normal to the plate): "
                                       "profile roughed through the full plate width. Setup 2 (plate on edge, Ø2 axis "
                                       "normal to the deep floor, sharp end mill, corner break <= 0.02 seen beside a 0.02 "
                                       "blade): deep floor and step top by the tool end, the R1.0 floor strips cleaned "
                                       "by the tool end (no filed reliefs), step face and inboard wall by the tool side; "
                                       "step top skimmed in 0.01 passes until the DTI (step top against the deep floor) "
                                       "reads the insert's rebate R - 0.01. Root notch on the step's top inboard corner, "
                                       f"same setup: land {nt['depth_mm']:g} drawn below the step top, skimmed until the "
                                       f"DTI (land against the deep floor) reads R - {cdb[1]:g} .. R - {cdb[0]:g}; square "
                                       f"riser {nt['len_mm']:g} from the step face ({lb[0]:g}-{lb[1]:g}). Nothing in "
                                       "the pocket is filed")
                        f["blade"] = f["blade"].split("; root radius")[0] + (
                            f"; root radius = dressed wheel corner, {r_i:g} drawn, {rb[0]:g}-{rb[1]:g}: smallest "
                            f"radius by a ground gauge key 1.0 wide with a square end laid on the tip back at three "
                            f"stations (0.5 / middle / 0.5 from each side face), pushed to the shoulder: a {rb[0]:g} "
                            f"feeler stack enters between the key and the shoulder face at each; largest radius by a "
                            f"ground parallel across the full width: a {rb[1]:g} blade does not enter; wheel corner "
                            "seen as a smooth arc on an offcut beside the two blades; shoulder-bottom edge as ground, "
                            "burr stoned off the faces, break seen smaller than a 0.02 blade at both side faces")
                        f["seat"] = ("drawn seated: rebate depth = step height. Insert first; pocket milled to it; dry "
                                     "fit accepted when the insert does not rock and a 0.02 feeler enters neither under "
                                     "the heel nor under the tip (rebate - step 0.00..+0.02; the root clears the notch "
                                     "land; the end mill's corner does not lift the heel)")
    # final edge break on the assembled outline: the blade/body junctions (catch edge!) get the same break
    nut = _largest(_break(unary_union([body, blade]).buffer(1e-4).buffer(-1e-4), p["edge_break_mm"]))
    return nut, feats


def _sear(p, L) -> tuple[Polygon, list, list[dict]]:
    """Forked sear, three plates pinned together: two cheeks (y +-3.5..5.25) straddle the 6.6 mm nut and carry the
    nose cross dowel; the centre plate (y +-3.45) carries the pivot boss and the tail dowel and never meets the nut
    except through the cross dowel. Returns (full outline, rings seen by the nut, features)."""
    S, Pn, Pt, d_ns, d_t = L["S"], L["P_n"], L["P_t"], L["d_ns"], L["d_t"]
    rd, rt = p["dowel_d_mm"] / 2.0, _rt(p)
    w = rt + p["dowel_seat_wall_mm"]
    boss = _circle(S, p["boss_r_mm"])
    # centre plate: boss + tail arm, dowel exposed toward the trigger blade
    centre = _hull(boss, _circle(Pt, w))
    # expose the tail dowel toward the trigger blade (contact side is +d_t): remove sear material beyond the plane
    # at (rd - exposure) from the dowel centre on that side. _halfplane(p0, n) keeps {(x-p0).n <= 0}.
    centre = centre.difference(_halfplane(Pt + d_t * (rt - p["dowel_exposure_mm"]), -d_t).intersection(_circle(Pt, w + 0.6)))
    # no sear material beyond the tail dowel on the side away from the pivot: on re-engagement the tail sweeps back
    # over the trigger hook and anything there would catch it
    t_arm = (S - Pt) / np.linalg.norm(S - Pt)
    centre = centre.difference(_halfplane(Pt - t_arm * p["tail_trim_mm"], t_arm))
    if p.get("sear_front_arc"):
        centre = centre.difference(_circle(np.asarray(p["sear_front_arc"]["c"], float), p["sear_front_arc"]["r"]))
    else:
        k_c = _keepout(p, "sear_centre", S)
        if k_c is not None:
            centre = centre.difference(k_c)
    centre = _largest(_break(_close(centre, p["tool_r_mm"]), p["edge_break_mm"]))
    # cheeks: boss + nose arm with a Ø3 through-hole for the cross dowel (wall >= cheek_wall), clipped behind the
    # MidPlate step (x <= step - clearance)
    cw = rd + p["cheek_hole_wall_mm"]
    cheek = _hull(_circle(S, p["boss_r_mm"]), _circle(Pn, cw + 0.8))
    cheek = cheek.intersection(_halfplane(np.array([p["step_x_B"] - p["step_clear_mm"], 0.0]), [1.0, 0.0]))
    if p.get("sear_lock_pin"):
        lp = p["sear_lock_pin"]
        L["_sear_lock_pin"] = S + lp["r"] * _u(lp["dir_deg"])
        lobe = _hull(_circle(S, p["boss_r_mm"]), _circle(L["_sear_lock_pin"], lp["d"] / 2 + 1.55))
        centre = _largest(_break(_close(unary_union([centre, lobe]), p["tool_r_mm"]), p["edge_break_mm"]))
        cheek = unary_union([cheek, lobe])
    k_k = _keepout(p, "sear_cheek", S)
    if k_k is not None:
        cheek = cheek.difference(k_k)
    cheek = _largest(_break(_close(cheek, p["tool_r_mm"]), p["edge_break_mm"]))
    if p["tol_offset_mm"]["sear"]:
        centre = centre.buffer(p["tol_offset_mm"]["sear"], join_style=2)
        cheek = cheek.buffer(p["tol_offset_mm"]["sear"], join_style=2)
    tail_dowel = _circle(Pt + np.asarray(p["tol_tail_dowel_B"], float), _rt(p))
    nose_dowel = _circle(Pn + np.asarray(p["tol_nose_dowel_B"], float), rd)
    centre_full = _largest(unary_union([centre, tail_dowel]).buffer(0))
    full = _largest(unary_union([centre_full, cheek, nose_dowel]).buffer(0))
    hole_wall = float(cheek.exterior.distance(Point(*Pn))) - rd
    feats = [{"feature": "pivot_boss", "r": p["boss_r_mm"], "bore": "Ø3 H7 reamed, all three plates"},
             {"feature": "centre_plate", "thick_mm": 7.0, "y": "+-3.45 (nut is +-3.3)", "carries": "boss, tail dowel"},
             {"feature": "cheeks", "thick_mm": 1.75, "y": "+-3.55..5.30", "carries": "boss, nose cross dowel",
              "dowel_hole_min_wall_mm": round(hole_wall, 3)},
             {"feature": "nose_cross_dowel", "centre_B": Pn.tolist(), "part": "ISO 8734 Ø3x10 hardened, pressed in cheeks"},
             {"feature": "tail_dowel", "centre_B": Pt.tolist(), "part": f"ISO 8734 Ø{2 * rt:g}x6 hardened, milled seat >180 deg, bonded"}]
    L["_sear_no_tail_dowel"] = _largest(unary_union([centre, cheek, nose_dowel]).buffer(0))
    L["_sear_centre"], L["_sear_cheek"], L["_dowels"] = centre, cheek, [nose_dowel, tail_dowel]
    return full, [list(centre_full.exterior.coords)[:-1], list(nose_dowel.exterior.coords)[:-1]], feats


def _trigger(p, L, cad_trig_rel, sear_body: Polygon) -> tuple[Polygon, list[dict]]:
    """Today's trigger (finger lever, pivot boss, spring seat: CAD) minus the clearance swept by the sear body
    (sear angles sear_sweep_deg, buffered sear_clear_mm), plus a blade pad at the new sear-trigger contact."""
    T, C, d, S = L["T"], L["C_st"], L["d_t"], L["S"]
    feats = []
    cad = Polygon([tuple(T + np.asarray(q)) for q in cad_trig_rel]).buffer(0)
    feats.append({"feature": "cad_trigger_outline", "source": "CadSnapshot.latch.trigger_poly_rel",
                  "note": "finger lever, boss, spring seat unchanged"})
    t_face = np.array([-d[1], d[0]])
    if t_face[1] < 0:
        t_face = -t_face                                                # points up the face (release direction)
    r_rel, st_t, st_dp = _st_blade_dims(p)
    e = p["st_engagement_mm"] + r_rel
    blade, a, b = _st_blade_poly(p, C, t_face, d)
    back = st_t + p["trig_backing_mm"]
    pad = _hull(Polygon([a, b, b + d * back, a + d * back]), _circle(C + d * (back + 1.5) - t_face * 2.5, 1.5))
    # bridge from the pad to today's trigger body, passing under the sear tail dowel
    Pt = L["P_t"]
    q0 = Pt - t_face * (_rt(p) + p["bridge_gap_mm"] + 1.6)
    # ...and on into today's body: to the nearest point 1.6 inside its outline, so the bridge always lands in
    # solid material whatever the layout (a bridge that only grazed the outline was cut off by the clearances)
    from shapely.ops import nearest_points
    q = np.array(nearest_points(cad.buffer(-1.6), Point(*q0))[0].coords[0])
    bridge = unary_union([_hull(_circle(a + d * back * 0.5 - t_face * 1.0, 1.2), _circle(q0, 1.6)),
                          _hull(_circle(q0, 1.6), _circle(q, 1.6))])
    # safety lug: a tab whose underside sits safety_gap above the existing safety-pin hole. A CW pull drives the
    # lug down into the pin, so with the pin in the trigger is blocked after <= gap / r of travel.
    sp = np.array(p["safety_pin_B"], float)
    y0 = sp[1] + 1.5 + p["safety_gap_mm"]
    lug = Polygon([(sp[0] - p["safety_lug_back_mm"], y0), (sp[0] + p["safety_lug_fwd_mm"], y0),
                   (sp[0] + p["safety_lug_fwd_mm"], y0 + p["safety_lug_h_mm"]), (sp[0] - p["safety_lug_back_mm"], y0 + p["safety_lug_h_mm"])])
    lug_arm = _hull(lug.buffer(0), _circle(T + np.array([6.0, 1.6]), 2.0))
    if p.get("trigger_web"):
        tw = p["trigger_web"]
        extra = [Point(*q) for q in tw.get("hull_points", [])]
        hull = unary_union([pad, bridge, cad.intersection(_circle(C, tw["r"]))] + extra).convex_hull
        if tw.get("z_max") is not None:                                 # only under the hook
            hull = hull.difference(_halfplane(np.array([C[0], tw["z_max"]]), [0.0, -1.0]))
        near = unary_union([sear_body, _circle(Pt, _rt(p))]).intersection(_circle(Pt, p["coupled_keepout_r_mm"]))
        s_lo, s_hi, s_st = p["coupled_sear_deg"]
        t_lo, t_hi, t_st = p["coupled_trig_deg"]
        motion = unary_union([affinity.rotate(affinity.rotate(near, -a_s, origin=tuple(S)), a_t, origin=tuple(T))
                              for a_s in np.arange(s_lo, s_hi + 1e-9, s_st / 2) for a_t in np.arange(t_lo, t_hi + 1e-9, t_st / 2)])
        web = hull.difference(motion.buffer(p["sear_clear_mm"]))
        for ln in tw.get("cut_lines", []):
            web = web.difference(_halfplane(np.asarray(ln["p"], float), -np.asarray(ln["side"], float)))
        bridge = unary_union([bridge, web])
        feats.append({"feature": "trigger_web", "r": tw["r"], "cut_lines": tw.get("cut_lines", [])})
    k_t = _keepout(p, "trigger", T)
    if p.get("trigger_pad_cut_line"):
        cl = p["trigger_pad_cut_line"]
        k_t = _halfplane(np.asarray(cl["p"], float), -np.asarray(cl["side"], float))
    if k_t is not None:                                                 # new material only; today's outline is a CAD item
        pad, bridge = pad.difference(k_t), bridge.difference(k_t)
        feats.append({"feature": "midarm_keepout_cut", "file": p["midarm_keepout_file"], "clear_mm": p["midarm_clear_mm"],
                      "applies_to": "sear centre plate, sear cheeks, trigger pad and bridge"})
    body = unary_union([cad, pad, bridge] + ([lug_arm] if p["safety_lug"] else []))
    # (1) clearance for the whole sear (incl. tail dowel) at latch and over its engage overtravel, trigger at rest;
    #     the blade is re-added after.
    lo, hi = p["sear_sweep_deg"]
    sear_full = unary_union([sear_body, _circle(Pt, _rt(p))])
    sweep = unary_union([affinity.rotate(sear_full, -a_n, origin=tuple(S)) for a_n in np.arange(lo, hi + 1e-9, 0.5)])
    # (2) clearance for the sear away from its tail dowel (arm, boss, cheeks) over the COUPLED motion: every sear
    #     angle in coupled_sear_deg with every trigger angle in coupled_trig_deg, seen in the trigger's rest frame.
    #     Near the dowel the two parts are meant to touch (hold, release, reset), so that zone is left to the sim.
    far = sear_full.difference(_circle(Pt, p["coupled_keepout_r_mm"]))
    s_lo, s_hi, s_st = p["coupled_sear_deg"]
    t_lo, t_hi, t_st = p["coupled_trig_deg"]
    rel = []
    for a_s in np.arange(s_lo, s_hi + 1e-9, s_st):
        posed = affinity.rotate(far, -a_s, origin=tuple(S))
        for a_t in np.arange(t_lo, t_hi + 1e-9, t_st):
            rel.append(affinity.rotate(posed, a_t, origin=tuple(T)))
    coupled = unary_union(rel)
    body = body.difference(unary_union([sweep, coupled]).buffer(p["sear_clear_mm"]))
    if p.get("st_roller_clear"):
        roller = _circle(Pt, _rt(p))
        pos = []
        for a_s in np.arange(s_lo, s_hi + 1e-9, 0.5):
            posed = affinity.rotate(roller, -a_s, origin=tuple(S))
            for a_t in np.arange(t_lo, t_hi + 1e-9, 0.5):
                r_t = affinity.rotate(posed, a_t, origin=tuple(T))
                if r_t.intersection(blade).area < 1e-4:
                    pos.append(r_t)
        body = body.difference(unary_union(pos).buffer(p["sear_clear_mm"]))
    # no 7075 on the dowel side of the blade's face plane near the blade: otherwise the clearance arc around the
    # dowel meets the face plane at a shallow angle and leaves a knife-edge wedge next to the contact
    # The 7075 around the blade sits (blade_t - pocket depth) behind the insert face, as on the nut: the tail dowel
    # can only ever meet the hardened face, even with the face recessed or the outline oversize by the tolerances.
    proud = st_t - st_dp
    body = body.difference(_halfplane(C + d * proud, d).intersection(_circle(C, p["face_plane_clear_r_mm"])))
    # keep the face side of the blade free of the cut
    body = _largest(_break(_close(body, p["tool_r_mm"]), p["edge_break_mm"]))
    if p["tol_offset_mm"]["trigger"]:
        body = body.buffer(p["tol_offset_mm"]["trigger"], join_style=2)
    blade = affinity.translate(blade, *(-d * p["tol_st_face_mm"]))     # as-built: + = face proud (toward the dowel)
    body = body.difference(blade)
    L["_trig_blade"] = blade
    trig = _largest(_break(unary_union([body, blade]).buffer(1e-4).buffer(-1e-4), p["edge_break_mm"]))
    feats += [{"feature": "blade_pad", "backing_mm": p["trig_backing_mm"]},
              {"feature": "safety_lug", "pin_B": p["safety_pin_B"], "gap_mm": p["safety_gap_mm"]},
              {"feature": "sear_clearance_cut", "sear_angles_deg_N": [lo, hi], "clear_mm": p["sear_clear_mm"]},
              {"feature": "sear_blade_insert", "len_mm": p["st_blade_len_below_mm"] + e, "engagement_mm": p["st_engagement_mm"],
               "release_edge": ("blade SPINE, stoned 0.1" if r_rel <= p["edge_break_mm"] + 1e-12
                                else f"rolled release arc R{r_rel:g} tangent to the face, ground"),
               "thick_mm": st_t, "pocket": "square ends: ENGRAVE + FILE (±0.05)"}]
    return trig, feats


SIMPLIFY_MM = 0.003  # chord tolerance of the exported outlines (far below any machining tolerance)


def _ccw_list(poly: Polygon, origin) -> list[list[float]]:
    poly = poly.simplify(SIMPLIFY_MM, preserve_topology=True)
    xy = np.asarray(poly.exterior.coords)[:-1]
    if Polygon(xy).exterior.is_ccw is False:
        xy = xy[::-1]
    rel = xy - np.asarray(origin)
    return [[round(float(x), 5), round(float(z), 5)] for x, z in rel]


def generate(params: dict[str, Any], facet_k: float = 1, simplify_div: float | None = None) -> dict[str, Any]:
    """Outlines of the three parts from the named features. facet_k refines the export (TRIG-11): arcs get
    QS * facet_k quad segments and the chord tolerance is SIMPLIFY_MM / simplify_div (default facet_k). facet_k = 1
    is the export written to the committed spec files. The corner measure of R1 / R3 / R4 reads the outline's
    vertices; the latch sim measures it on a finer export of the same features (sim.CORNER_EXPORT_K, with
    simplify_div = facet_k ** 2 so that the simplification keeps the arc vertices; docs/trigger_v3/convergence.md 8.7)."""
    global QS, SIMPLIFY_MM
    sdiv = facet_k if simplify_div is None else simplify_div
    if facet_k != 1 or sdiv != 1:
        q0, s0 = QS, SIMPLIFY_MM
        QS, SIMPLIFY_MM = int(round(q0 * facet_k)), s0 / sdiv
        try:
            return generate(params)
        finally:
            QS, SIMPLIFY_MM = q0, s0
    from px2_twin.core.cad_import import load_snapshot

    p = {**DEFAULTS, **(params or {})}
    lc = load_snapshot().latch
    L = derive(p)
    nut, f_n = _nut(p, L, _nut_base_rel(p, L["N"], lc.nut_poly_rel))
    sear, sear_vs_nut, f_s = _sear(p, L)
    trig, f_t = _trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    rel = lambda ring: [[round(float(x - L["S"][0]), 5), round(float(z - L["S"][1]), 5)] for x, z in ring]
    return {
        "pivots_B": {"nut": [round(float(v), 5) for v in L["N"]], "sear": [round(float(v), 5) for v in L["S"]],
                     "trigger": [round(float(v), 5) for v in L["T"]]},
        "profiles_rel_B": {"nut": _ccw_list(nut, L["N"]), "sear": _ccw_list(sear, L["S"]), "trigger": _ccw_list(trig, L["T"]),
                           "sear_vs_nut": [_ccw_list(Polygon(r), L["S"]) for r in sear_vs_nut]},
    }


def contact_features(params: dict[str, Any]) -> dict[str, Any]:
    """True (unfaceted) features of the sear-trigger contact (TRIG-01) and of the nut-sear contact (TRIG-11), for
    the exact contacts in the pull statics.

    The exported outlines turn arcs into facets (QS, SIMPLIFY_MM); the contact normal of a faceted dowel on a
    faceted edge break jumps by several degrees. These are the same features the outlines are built from:
      dowel  : the sear tail dowel, a circle (centre relative to the sear pivot, B axes)
      blade  : the trigger blade insert on its contact side, as a chain of true lines and arcs (relative to the
               trigger pivot, B axes): ground face, release-edge break (edge_break_mm), spine.
    As-built deviations (tol_tail_dowel_B, tol_st_face_mm, edge_break_mm) are included, as in _sear / _trigger.
    """
    p = {**DEFAULTS, **(params or {})}
    L = derive(p)
    S, T, C, d = L["S"], L["T"], L["C_st"], L["d_t"]
    t_face = np.array([-d[1], d[0]])
    if t_face[1] < 0:
        t_face = -t_face
    eb = float(p["edge_break_mm"])
    r_rel, st_t, _ = _st_blade_dims(p)                      # TRIG-FIX: rolled release arc (None = edge break)
    shift = -d * p["tol_st_face_mm"]
    a = C - t_face * p["st_blade_len_below_mm"] + shift
    b = C + t_face * (p["st_engagement_mm"] + r_rel) + shift
    face0, face1 = a + t_face * eb, b - t_face * r_rel      # flat land between the lower break and the release arc
    arc_c = b - t_face * r_rel + d * r_rel
    spine0, spine1 = b + d * r_rel, b + d * (st_t - eb)
    rel = lambda q, o: [float(q[0] - o[0]), float(q[1] - o[1])]
    dowel_c = L["P_t"] + np.asarray(p["tol_tail_dowel_B"], float)
    if p.get("st_face_r_mm"):                                # TRIG-FIX: convex face arc + release arc + spine
        g = _st_curved_face(p, C + shift, t_face, d)
        # the chain starts 0.6 mm above the block's lower end, clear of its edge break (the roller never goes there)
        ps0 = g["ps_a"] + 0.6 / float(p["st_face_r_mm"])
        face0 = g["Cc"] + float(p["st_face_r_mm"]) * (-d * math.cos(ps0) + t_face * math.sin(ps0))
        st_chain = [
            {"type": "arc", "name": "face", "c": rel(g["Cc"], T), "r": float(p["st_face_r_mm"]), "p0": rel(face0, T),
             "p1": rel(g["f1"], T)},
            {"type": "arc", "name": "release_edge_break", "c": rel(g["ce"], T), "r": r_rel, "p0": rel(g["f1"], T),
             "p1": rel(g["spine0"], T)},
            {"type": "line", "name": "spine", "p0": rel(g["spine0"], T),
             "p1": rel(g["spine0"] + d * (st_t - eb - float(np.dot(g["spine0"] - C - shift, d))), T)},
        ]
    else:
        st_chain = None
    # nut-sear (TRIG-11): the sear nose cross dowel on the nut's catch blade insert, as _nut builds it: the blade is
    # a rectangle on the face plane through C_ns (normal d_ns, toward the dowel), from ns_blade_len_in toward the
    # pivot to out_len toward the periphery, every corner broken with edge_break_mm, shifted by tol_ns_face_mm along
    # d_ns. Chain from the flat outward, the way the dowel leaves at release: ground face, outer (catch) edge break,
    # outer end of the insert.
    N, Cn, dn = L["N"], L["C_ns"], L["d_ns"]
    tn = np.array([-dn[1], dn[0]])
    if np.dot(tn, Cn - N) < 0:
        tn = -tn                                                    # radially outward along the face
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(Cn - N)) - 0.05
    sh_n = dn * p["tol_ns_face_mm"]
    a_n = Cn - tn * p["ns_blade_len_in_mm"] + sh_n                  # inner end of the face line (before the break)
    b_n = Cn + tn * out_len + sh_n                                  # outer end
    nface0, nface1 = a_n + tn * eb, b_n - tn * eb
    narc_c = b_n - tn * eb - dn * eb
    nend0, nend1 = b_n - dn * eb, b_n - dn * (p["blade_t_mm"] - eb)
    nose_c = L["P_n"] + np.asarray(p["tol_nose_dowel_B"], float)
    return {"nut_sear": {
        "dowel": {"c_rel_sear_B": rel(nose_c, S), "r": float(p["dowel_d_mm"] / 2.0)},
        "blade": {"chain_rel_nut_B": [
            {"type": "line", "name": "catch_face", "p0": rel(nface0, N), "p1": rel(nface1, N)},
            {"type": "arc", "name": "catch_edge_break", "c": rel(narc_c, N), "r": eb, "p0": rel(nface1, N), "p1": rel(nend0, N)},
            {"type": "line", "name": "insert_outer_end", "p0": rel(nend0, N), "p1": rel(nend1, N)},
        ]},
    }, "sear_trigger": {
        "dowel": {"c_rel_sear_B": rel(dowel_c, S), "r": float(_rt(p))},
        "blade": {"chain_rel_trigger_B": st_chain or [
            {"type": "line", "name": "face", "p0": rel(face0, T), "p1": rel(face1, T)},
            {"type": "arc", "name": "release_edge_break", "c": rel(arc_c, T), "r": r_rel, "p0": rel(face1, T), "p1": rel(spine0, T)},
            {"type": "line", "name": "spine", "p0": rel(spine0, T), "p1": rel(spine1, T)},
        ]},
    }}


def describe(params: dict[str, Any]) -> dict[str, Any]:
    """Derived layout points and feature list (for docs / handoff), not used by the sim."""
    from px2_twin.core.cad_import import load_snapshot

    p = {**DEFAULTS, **(params or {})}
    lc = load_snapshot().latch
    L = derive(p)
    _, f_n = _nut(p, L, _nut_base_rel(p, L["N"], lc.nut_poly_rel))
    _, _, f_s = _sear(p, L)
    _, f_t = _trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    return {"layout": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in L.items() if not k.startswith("_")},
            "features": {"nut": f_n, "sear": f_s, "trigger": f_t}, "params": p}
