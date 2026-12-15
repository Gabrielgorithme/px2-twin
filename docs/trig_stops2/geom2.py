"""TRIG-STOPS2 geometry: the sear's plates as CAD-D2 drew them (docs/cad/CAD-D2/sear_readback.json), design S's lobe
step, and the new tooth on the centre plate (a cradle round the sleeve), in frame B at the sear's latch pose.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import verify_contact as V  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import hw_geom as H  # noqa: E402

PS = tuple(H.PIV["sear"])
C_SL, R_O, T_WALL, D_PIN = (-202.25, 14.5), 3.25, 1.75, 3.0
A_OPEN_S = -33.975                     # design S: first head contact (TRIG-STOPS sear_session4 lead)
Y = {"cheek_m": (-5.25, -3.5), "centre": (-3.5, 3.5), "cheek_p": (3.5, 5.25), "sleeve": (-5.25, 2.85), "rib": (3.25, 5.25)}
W_CHEEK = 1.75                          # -y cheek under the sleeve
W_CENTRE = 2.85 - (-3.5)                # centre plate (and its tooth) under the sleeve: 6.35
W_SLEEVE = 8.1                          # loaded sleeve length (dowel bending law)


def to_sear(pt, a):
    """A frame-B point, seen in the sear's latch-pose frame when the sear is at twin angle a."""
    return affinity.rotate(Point(pt), a, origin=PS)


def plates():
    """CAD plates with design S's lobe step (the sleeve grown by 0.2 swept from the head contact to 0 deg, inside
    TRIG-STOPS' lobe box), cut from the -y cheek and the centre plate (the rib keeps the +y cheek's corner)."""
    P, _ = V.plates_B()
    cut = SL.LOBE_BOX.intersection(SL.sweep_in_sear_frame(Point(C_SL).buffer(R_O + 0.2, 192), A_OPEN_S, 0.0, step=0.1))
    return {"cheek_m": P["cheek"].difference(cut), "centre": P["centre"].difference(cut), "cheek_p": P["cheek"],
            "cut": cut}


def tooth(phi_c, gap, half_arc, h, base_box=(-197.6, 11.0, -193.6, 13.2), n=96):
    """The tooth: a cradle of radius R_O + gap round the sleeve's place in the sear frame at twin angle phi_c, spanning
    +-half_arc deg about the sleeve's direction of travel there, h thick, filled down to the centre plate's top under
    the head (convex hull with the centre plate inside base_box), minus the cradle disk."""
    q = to_sear(C_SL, phi_c)
    rq = (q.x - PS[0], q.y - PS[1])
    tdir = math.degrees(math.atan2(-rq[0], rq[1]))          # clockwise tangent: the sleeve's travel as the sear opens
    Rc = R_O + gap
    pts = []
    for k in range(n + 1):
        a = math.radians(tdir - half_arc + 2 * half_arc * k / n)
        pts.append((q.x + (Rc + h) * math.cos(a), q.y + (Rc + h) * math.sin(a)))
        pts.append((q.x + (Rc - 0.3) * math.cos(a), q.y + (Rc - 0.3) * math.sin(a)))
    P = plates()
    base = P["centre"].intersection(box(*base_box))
    hull = unary_union([Polygon(pts).convex_hull, base]).convex_hull
    t = hull.difference(Point(q.x, q.y).buffer(Rc, 256))
    return t, {"cradle_centre_B_latch_pose": [round(q.x, 3), round(q.y, 3)], "cradle_R_mm": round(Rc, 3),
               "travel_dir_deg": round(tdir, 2), "phi_c_deg": phi_c, "half_arc_deg": half_arc, "h_mm": h}


def env():
    """Everything the tooth (y -3.5..+3.5) must clear while the sear swings: TRIG-STOPS' environment (Tensioner, midarm,
    trigger sweep, pin C, pin D), design S's coil on the Ø3 pin D, the nut stop's dowel and sleeve (design F), and the
    sear stop's own dowel (bare, it runs through the tooth's plane)."""
    E = SL.env_all()
    for k in ("spring_coil", "spring_leg_sweep", "nut_sweep"):
        E.pop(k, None)
    E["coil_designS"] = Point(-208.06, 11.71).buffer(3.0, 64)
    E["nut_stop_F"] = Point(-192.0, 22.4).buffer(3.25, 64)
    return E


