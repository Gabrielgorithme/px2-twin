"""DRY-LOADS part B: the T-cutter's envelope round the cam's two posts, read from STEP meshes (gmsh -> STL -> slices).

    python docs/dryfire/cutter_envelope.py cam.stl out.json

Model (all lengths mm, part frame): a full-radius T-slot cutter, axis parallel to the post (part z), head thickness
3.0 with R1.5 edges (the R1.5 groove profile read from the STEP), shank 3.0 (Gabriel). The head reaches the groove root
(post flange R - 1.5); the shank must clear the post flange by c, so the head radius is Rh = 3.0 + c at least and the
cutter axis runs on the circle rho = R + 1.5 + c round the post centre. At every angle theta of that path:
  shank clearance = dist(axis point, other material in the shank layer) - 1.5   (shank layer: the flange beyond the groove
                    on the side the tool comes from, main post z 3.6..4.2 from +z, H1 boss z -3.6..-4.2 from -z)
  head clearance  = min over groove heights of dist(axis, other material at z) - head radius at z
"Other material" = the slice's regions that do not contain the post centre (the post stands free of the rest of the cam
at every height from just above the floor to its top, read from the slices). Needs >= c everywhere the cutter
must travel. Largest flange radius R: grow the post about its fixed centre (groove depth 1.5, R1.5 profile kept)
until the minimum clearance on the arc reaches c.
"""
import json
import sys

import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union

# Eye throats (the cord's two legs meet there; part frame), from docs/fe/cam/cam_geom.py POST_THROAT_PART /
# H1_FIXED_PT_PART: the pull direction on each post is fixed on the cam (the string is dead-ended on it).
THROAT = {"main": (11.7643, -3.4129), "H1": (-10.8933, 1.5283)}
CORD_R = {"main": 1.336, "H1": 1.121}  # served primary end / bare cable centreline offsets (STR-SIZE, assumed)
RUNOUT_DEG = 5.0  # groove carried 5 deg past each leg's tangent point (assumed)
POSTS = {  # centre (fitted below), flange R, groove root R, groove z (lo, hi), shank-layer z list, sign of approach
    "main": dict(c0=(12.58, 8.56), R=4.0, z_groove=(0.6, 3.6), z_shank=(3.65, 3.9, 4.15), z_floor=(0.15, 0.35, 0.55)),
    "H1": dict(c0=(-8.11, 21.33), R=8.0, z_groove=(-3.6, -0.6), z_shank=(-3.65, -3.9, -4.15), z_floor=(-0.15, -0.35, -0.55)),
}


def cord_leaves_flange(name, cen, R):
    """The cord seated in the groove (centreline r_c = R - 1.5 + cord radius) leaves it at the tangent points from the
    throat, but each straight leg's cord band stays inside the flange circle R for another ~35-50 deg. Returns the
    tangent half-angle and the two angles (deg, relative to the pull direction, low side negative) where the legs' cord
    bands leave the flange circle: the groove must run at least that far (plus RUNOUT_DEG)."""
    tx, ty = THROAT[name]
    D = float(np.hypot(tx - cen[0], ty - cen[1]))
    pull = float(np.degrees(np.arctan2(ty - cen[1], tx - cen[0])))
    rc = R - 1.5 + CORD_R[name]
    h = float(np.degrees(np.arccos(rc / D)))
    ends = []
    for sgn in (-1, 1):
        a = np.radians(pull + sgn * h)
        tp = (cen[0] + rc * np.cos(a), cen[1] + rc * np.sin(a))
        band = LineString([tp, (tx, ty)]).buffer(CORD_R[name], 64).intersection(Point(cen).buffer(R, 512))
        xy = np.array(band.exterior.coords)
        rel = (np.degrees(np.arctan2(xy[:, 1] - cen[1], xy[:, 0] - cen[0])) - pull + 180.0) % 360.0 - 180.0
        ends.append(float(rel.max() if sgn < 0 else rel.min()))
    return h, ends


