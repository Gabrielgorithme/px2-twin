"""SEAR-7075D: the sear's close stop as a radial ear on the lobe against a bare Ø3 dowel in design S's existing hole.

Why (close_stop.py, section 5 of the handoff): every bare dowel near the lobe meets it on a face the lobe slides along
(3.3 deg per 0.05 mm) or blocks the opening. A stop is robust when the contact normal is tangential to the sear's
rotation: the ear's stop face is a RADIAL line through the sear pivot PS, so a gap g gives g / r of rotation.

Construction (sear frame = the plates at angle 0, SEAR-CHK read-back): the dowel (Ø3, design S's frame hole
B(-202.50, 14.18), r_D = 8.43 mm from PS) seen from the sear at the stop angle theta_s = latch + GAP_DEG is the circle
rotated +theta_s about PS. The face is the radial line from PS tangent to that circle on the side that leads in
closing; the ear is the annular sector [r_c - H_IN, r_c + H_OUT] x [face, face + SPAN] (r_c the contact radius), united
with the plates and its re-entrant corners filled R1.0 (one end mill). Checks (2D sweeps, simulated):
  - closing contact angle (must be theta_s), latched gap, Wide tolerance swing (face +-0.05, hole +-0.04, sear pivot
    +-0.04: linear stack / r_c);
  - opening: no contact with the dowel down to the leg reach -48.5 deg (>= 1 deg past -43.3 and -44.3);
  - the ear swept over -48.5 .. theta_s + 0.7 against TRIG-STOPS' environment (coil, leg sweep, Tensioner, nut sweep,
    pin C, frame cross parts; >= 0.2 mm) and the trigger halves over their whole travel (uncoupled: conservative);
  - stress: the ear as a short cantilever under the sear spring's closing impact (hand, estimate).

    python docs/sear_7075d/close_ear.py [v]     -> docs/sear_7075d/close_ear.json (+ outline in the json)
Labels: geometry simulated (2D, frame B, CAD read-backs), contact angles and clearances simulated (2D sweeps),
tolerance swing hand, ear stress estimate.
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
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

PS = (-195.43266, 9.59015)
PT = (-215.89, 6.0)
HOLE_S = (-202.50, 14.18)
GAP_DEG = 2.25
A_LEG = -48.5
TH_REST, TH_OVER = -0.8053, 19.871


def first_contact(sear, obst, a0, a1, step):
    for a in np.arange(a0, a1 + (step if a1 > a0 else -step) * 0.5, step if a1 > a0 else -step):
        if affinity.rotate(sear, -a, origin=PS).intersects(obst):
            return round(float(a), 3)
    return None


def ear(S, theta_s, span, r_in, h_out):
    """A radial tab grown from the lobe: the annular sector [r_in, r_c + h_out] x [face, face + span] about PS (sear
    frame), r_in inside the lobe so the tab is one piece with it; its leading face is the radial line tangent to the
    dowel at the stop angle. No fill on the face side (the end mill leaves the face's outer corner sharp-free by an
    R0.3 break, not modelled)."""
    D = np.array(affinity.rotate(Point(HOLE_S), theta_s, origin=PS).coords[0])
    d = D - np.array(PS)
    rD = float(np.hypot(*d))
    phiD = math.atan2(d[1], d[0])
    off = math.asin(1.5 / rD)
    rc = math.sqrt(rD ** 2 - 1.5 ** 2)
    # in the sear frame the dowel moves +angle (CCW) as the sear closes: the ear sits CCW of the dowel, its face the
    # tangent on the dowel's CCW side
    f0 = phiD + off
    angs = np.linspace(f0, f0 + math.radians(span), 40)
    r0, r1 = r_in, rc + h_out
    sec = Polygon([(PS[0] + r0 * math.cos(a), PS[1] + r0 * math.sin(a)) for a in angs] +
                  [(PS[0] + r1 * math.cos(a), PS[1] + r1 * math.sin(a)) for a in angs[::-1]])
    U = unary_union([S, sec]).buffer(0)
    U = max(getattr(U, "geoms", [U]), key=lambda g: g.area)
    return U, sec, rc, rD


def leg_at(a, seat, PD, L=7.0, w=0.6):
    """The sear spring's leg at sear angle a: the line from the coil centre PD to where the 7.0 mm leg tip meets the
    seat path (SEAR-CHK/TRIG-STOPS' SEAT, sear rest frame) rotated with the sear; wire radius w (0.6, as TRIG-STOPS)."""
    from shapely.geometry import LineString
    sp = affinity.rotate(seat, -a, origin=PS)
    hit = sp.intersection(Point(PD).buffer(L, 256).exterior)
    if hit.is_empty:
        return None
    q = hit if hit.geom_type == "Point" else list(hit.geoms)[0]
    return LineString([PD, (q.x, q.y)]).buffer(w, 16)


def collar_trim(S, latch, theta_s, dow, E, T, st):
    """(b) A steel collar of OD d over the Ø3 dowel in design S's hole, the sear trimmed by the collar swept over the
    sear angles -40 .. theta_s (sear frame): the trimmed lobe meets the collar first at theta_s, on the swept end cap,
    whose leading point has a tangential normal (robust like a radial face: delta / r per mm). Per OD: closing and
    opening contact, trim area and depth, the trimmed edge's distance to the spring-leg seat path and to every hole of
    the plates (walls), and the latched gap."""
    import sear_lobe_scan as SL
    from hook import sear_plates
    P = sear_plates()
    res = []
    for d in (3.4, 3.6, 3.8, 4.0, 4.5, 5.0):
        col = Point(HOLE_S).buffer(d / 2, 128)
        sw = unary_union([affinity.rotate(col, a, origin=PS) for a in np.arange(-40.0, theta_s + 0.001, 0.05)])
        trim = S.intersection(sw)
        S2 = S.difference(sw).buffer(0)
        S2 = max(getattr(S2, "geoms", [S2]), key=lambda g: g.area)
        ac = first_contact(S2, col, latch - 1.0, theta_s + 1.0, 0.01)
        ao = first_contact(S2, col, -40.0, -60.0, 0.1)
        walls = {}
        for k, g in P.items():
            for i, h in enumerate(g.interiors):
                from shapely.geometry import Polygon as _P
                hp = _P(h.coords)
                if hp.area < 0.3:
                    continue
                walls[f"{k}_hole{i}_d{2 * (hp.area / math.pi) ** 0.5:.2f}_at_{hp.centroid.x:.2f}_{hp.centroid.y:.2f}"] = round(float(hp.distance(sw)), 3)
        depth = 0.0
        if not trim.is_empty:
            import shapely
            depth = max(S.exterior.distance(Point(q)) for q in shapely.get_coordinates(trim))
        res.append({"OD_mm": d, "close_deg": ac, "open_deg": ao, "trim_mm2": round(float(trim.area), 3),
                    "trim_depth_mm": round(float(depth), 3),
                    "trim_to_leg_seat_mm": round(float(sw.distance(SL.SEAT)), 3),
                    "latched_gap_mm": round(float(affinity.rotate(S2, -latch, origin=PS).distance(col)), 3),
                    "min_wall_to_holes_mm": min(walls.values()) if walls else None,
                    "walls_mm": walls,
                    "collar_clear_env_mm": {k: round(float(col.distance(g)), 3) for k, g in E.items() if k not in ("nut_sweep",)},
                    "collar_clear_nut_sweep_mm": round(float(col.distance(E["nut_sweep"])), 3)})
        print(json.dumps({k: v for k, v in res[-1].items() if k != "walls_mm"}), flush=True)
    return res


def trigger_pad(latch, theta_s, rest=-1.55):
    """(c) The trigger halves as the close stop (SEAR-7075C's alternative): the sear cheeks' first closing contact
    with the trigger halves (outer-face outline, trigger at the design rest) and the local pad on the trigger (a
    uniform growth of its edge within 1.5 mm of the contact point) that brings it to theta_s; its sensitivity, the
    contact normal, the latched gap and the pad's clearance to the sear plates over hook.py's coupled states."""
    import hw_geom as H
    import hook as HK
    from hook import sear_plates
    from shapely.ops import nearest_points
    P = sear_plates()
    C = unary_union([P["cheek_m"], P["cheek_p"]])
    S = unary_union(list(P.values()))
    Tt = H.trigger_faces()["-5.25"]
    Tt = max(getattr(Tt, "geoms", [Tt]), key=lambda g: g.area)
    Tr = affinity.rotate(Tt, -rest, origin=PT)
    a_bare = first_contact(C, Tr, latch - 1.0, 14.0, 0.01)
    a, b = nearest_points(affinity.rotate(C, -a_bare + 0.02, origin=PS), Tr)
    cp = affinity.rotate(b, rest, origin=PT)
    rows = []
    for d in np.arange(0.20, 0.451, 0.025):
        pad = Tt.buffer(d, 32).intersection(Point(cp.x, cp.y).buffer(1.5, 64)).difference(Tt)
        T2 = unary_union([Tt, pad])
        rows.append((round(float(d), 3), first_contact(C, affinity.rotate(T2, -rest, origin=PT), latch - 1.0, 14.0, 0.01), pad))
    d_best, a_best, pad = min(rows, key=lambda r: abs((r[1] or 99) - theta_s))
    i = [r[0] for r in rows].index(d_best)
    slope = (rows[i - 1][1] - rows[i + 1][1]) / (rows[i + 1][0] - rows[i - 1][0]) * 0.05     # deg per 0.05 mm
    ax, ay = a.x - PS[0], a.y - PS[1]
    nv = np.array([b.x - a.x, b.y - a.y])
    nv = nv / (np.linalg.norm(nv) + 1e-12)
    tv = np.array([ay, -ax]) / math.hypot(ax, ay)
    st = HK.states()
    # the sear is above its latch only while the trigger is at rest and the sear swings closed (cocking): the pad
    # must clear the sear in every coupled state up to the latch (the stop itself is the contact at theta_s)
    st = {k: [v[0], [latch if k == "S1" else max(v[1][0], A_LEG), latch]] for k, v in st.items()}
    st["S1"][0] = [rest, st["S1"][0][1]]
    st["S2"][0] = [rest, st["S2"][0][1]]
    cl = {}
    for k, ((t0, t1), (a0, a1)) in st.items():
        best = 99.0
        for th in np.arange(t0, t1 + 0.01, 0.5):
            pr = affinity.rotate(pad, -th, origin=PT)
            for aa in np.arange(a0, a1 + 0.01, 0.5):
                best = min(best, float(pr.distance(affinity.rotate(S, -aa, origin=PS))))
        cl[k] = round(best, 3)
    lin = 0.05 + 0.05 + 0.04 + 0.04 + 0.008
    rss = math.sqrt(2 * 0.05 ** 2 + 2 * 0.04 ** 2 + 0.008 ** 2)
    per_mm = slope / 0.05
    out = {"trigger_rest_deg": rest, "bare_close_deg": a_bare, "contact_B": [round(a.x, 3), round(a.y, 3)],
           "contact_r_from_PS_mm": round(math.hypot(ax, ay), 3), "cos_normal_tangential": round(float(abs(nv @ tv)), 3),
           "pad_scan": [[r[0], r[1]] for r in rows], "pad_mm": d_best, "close_deg": a_best,
           "deg_per_0.05mm": round(slope, 3),
           "close_minus_latch_deg": round(a_best - latch, 3),
           "wide_swing_deg_linear": round(per_mm * lin, 3), "wide_swing_deg_rss": round(per_mm * rss, 3),
           "d12_swing_deg_linear": round(per_mm * (0.02 + 0.02 + 0.02 + 0.02 + 0.008), 3),
           "latched_gap_mm_est": round(math.radians(a_best - latch) * math.hypot(ax, ay) * abs(float(nv @ tv)), 3),
           "pad_clear_to_sear_coupled_mm": cl,
           "pad_outline_trigger_rest_frame_B": [[round(x, 3), round(z, 3)] for x, z in
                                                (pad.exterior.coords if pad.geom_type == "Polygon" else [])],
           "trigger_rest_sensitivity_deg": {str(r2): first_contact(C, affinity.rotate(Tt, -r2, origin=PT), latch - 1.0, 14.0, 0.01)
                                            for r2 in (rest - 0.1, rest + 0.1)}}
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("pad_outline")}), flush=True)
    return out