def nut_rel_sweep():
    """The nut as the sear sees it (sear latch-pose frame) along the release table (geom_tables: sear riding the nut)
    and over the open band (nut 36-57 deg x sear 30-51 deg open), where the stops act."""
    gt = json.loads((ROOT / "docs" / "trig_stops" / "geom_tables.json").read_text(encoding="utf-8"))
    nut = H.nut_B().simplify(0.02)
    rel = lambda th, ph: affinity.rotate(H.place(nut, "nut", th), -ph, origin=PS)
    poses = list(zip(gt["sear"]["theta_deg"][::10], gt["sear"]["open_deg"][::10]))
    poses += [(t, p) for t in range(36, 58, 3) for p in range(30, 52, 3)]
    # closed band: nut at the latch (-1..+1 deg) with the sear anywhere up to its close stop (+1.9, band 0.8-3.2)
    poses += [(t, -p) for t in (-1.0, -0.5, 0.0, 0.5, 1.0) for p in np.arange(-0.5, 3.51, 0.5)]
    return unary_union([rel(t, p) for t, p in poses]).simplify(0.01), len(poses)


CLEAR = 0.2                     # running clearance kept by the tooth to every other part (TRIG-HW rule, mm)
Z_TOP = 22.5                    # frame B: stay under the plates' top edge (z 23.0, bolt and string above)


def obstacles():
    E = env()
    E["pivot_nut"] = Point(H.PIV["nut"]).buffer(1.5, 64)
    E["pivot_trigger"] = Point(H.PIV["trigger"]).buffer(1.5, 64)
    E["above_plates"] = box(-260.0, Z_TOP, -150.0, 60.0)
    return E


def forbidden(swing=(-47.0, 3.5), step=0.5, band="centre"):
    """The region of the sear's latch-pose frame that some other part (grown by CLEAR) reaches at some sear angle of
    the swing, and the nut's relative sweep grown by CLEAR. band "cheek" (|y| 3.5..5.25): the nut (6.6 wide, |y| <= 3.3)
    and design F's sleeve (on the nut's width) are not in the cheeks' planes; the nut stop's bare Ø3 dowel is."""
    O = obstacles()
    if band == "cheek":
        O["nut_stop_F"] = Point(-192.0, 22.4).buffer(1.5, 64)
    E = unary_union(list(O.values()))
    n = int(round((swing[1] - swing[0]) / step))
    reg = unary_union([affinity.rotate(E, swing[0] + k * step, origin=PS) for k in range(n + 1)])
    # the sleeve itself over the sear's free swing (+3.5 deg down to the rim rest, -31.0): the tooth meets it only
    # past the head's first contact (-33.96)
    sl = Point(C_SL).buffer(R_O, 128)
    reg = unary_union([reg] + [affinity.rotate(sl, a, origin=PS) for a in np.arange(-31.0, 3.51, 0.25)])
    if band == "cheek":
        return reg.buffer(CLEAR, 32)
    nut, _ = nut_rel_sweep()
    return unary_union([reg, nut]).buffer(CLEAR, 32)


def tooth_final(phi_c=-33.3, gap=0.1, half_arc=80.0, h=1.5, forb=None, r_corner=0.5):
    """The tooth trimmed to the free space, with its outside corners rounded (r_corner) for an end mill."""
    t, info = tooth(phi_c, gap, half_arc, h)
    forb = forb if forb is not None else forbidden()
    tt = t.difference(forb)
    parts = [g for g in getattr(tt, "geoms", [tt]) if g.area > 0.05]
    tt = max(parts, key=lambda g: g.area)
    tt = tt.buffer(-r_corner, 32).buffer(r_corner, 32)            # round convex corners (tool radius)
    q = Point(info["cradle_centre_B_latch_pose"])
    tt = tt.difference(q.buffer(info["cradle_R_mm"], 256))
    parts = [g for g in getattr(tt, "geoms", [tt]) if g.area > 0.05]
    tt = max(parts, key=lambda g: g.area)
    info["trimmed_area_mm2"] = round(tt.area, 3)
    return tt, info