def section(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    lines = [LineString(s.vertices[e.points][:, :2]) for e in s.entities]
    reg = Polygon()
    for q in polygonize(unary_union(lines)):
        reg = reg.symmetric_difference(q)
    return reg


def fit_centre(m, c0, z, R):
    reg = section(m, z)
    g = min(getattr(reg, "geoms", [reg]), key=lambda q: q.distance(Point(c0)))
    pts = np.array([p for p in g.exterior.coords if abs(Point(p).distance(Point(c0)) - R) < 0.15])
    A = np.c_[2 * pts, np.ones(len(pts))]
    b = (pts ** 2).sum(1)
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    return (float(x[0]), float(x[1])), float(np.sqrt(x[2] + x[0] ** 2 + x[1] ** 2)), len(pts)


def main(stl, out):
    m = trimesh.load(stl)
    res = {}
    for name, p in POSTS.items():
        zf = p["z_shank"][1]
        cen, rfit, npt = fit_centre(m, p["c0"], zf, p["R"])
        C = Point(cen)
        zg = np.linspace(p["z_groove"][0] + 0.02, p["z_groove"][1] - 0.02, 11)
        zmid = 0.5 * sum(p["z_groove"])

        def r_post(z):  # the post's own profile: flange R, R1.5 groove
            dz = abs(z - zmid)
            return p["R"] - (np.sqrt(max(2.25 - dz * dz, 0.0)) if dz < 1.5 else 0.0)

        others = {}
        for z in list(p["z_shank"]) + list(zg):
            reg = section(m, float(z))
            others[round(float(z), 3)] = unary_union([g for g in getattr(reg, "geoms", [reg]) if g.distance(C) > 1e-6])
        th = np.arange(0.0, 360.0, 2.0)

        def clearances(R, c):
            rho = R + 1.5 + c
            rh = 3.0 + c
            sh, hd, fl = [], [], []
            for t in th:
                a = Point(cen[0] + rho * np.cos(np.radians(t)), cen[1] + rho * np.sin(np.radians(t)))
                sh.append(min(a.distance(others[round(float(z), 3)]) for z in p["z_shank"]) - 1.5)
                hd.append(min(a.distance(others[round(float(z), 3)]) - (rh - 1.5 + np.sqrt(max(2.25 - (z - zmid) ** 2, 0)))
                              for z in zg))
                fl.append(9.9)  # the head's faces sit at the groove edges: material below them is not in its way
            return np.array(sh), np.array(hd), np.array(fl)

        sh, hd, fl = clearances(p["R"], 0.2)
        both = np.minimum(np.minimum(sh, hd), fl)
        i = int(np.argmin(both))
        rec = {"centre_part": [round(cen[0], 3), round(cen[1], 3)], "flange_R_fit": round(rfit, 3), "fit_points": npt,
               "theta_deg": th.tolist(), "shank_clear_c02": sh.round(3).tolist(), "head_clear_c02": hd.round(3).tolist(),
               "floor_face_clear_c02": fl.round(3).tolist(),
               "tightest_c02": {"theta_deg": float(th[i]), "shank": round(float(sh[i]), 3), "head": round(float(hd[i]), 3),
                                "floor_face": round(float(fl[i]), 3)},
               "free_gap_flange_to_neighbour_min_mm": round(float(min(Point(cen).buffer(p["R"], 256).distance(others[round(float(z), 3)]) for z in p["z_shank"])), 3),
               "R_max": {}}
        for c in (0.1, 0.2, 0.3):
            lo, hi = p["R"] - 2.0, p["R"] + 3.0
            for _ in range(22):
                mid = 0.5 * (lo + hi)
                s_, h_, f_ = clearances(mid, c)
                if min(s_.min(), h_.min(), f_.min()) >= c:
                    lo = mid
                else:
                    hi = mid
            s_, h_, f_ = clearances(lo, c)
            j = int(np.argmin(np.minimum(np.minimum(s_, h_), f_)))
            rec["R_max"][f"c{c}"] = {"R_flange": round(lo, 3), "limited_at_theta_deg": float(th[j]),
                                     "by": ["shank", "head", "floor_face"][int(np.argmin([s_[j], h_[j], f_[j]]))]}
        # arcs that are free (clearance >= c 0.2) at R + 1.2 (DRY-PAST's R5.2 wish for the main post)
        s2, h2, f2 = clearances(p["R"] + 1.2, 0.2)
        ok = np.minimum(np.minimum(s2, h2), f2) >= 0.2
        rec["at_R_plus_1.2_c0.2"] = {"blocked_theta_deg": th[~ok].tolist(), "min_clear": round(float(np.minimum(np.minimum(s2, h2), f2).min()), 3)}
        # Groove on the eye's arc only. The cord sits in the groove (centreline at r_c = R - 1.5 + cord radius) and
        # leaves it at the tangent points from the throat; past each tangent point the straight leg to the throat
        # stays inside the flange radius R for another ~35-50 deg (audit 12-12), so the groove must run on to where
        # the leg's cord band clears the flange circle, plus RUNOUT_DEG. Free (no groove needed) = what is left
        # round the pull direction.
        tx, ty = THROAT[name]
        D = float(np.hypot(tx - cen[0], ty - cen[1]))
        pull = float(np.degrees(np.arctan2(ty - cen[1], tx - cen[0]))) % 360.0

        def cord_in_flange(R):
            return cord_leaves_flange(name, cen, R)

        def free_arc(R):
            _h, (e_lo, e_hi) = cord_in_flange(R)
            rel = ((th - pull + 180.0) % 360.0) - 180.0
            return (e_lo, e_hi), (rel > e_lo + RUNOUT_DEG) & (rel < e_hi - RUNOUT_DEG)  # True where no groove is needed

        def leg_clear(R, z_list):
            """Least distance from the two leg centrelines (tangent point -> throat) to other material, minus the cord
            radius, over the groove heights."""
            rc = R - 1.5 + CORD_R[name]
            h = float(np.degrees(np.arccos(rc / D)))
            out = 99.0
            for sgn in (-1, 1):
                a = np.radians(pull + sgn * h)
                tp = (cen[0] + rc * np.cos(a), cen[1] + rc * np.sin(a))
                leg = LineString([tp, (tx, ty)])
                for z in z_list:
                    out = min(out, leg.distance(others[round(float(z), 3)]) - CORD_R[name])
            return out

        zc = [z for z in zg if abs(z - zmid) < 0.9]  # the cord's own height band in the groove
        rec["pull_deg_part"] = round(pull, 2)
        rec["throat_distance_mm"] = round(D, 3)
        h0, ends0 = cord_in_flange(p["R"])
        rec["today_tangent_points_deg"] = [round((pull - h0) % 360, 1), round((pull + h0) % 360, 1)]
        rec["today_cord_leaves_flange_deg"] = [round((pull + e) % 360, 1) for e in ends0]
        rec["today_groove_free_arc_deg"] = [round((pull + ends0[0] + RUNOUT_DEG) % 360, 1),
                                            round((pull + ends0[1] - RUNOUT_DEG) % 360, 1)]
        rec["today_leg_clearance_mm"] = round(leg_clear(p["R"], zc), 3)
        rec["R_max_groove_on_cord_arc"] = {}
        for c in (0.1, 0.2, 0.3):
            lo, hi = p["R"] - 1.0, p["R"] + 4.0
            for _ in range(22):
                mid = 0.5 * (lo + hi)
                s_, h_, _f = clearances(mid, c)
                _, fa = free_arc(mid)
                need = ~fa
                if min(s_[need].min(), h_[need].min()) >= c:
                    lo = mid
                else:
                    hi = mid
            s_, h_, _f = clearances(lo, c)
            ends, fa = free_arc(lo)
            cl = np.where(fa, 99.0, np.minimum(s_, h_))
            rec["R_max_groove_on_cord_arc"][f"c{c}"] = {"R_flange": round(lo, 3), "limited_at_theta_deg": float(th[int(np.argmin(cl))]),
                                                      "groove_free_arc_deg": [round((pull + ends[0] + RUNOUT_DEG) % 360, 1),
                                                                              round((pull + ends[1] - RUNOUT_DEG) % 360, 1)],
                                                      "leg_clearance_mm": round(leg_clear(lo, zc), 3),
                                                      "post_flange_to_neighbour_gap_mm": round(float(min(Point(cen).buffer(lo, 256).distance(others[round(float(z), 3)]) for z in p["z_shank"])), 3)}
        print(name, "pull", rec["pull_deg_part"], "D", rec["throat_distance_mm"], "tangent pts", rec["today_tangent_points_deg"], "free arc", rec["today_groove_free_arc_deg"],
              "leg clear", rec["today_leg_clearance_mm"], rec["R_max_groove_on_cord_arc"], flush=True)
        res[name] = rec
        print(name, rec["centre_part"], rec["flange_R_fit"], rec["tightest_c02"], "gap", rec["free_gap_flange_to_neighbour_min_mm"],
              rec["R_max"], "R+1.2 blocked", (th[~ok].min(), th[~ok].max()) if (~ok).any() else None, flush=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
