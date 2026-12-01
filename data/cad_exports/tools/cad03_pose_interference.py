"""CAD-03 rework (audit CAD-03.1 findings 2, 3, 4): offline checks of the CAD-03 edits through the stroke.

Why offline and not in SolidWorks: see docs/cad/CAD_CHANGES_2026-12-01.md, CAD-03 rework. In short: the API
does not drive the mechanism without a temporary mate edit in the Load configuration, and on this PC the
assembly-context reads around the midarm hung or crashed SolidWorks four times on 2026-12-01.

Method (independent of the auditor's y-slicing): exact 3D mesh booleans (manifold3d) on the CAD-01 export pack
2026-11-30_v1 (Load = saved stow pose), with the CAD-03 edits applied to the meshes:
  - midarm pair (PlateMidarmV2-2, PlateMidarmV2_M-1, M3x8-1/-2): y - 0.5 (A. Arm Distance1 0.55 -> 1.05)
  - TriggerSpringSupport-1: z + 0.2306 (MidPlateV2 Sketch10 hole 12.8194 -> 13.05)
  - both MidPlateV2: for x <= -189.5 the material at |y| 3.5..5.5 is moved to |y| 5.5..7.5 (Cut-MidRearRelief
    reversed; the x-z outline is unchanged by C3-1)
The mechanism is placed with the rules of 2026-12-01_asbuilt.json full_draw_pose.method: lever turned about its
pivot; rear pin on z 6, closure with R = 86.4 (D6@PlateArm) and L = 125.4 (D14@PlateMidarmV2); midarm placed by its
two pins; carriage upright for x_r <= -35.21 (both pins on the straight slots), on the stow branch the front pin on
the R17 arc about (-15.2097, 0); rear-pin sliders translated; closer bushings translated with the closer rod
(Parallel14); front-pin sliders turned to lie along the path tangent.
Trigger, sear and nut stay in their saved pose (trigger not rotated).

Outputs (stdout, JSON): interference volume of every midarm part against every other moved or static part at stow
(exact saved transforms), catch, mid-stroke, full draw, rear stop and a 2 mm sweep, before and after the edits;
the midarm eye footprint distances to the closer bushings and the 4.3x0 rear-pin sliders, with y gaps (finding 3);
the midarm's smallest section normal to its pin line (finding 2).
All values derived from CAD geometry (nominal); nothing measured.

Run from the repository root: python data/cad_exports/tools/cad03_pose_interference.py [--sweep-step 2.0] [--out file]
"""
import argparse
import json
import math
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "data" / "cad_exports" / "2026-11-30_v1"
AS = json.loads((ROOT / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json").read_text(encoding="utf-8"))
T = json.loads((PACK / "transforms.json").read_text(encoding="utf-8"))["components"]

LK = AS["linkage"]
O = np.array(LK["lever_pivot_B"]["value"])
RC = LK["crank_R_mm"]["value"]
LM = LK["midarm_L_mm"]["value"]
PS = LK["pins_at_stow_B"]
CRANK_S = np.array(PS["crank_pin"]["value"])
REAR_S = np.array(PS["rear_pin"]["value"])
FRONT_S = np.array(PS["front_pin"]["value"])
CLOSER_S = np.array(PS["closer_rod"]["value"])
FRONT_C = np.array(LK["front_pin_C"]["value"])
CLOSER_C = np.array(LK["closer_rod_C"]["value"])
ARC_C = np.array(AS["pin_paths"]["front"]["arc"]["c"])
ARC_R = AS["pin_paths"]["front"]["arc"]["r"]
PITCH = LK["pin_pitch_mm"]["value"]
X_UPRIGHT = -35.21  # carriage upright for x_r <= this (CAD_CHANGES 2026-11-29, asbuilt full_draw_pose)
POSES = {"catch": -35.21, "mid_stroke": -108.0, "full_draw": -180.7944, "rear_stop": -183.5197}

MIDARM = ["A. Arm-1/PlateMidarmV2-2", "A. Arm-1/PlateMidarmV2_M-1", "A. Arm-1/M3x8-1", "A. Arm-1/M3x8-2"]
GROUPS = ("midarm", "body", "trigger", "sear", "nut", "lever", "carriage", "rear_pin_sliders", "closer_bushings", "front_pin_sliders")


def load(name, edited):
    c = T[name]
    m = trimesh.load(PACK / c["mesh"], force="mesh")
    R = np.array(c["Load"]["R_rowvec"]).reshape(3, 3)
    v = m.vertices @ R + np.array(c["Load"]["T_mm"])
    m = trimesh.Trimesh(v, m.faces, process=True)
    m.merge_vertices(digits_vertex=4)  # some STL exports (TriggerLeft) have near-duplicate vertices on seams
    if edited:
        if name in MIDARM:
            m.apply_translation([0, -0.5, 0])
        if name.endswith("TriggerSpringSupport-1"):
            m.apply_translation([0, 0, 0.2306])
    return m


def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def midplate_edit(man):
    """C3-1: move the rear band (x <= -189.5) from |y| 3.5..5.5 to |y| 5.5..7.5 on the side this plate is on."""
    bb = man.bounding_box()  # (xmin, ymin, zmin, xmax, ymax, zmax)
    s = 1.0 if bb[4] > 0 else -1.0
    y0, y1 = sorted((s * 3.5, s * 5.5))
    cut = box(-1000, -189.5, y0, y1, -1000, 1000)
    band = man ^ cut
    return (man - cut) + band.translate([0, s * 2.0, 0])


def rot_xz(deg, about):
    """4x3 affine matrix for manifold3d: rotation in the x-z plane by deg (x->z positive) about point (x, z)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    ax, az = about
    # x' = ax + c(x-ax) - s(z-az); z' = az + s(x-ax) + c(z-az)
    return [[c, 0, -s, ax - c * ax + s * az], [0, 1, 0, 0], [s, 0, c, az - s * ax - c * az]]


def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def crank_for(rear):
    d = np.linalg.norm(rear - O)
    a = (RC ** 2 - LM ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(RC ** 2 - a ** 2)
    u = (rear - O) / d
    p = O + a * u
    n = np.array([-u[1], u[0]])
    c1, c2 = p + h * n, p - h * n
    # the branch the CAD is on: at stow the crank pin is below the pin line (z -4.55)
    ref = CRANK_S if np.linalg.norm(rear - REAR_S) < 1e-6 else None
    return min((c1, c2), key=lambda c: c[1]) if ref is None else min((c1, c2), key=lambda c: np.linalg.norm(c - ref))


def front_for(xr):
    rear = np.array([xr, 6.0])
    if xr <= X_UPRIGHT:
        return rear + FRONT_C
    d = np.linalg.norm(rear - ARC_C)
    a = (PITCH ** 2 - ARC_R ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(max(PITCH ** 2 - a ** 2, 0.0))
    u = (ARC_C - rear) / d
    p = rear + a * u
    n = np.array([-u[1], u[0]])
    return max((p + h * n, p - h * n), key=lambda q: q[0])


def rigid(frm_a, frm_b, to_a, to_b):
    """affine placing a body so that segment frm_a->frm_b maps onto to_a->to_b (x-z plane, rotation about y)."""
    d = ang(to_b - to_a) - ang(frm_b - frm_a)
    M = np.array(rot_xz(d, frm_a) + [[0, 0, 0, 1]])
    M[0, 3] += to_a[0] - frm_a[0]
    M[2, 3] += to_a[1] - frm_a[1]
    return M[:3].tolist()


def pose_mats(xr):
    rear = np.array([xr, 6.0])
    crank = crank_for(rear)
    front = front_for(xr)
    th = math.radians(ang(front - rear) - ang(FRONT_C))
    Rm = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    closer = rear + Rm @ CLOSER_C
    lever_d = ang(crank - O) - ang(CRANK_S - O)
    if xr <= X_UPRIGHT:
        tan_now = 0.0
    else:
        r = front - ARC_C
        tan_now = ang(np.array([r[1], -r[0]]))  # tangent of the arc
    r0 = FRONT_S - ARC_C
    tan_stow = ang(np.array([r0[1], -r0[0]]))
    fs = np.array(rot_xz(tan_now - tan_stow, FRONT_S) + [[0, 0, 0, 1]])
    fs[0, 3] += front[0] - FRONT_S[0]
    fs[2, 3] += front[1] - FRONT_S[1]

    def tr(dx, dz):
        return [[1, 0, 0, dx], [0, 1, 0, 0], [0, 0, 1, dz]]

    return {
        "midarm": rigid(REAR_S, CRANK_S, rear, crank),
        "lever": rot_xz(lever_d, O),
        "carriage": rigid(REAR_S, FRONT_S, rear, front),
        "rear_pin_sliders": tr(xr - REAR_S[0], 0.0),
        "closer_bushings": tr(*(closer - CLOSER_S)),
        "front_pin_sliders": fs[:3].tolist(),
    }, {"rear": rear.round(4).tolist(), "crank": crank.round(4).tolist(), "front": front.round(4).tolist(),
        "lever_turn_deg": round(lever_d, 3)}


def build(edited):
    mid, oth = {}, {}
    for name, c in T.items():
        if c.get("kind") != "part" or c["Load"].get("suppressed") or c.get("group") not in GROUPS:
            continue
        m = load(name, edited)
        if not m.is_watertight:
            trimesh.repair.fill_holes(m)
        man = to_mf(m)
        if man.status() != mf.Error.NoError or man.is_empty():
            print("skip (not manifold):", name, man.status())
            continue
        if edited and "MidPlateV2" in name:
            man = midplate_edit(man)
        (mid if name in MIDARM else oth)[name] = (man, c["group"])
    return mid, oth


def aabb_hit(a, b, pad=0.0):
    A, B = a.bounding_box(), b.bounding_box()
    return all(A[i] <= B[i + 3] + pad and B[i] <= A[i + 3] + pad for i in range(3))


def interferences(mid, oth, xr, exact=False):
    M, _ = pose_mats(xr)
    res = {}
    placed_o = {}
    for on, (om, g) in oth.items():
        placed_o[on] = om if exact or g not in M else om.transform(M[g])
    for mn, (mm, _) in mid.items():
        pm = mm if exact else mm.transform(M["midarm"])
        for on, po in placed_o.items():
            if not aabb_hit(pm, po):
                continue
            v = (pm ^ po).volume()
            if v > 1e-3:
                res[f"{mn.split('/')[-1]} x {on.split('/')[-1]}"] = round(v, 3)
    return res


def footprint(man, y0, y1):
    """x-z projection of the part between y0 and y1."""
    sl = man ^ box(-1000, 1000, y0, y1, -1000, 1000)
    if sl.is_empty():
        return None
    m = sl.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    tris = [Polygon(v[t][:, [0, 2]]) for t in np.asarray(m.tri_verts)]
    return unary_union([p.buffer(1e-6) for p in tris if p.area > 1e-9])


def prism_y(poly, half=50.0):
    """manifold prism of an x-z polygon along y (-half..half)."""
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    loops = []
    for p in polys:
        loops.append([(x, -z) for x, z in list(p.exterior.coords)[:-1]])
        loops += [[(x, -z) for x, z in list(i.coords)[:-1]] for i in p.interiors]
    cs = mf.CrossSection(loops, mf.FillRule.EvenOdd)
    # extrude along local Z, then map (X, Y, Z) -> (x = X, y = Z - half, z = -Y); proper rotation (det +1)
    return cs.extrude(2 * half).transform([[1, 0, 0, 0], [0, 0, 1, -half], [0, -1, 0, 0]])


def eye_neighbours(mid, oth, xrs):
    """finding 3: in-plane distance and x-z overlap between each midarm plate and the closer bushings and 4.3x0
    rear-pin sliders, and their y gaps."""
    M_names = ["A. Arm-1/PlateMidarmV2-2", "A. Arm-1/PlateMidarmV2_M-1"]
    N_names = [n for n in oth if ("Oblong Slider Trimmed" in n) or ("4.3x0" in n)]
    out = {"y_extents": {}, "poses": {}}
    for n in M_names + N_names:
        man = (mid.get(n) or oth.get(n))[0]
        bb = man.bounding_box()
        out["y_extents"][n.split("/")[-1]] = [round(bb[1], 3), round(bb[4], 3)]
    for xr in xrs:
        M, _ = pose_mats(xr)
        row = {}
        for mn in M_names:
            pm = mid[mn][0].transform(M["midarm"])
            mb = pm.bounding_box()
            fm = footprint(pm, mb[1], mb[4])
            for nn in N_names:
                om, g = oth[nn]
                po = om.transform(M[g])
                ob = po.bounding_box()
                fo = footprint(po, ob[1], ob[4])
                ov = fm.intersection(fo)
                r = {"xz_overlap_mm2": round(ov.area, 2), "xz_distance_mm": round(fm.distance(fo), 3),
                     "part_y_extents_gap_mm": round(max(ob[1] - mb[4], mb[1] - ob[4]), 3)}
                if ov.area > 1e-3:
                    # y gap where the footprints overlap: midarm material inside the neighbour's x-z footprint
                    inside = pm ^ prism_y(fo)
                    ib = inside.bounding_box()
                    r["midarm_y_inside_footprint"] = [round(ib[1], 3), round(ib[4], 3)]
                    r["y_gap_in_overlap_mm"] = round(max(ob[1] - ib[4], ib[1] - ob[4]), 3)
                row[f"{mn.split('/')[-1]} | {nn.split('/')[-1]}"] = r
        out["poses"][str(round(xr, 4))] = row
    return out


def smallest_section(mid):
    """finding 2: smallest section of each midarm plate on planes normal to its pin line, 4 mm clear of each pin."""
    out = {}
    rear = np.array([REAR_S[0], 0.0, REAR_S[1]])
    crank = np.array([CRANK_S[0], 0.0, CRANK_S[1]])
    ax = crank - rear
    L = np.linalg.norm(ax)
    ax /= L
    a_deg = math.degrees(math.atan2(ax[2], ax[0]))
    for mn in ["A. Arm-1/PlateMidarmV2-2", "A. Arm-1/PlateMidarmV2_M-1"]:
        man = mid[mn][0]
        bb = man.bounding_box()
        # pin line onto +z, rear pin at the origin; manifold slices normal to z
        m2 = man.transform(rot_xz(90.0 - a_deg, (rear[0], rear[2]))).translate([-rear[0], 0, -rear[2]])
        prof = []
        for s in np.arange(-6.0, L + 6.0, 0.05):
            cs = m2.slice(float(s))
            a = cs.area()
            if a > 0:
                b = cs.bounds()  # (xmin, ymin, xmax, ymax) in the slice plane
                prof.append((float(s), a, b))
        mid_zone = [p for p in prof if 4.0 <= p[0] <= L - 4.0]
        best = min(mid_zone, key=lambda p: p[1])
        at_rear = min(prof, key=lambda p: abs(p[0]))
        at_crank = min(prof, key=lambda p: abs(p[0] - L))
        out[mn.split("/")[-1]] = {
            "min_section_4mm_clear_of_pins_mm2": round(best[1], 2), "at_mm_from_rear_pin": round(best[0], 2),
            "extent_across_mm": round(best[2][2] - best[2][0], 2), "extent_y_mm": round(best[2][3] - best[2][1], 3),
            "section_through_rear_pin_axis_mm2": round(at_rear[1], 2),
            "section_through_crank_pin_axis_mm2": round(at_crank[1], 2),
            "pin_line_length_mm": round(L, 2), "plate_y_extent_mm": [round(bb[1], 3), round(bb[4], 3)]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep-step", type=float, default=2.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    res = {"provenance": "derived (offline mesh booleans on pack 2026-11-30_v1 with the CAD-03 edits applied; nominal; "
                         "nothing measured)", "tool": "data/cad_exports/tools/cad03_pose_interference.py"}
    sets = {"before": build(False), "after": build(True)}
    res["stow_exact_saved_pose"] = {k: interferences(*v, REAR_S[0], exact=True) for k, v in sets.items()}
    res["stow_by_kinematics_check"] = {k: interferences(*v, REAR_S[0]) for k, v in sets.items()}
    res["poses"] = {}
    for nm, xr in POSES.items():
        res["poses"][nm] = {"x_rear_pin": xr, "pins": pose_mats(xr)[1],
                            **{k: interferences(*v, xr) for k, v in sets.items()}}
    sweep = {k: {} for k in sets}
    xs = np.arange(REAR_S[0] - 0.5, POSES["rear_stop"] - 1e-6, -a.sweep_step).tolist() + [POSES["rear_stop"]]
    for xr in xs:
        for k, v in sets.items():
            for pair, vol in interferences(*v, xr).items():
                if vol > sweep[k].get(pair, (0.0, None))[0]:
                    sweep[k][pair] = (vol, round(xr, 3))
    res["sweep_max"] = {"step_mm": a.sweep_step, "x_from": round(xs[0], 3), "x_to": round(xs[-1], 3),
                        **{k: {p: {"mm3": v[0], "at_x_r": v[1]} for p, v in sorted(s.items(), key=lambda kv: -kv[1][0])}
                           for k, s in sweep.items()}}
    res["eye_neighbours_after"] = eye_neighbours(*sets["after"], [REAR_S[0], -25.0, POSES["catch"], -60.0,
                                                                  POSES["mid_stroke"], -150.0, POSES["full_draw"],
                                                                  POSES["rear_stop"]])
    res["eye_neighbours_before_stow"] = eye_neighbours(*sets["before"], [REAR_S[0]])
    res["midarm_smallest_section"] = smallest_section(sets["after"][0])
    txt = json.dumps(res, indent=1)
    if a.out:
        Path(a.out).write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