def main():
    import sear_lobe_scan as SL
    from hook import sear_plates
    import hw_geom as H
    v = float(sys.argv[1]) if len(sys.argv) > 1 else -1.00
    latch = 2.8 + 5.6 * (-0.52 - v)
    theta_s = latch + GAP_DEG
    S = unary_union(list(sear_plates().values()))
    E = SL.env_all()
    dow = Point(HOLE_S).buffer(1.5, 96)
    print("latch", latch, "stop", theta_s, flush=True)
    T = H.trigger_faces()["-5.25"]
    T = max(getattr(T, "geoms", [T]), key=lambda g: g.area)
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "v_mm": v, "latch_deg": round(latch, 3),
           "stop_target_deg": round(theta_s, 3), "dowel_B": list(HOLE_S), "candidates": []}
    import hook as HK
    st = HK.states()
    # coupled trigger/sear states of hook.py (S1 latched, S2 take-up with the sear free, S3 beyond the break), the
    # sear's upper end moved from the old 2.8 latch + 2.0 to this design's stop + 0.7
    st = {k: [v[0], [max(v[1][0], A_LEG) if k != "S1" else latch, theta_s + 0.7]] for k, v in st.items()}
    nut_env = E["nut_sweep"]
    keep = {k: g for k, g in E.items() if k in ("tensioner", "midarm", "pin_C", "spring_coil")}
    best = None
    for span in (6.0, 8.0, 10.0, 12.0):
        for r_in, h_out in ((4.0, 0.6), (4.0, 1.0)):
            U, sec, rc, rD = ear(S, theta_s, span, r_in, h_out)
            new = U.difference(S.buffer(1e-3))
            new = max(getattr(new, "geoms", [new]), key=lambda g: g.area)
            ac = first_contact(U, dow, latch - 1.0, theta_s + 1.0, 0.01)
            ao = first_contact(U, dow, latch, A_LEG - 1.0, 0.1)
            gap = float(affinity.rotate(U, -latch, origin=PS).distance(dow))
            angs = np.arange(A_LEG, theta_s + 0.75, 0.25)
            sw = unary_union([affinity.rotate(new, -a, origin=PS) for a in angs])
            cl = {k: round(float(sw.distance(g)), 3) for k, g in keep.items()}
            cl["nut_sweep_uncoupled"] = round(float(sw.distance(nut_env)), 3)
            dl = []
            for a in angs:
                lg = leg_at(a, SL.SEAT, SL.PD)
                if lg is not None:
                    dl.append(float(affinity.rotate(new, -a, origin=PS).distance(lg)))
            cl["spring_leg_coupled"] = round(min(dl), 3) if dl else None
            dT = []
            for k, ((t0, t1), (a0, a1)) in st.items():
                Ts = unary_union([affinity.rotate(T, -th, origin=PT) for th in np.arange(t0, t1 + 0.01, 0.5)])
                Es = unary_union([affinity.rotate(new, -a, origin=PS) for a in np.arange(a0, a1 + 0.01, 0.5)])
                cl[f"trigger_{k}"] = round(float(Ts.distance(Es)), 3)
            c = {"span_deg": span, "r_in_mm": r_in, "h_out_mm": h_out, "r_contact_mm": round(rc, 3),
                 "close_deg": ac, "open_deg": ao, "latched_gap_mm": round(gap, 3),
                 "ear_area_mm2": round(float(new.area), 2), "clear_mm": cl,
                 "clear_min_mm": min(v for v in cl.values() if v is not None)}
            out["candidates"].append(c)
            ok = (ac is not None and abs(ac - theta_s) < 0.05 and (ao is None or ao <= A_LEG) and c["clear_min_mm"] >= 0.2)
            c["ok"] = ok
            print(json.dumps(c), flush=True)
            if ok and (best is None or c["span_deg"] > best[0]["span_deg"] or
                       (c["span_deg"] == best[0]["span_deg"] and c["h_out_mm"] > best[0]["h_out_mm"])):
                best = (c, U, new)
    if best:
        c, U, new = best
        rc = c["r_contact_mm"]
        # Wide swing: face position +-0.05, dowel hole +-0.04, sear pivot hole +-0.04, frame hole-to-hole +-0.04,
        # play 0.008: linear worst; per mm of tangential gap 1/r_c rad
        lin = 0.05 + 0.04 + 0.04 + 0.04 + 0.008
        rss = math.sqrt(0.05 ** 2 + 3 * 0.04 ** 2 + 0.008 ** 2)
        c["wide_swing_deg_linear"] = round(math.degrees(lin / rc), 3)
        c["wide_swing_deg_rss"] = round(math.degrees(rss / rc), 3)
        c["d12_swing_deg_linear"] = round(math.degrees((0.02 + 3 * 0.02 + 0.008) / rc), 3)
        c["gap_past_latch_wide_deg"] = [round(GAP_DEG - c["wide_swing_deg_linear"], 3), round(GAP_DEG + c["wide_swing_deg_linear"], 3)]
        # ear stress (estimate): the sear closing under its spring stops on the ear; energy 0.5 * k * th^2 of the
        # spring is small; the static case is the spring torque at the stop (SEAR-BUSH: ~150 N.mm upper estimate,
        # assumed) over r_c; the ear root sees M = F * h_out at a section ~ (span chord) x t (one 1.74 mm cheek, the
        # thinnest plate, assumed alone)
        Tq = 150.0
        F = Tq / rc
        chord = 2 * (rc - 1.0) * math.sin(math.radians(c["span_deg"] / 2))
        t = 1.74
        sig = 6 * F * (c["h_out_mm"] + 1.0) / (t * chord ** 2)
        c["ear_root_bending_MPa_est"] = round(sig, 1)
        c["ear_force_N_est"] = round(F, 1)
        out["chosen"] = c
        out["ear_outline_sear_frame_B"] = [[round(x, 3), round(z, 3)] for x, z in new.exterior.coords] if new.geom_type == "Polygon" else None
        out["sear_with_ear_latched_B"] = [[round(x, 3), round(z, 3)] for x, z in affinity.rotate(U, -latch, origin=PS).exterior.coords]
    else:
        out["chosen"] = None
    out["collar_trim"] = collar_trim(S, latch, theta_s, dow, E, T, st)
    out["trigger_pad"] = trigger_pad(latch, theta_s)
    (HERE / "close_ear.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps(out.get("chosen"), indent=1))


if __name__ == "__main__":
    main()
