"""REAR-HANDLE: measure today's rear handle and draw three rear-handle concepts (study only, nothing applied).

Reads the read-only CAD export data/cad_exports/2026-12-07_p2 (meshes + Load transforms, frame B, mm) and writes
docs/handles/rear_handle_concept_{A,B,C}.png and docs/handles/rear_handle_numbers.json.

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/rear_handle_sketches.py
Geometry = CAD (measured from the export); hand data = sourced (ANSUR II); loads = assumed; masses = assumed densities.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "data/cad_exports/2026-12-07_p2"
OUT = ROOT / "docs/handles"
T = json.loads((EXP / "transforms.json").read_text())

# ---------------------------------------------------------------- CAD helpers
_cache: dict = {}


def world(name: str) -> trimesh.Trimesh:
    """Mesh of the component whose last path element is `name`, in frame B (Load pose)."""
    if name in _cache:
        return _cache[name]
    key = [k for k in T["components"] if k.split("/")[-1] == name][0]
    v = T["components"][key]
    m = trimesh.load(EXP / v["mesh"])
    R = np.array(v["Load"]["R_rowvec"]).reshape(3, 3)
    m = m.copy()
    m.vertices = np.asarray(m.vertices) @ R + np.array(v["Load"]["T_mm"])
    _cache[name] = m
    return m


def side(m: trimesh.Trimesh):
    """XZ silhouette (side view) of a mesh."""
    tri = np.asarray(m.vertices)[np.asarray(m.faces)][:, :, [0, 2]]
    return unary_union([Polygon(x) for x in tri if Polygon(x).area > 1e-6]).buffer(0.01)


def all_parts():
    out = []
    for k, v in T["components"].items():
        if v["mesh"] and not v["Load"].get("suppressed") and not v["Load"].get("hidden"):
            out.append(k.split("/")[-1])
    return out


# ---------------------------------------------------------------- arm sweep (keep-out for anything in the arm's band)
ARM = ["PlateArm-1", "PlateArm_ M-1", "ArmSpacer-1", "M3x25-1", "M3x25-2"]  # A. Arm-1 lever nodes
ARM_PIVOT = (-229.8867, 6.0)  # partmap_px2_2026-12-12 lever cad_pose origin_B
ARM_CAD_DEG, ARM_STOP_DEG = -7.0132, -139.689  # cad pose; rear stop (swivel_rule_px2_2026-12-12 clash_at_rear_stop)


def arm_parts():
    return [k.split("/")[-1] for k in T["components"] if k.startswith("A. Arm-1/") and k.split("/")[-1] in ARM]


ARM_SIL = unary_union([side(world(n)) for n in arm_parts()])
ARM_Y = max(abs(world(n).bounds[i][1]) for n in arm_parts() for i in (0, 1))  # 16.9 mm half-band


def arm_at(deg):
    return affinity.rotate(ARM_SIL, deg - ARM_CAD_DEG, origin=ARM_PIVOT)


SWEEP = unary_union([arm_at(a) for a in np.arange(ARM_CAD_DEG, ARM_STOP_DEG - 0.01, -0.5)] + [arm_at(ARM_STOP_DEG)])

# ---------------------------------------------------------------- hand data (sourced) and targets
HAND = {  # ANSUR II 2012 (Gordon et al. 2014, NATICK/TR-15/007), male, mm
    "hand_length_p50": 193, "hand_length_p95": 210, "hand_breadth_p50": 88, "hand_breadth_p95": 96,
}
TARGET = {
    "clear_length_min": 100, "clear_length_good": [110, 120], "thickness": [30, 40], "circumference": [100, 125],
    "rake_deg": [15, 20], "reach_mm_assumed": [72, 80],
}
TRIGGER_FACE = (-214.2, -35.0)  # TriggerLeft front face at z -35 (finger pad height), measured below

# ---------------------------------------------------------------- the common new grip body (all three concepts)
RAKE = 18.0
REACH = 76.0  # backstrap at trigger height to trigger face (assumed target, mid of 72-80)
DEPTH_N = 42.0  # depth perpendicular to the axis, mm
WIDTH = 32.0  # side to side, mm
Z_WEB = -30.0  # web of the hand (top of the backstrap)
CLEAR = 115.0  # clear grip length along the axis below the web
TT = math.tan(math.radians(RAKE))
XB35 = TRIGGER_FACE[0] - REACH  # backstrap x at z -35


def xb(z):
    return XB35 + (z + 35.0) * TT


AX = np.array([-math.sin(math.radians(RAKE)), -math.cos(math.radians(RAKE))])  # down the grip axis (x, z)
NRM = np.array([math.cos(math.radians(RAKE)), -math.sin(math.radians(RAKE))])  # forward, normal to the axis
W0 = np.array([xb(Z_WEB), Z_WEB])  # web point on the backstrap
Z_BOT = Z_WEB - (CLEAR + 6.0) * math.cos(math.radians(RAKE))  # 6 mm pommel below the clear length


def grip_body(z_top=-28.0):
    d = DEPTH_N / math.cos(math.radians(RAKE))  # horizontal depth
    pts = [(xb(z_top), z_top), (xb(z_top) + d + 3, z_top), (xb(-60) + d, -60), (xb(-100) + d - 2.5, -100),
           (xb(Z_BOT + 8) + d + 2, Z_BOT + 8), (xb(Z_BOT) + d - 4, Z_BOT), (xb(Z_BOT) - 3, Z_BOT),
           (xb(-115) - 3.5, -115), (xb(-55), -55)]
    g = Polygon(pts).buffer(4).buffer(-4)
    return g.difference(side(world("HandleMiddle-1")).buffer(0.5))


def ellipse_perimeter(a, b):
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))


# ---------------------------------------------------------------- 1. today's rear handle, measured
def measure_today():
    L, S, Tr = world("HandleLeft-1"), world("HandleSwivel-1"), world("TriggerLeft-1")
    grip = unary_union([side(L), side(S)])

    def xr(g, z):
        b = g.intersection(LineString([(-450, z), (-100, z)])).bounds
        return round(b[0], 1), round(b[2], 1)

    rows = {z: xr(grip, z) for z in (-35, -50, -80, -110)}
    trig = {z: xr(side(Tr), z) for z in (-30, -35, -40)}
    sect = {}
    for z in (-70, -80, -100):
        polys = []
        for m in (world("HandleLeft-1"), world("HandleRight-1"), S):
            s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
            if s is not None:
                polys += [Polygon(e[:, :2]).buffer(0) for e in s.discrete]
        u = unary_union(polys)
        sect[z] = {"width_y": round(u.bounds[3] - u.bounds[1], 1), "depth_x": round(u.bounds[2] - u.bounds[0], 1),
                   "perimeter_hull": round(u.convex_hull.length, 1)}
    rear50, rear110 = rows[-50][0], rows[-110][0]
    rake_rear = math.degrees(math.atan2(rear50 - rear110, 60))
    mid50 = sum(rows[-50]) / 2
    mid110 = sum(rows[-110]) / 2
    rake_axis = math.degrees(math.atan2(mid50 - mid110, 60))
    lo = {}
    for n in ("HandleLeft-1", "HandleRight-1"):
        c = trimesh.intersections.slice_mesh_plane(world(n), [0, 0, -1], [0, 0, -28], cap=True)
        lo[n] = round(c.volume * 2.7e-3, 1)
    pivot = Point(-304.698, -36.893)
    return {
        "parts": "HandleSwivel (folding centre piece, never made) between the lower cheeks of HandleLeft/HandleRight",
        "grip_x_range_at_z": {str(k): v for k, v in rows.items()},
        "trigger_x_range_at_z": {str(k): v for k, v in trig.items()},
        "z_bottom": round(S.bounds[0][2], 1),
        "web_z_rear_notch": -30.0,
        "clear_length_axis_mm": round((-30.0 - S.bounds[0][2]) / math.cos(math.radians(rake_axis)), 1),
        "finger_length_below_trigger_finger_mm": round(-43.0 - (-120.0), 1),
        "depth_perp_z80": round((rows[-80][1] - rows[-80][0]) * math.cos(math.radians(rake_axis)), 1),
        "sections": {str(k): v for k, v in sect.items()},
        "rake_rear_edge_deg": round(rake_rear, 1),
        "rake_axis_deg": round(rake_axis, 1),
        "reach_backstrap_to_trigger_mm": round(TRIGGER_FACE[0] - rows[-35][0], 1),
        "finger_gap_grip_front_to_trigger_rear_z35": round(trig[-35][0] - rows[-35][1], 1),
        "swivel_pivot_clearance_to_arm_sweep_mm": round(pivot.distance(SWEEP), 1),
        "mass_g_6061": {"HandleSwivel": round(S.volume * 2.7e-3, 1), "HandleLeft below z-28": lo["HandleLeft-1"],
                        "HandleRight below z-28": lo["HandleRight-1"]},
        "lock_in_shooting_position": "none: free hinge, +44.5 to -86 deg (TWIN-UI4-C)",
    }


# ---------------------------------------------------------------- concepts
MAPLE = 0.706e-3  # g/mm^3, hard maple, Wood Handbook FPL-GTR-190 (SG 0.63 at 12 %)
AL = 2.70e-3
FILL = 0.82  # rounded-oval section / bounding rectangle (pi/4 = 0.785 plus the flat sides): assumed
C_PERP_MAPLE = 10.1  # MPa, compression perpendicular to grain, sugar maple (Wood Handbook Table 5-3a)
F_DESIGN = 100.0  # N at mid-grip, any direction (about 5x the 19.9 N bow weight): assumed

A_PIVOT = (-332.0, -34.0)  # chosen from a pivot search: fold window 118-144 deg
A_FOLD_DEG = 130
B_HOOK = (-300.0, -30.0)
FRONT_PIN = (-262.0, -36.0)
C_AXIS_Y, C_AXIS_Z = -23.0, -28.0


def static_band():
    """Side silhouette of every part that has material inside |y| <= 16 (the grip's band), minus moving/replaced."""
    skip = set(arm_parts()) | {"HandleSwivel-1", "HandleStock-1", "HandleLeft-1", "HandleRight-1", "M4x30-6"}
    polys = []
    for n in all_parts():
        if n in skip or n.startswith("PlateMidarm") or n.startswith("Trigger"):
            continue
        m = world(n)
        if m.bounds[1][0] < -420 or m.bounds[0][0] > -180:
            continue
        v = np.asarray(m.vertices)
        if not np.any(np.abs(v[:, 1]) <= WIDTH / 2 + 2):
            continue
        polys.append(side(m))
    # cheeks above the cut line z -28 stay
    for n in ("HandleLeft-1", "HandleRight-1"):
        polys.append(side(world(n)).intersection(box(-400, -28, -150, 60)))
    return unary_union(polys)


def concept_A(G, ST):
    """Rear fold: the grip carries a beavertail ear round the pivot; returns the body, the fold angle, the folded
    body, whether the fold path is clear, and the window of fold angles that keep 2 mm from the arm sweep."""
    px, pz = A_PIVOT
    ear = Polygon([(xb(-28.5) + 2, -28.5), (px - 7, -28.5), (px - 10, pz - 2), (px - 4, pz - 9),
                   (xb(-55), -55)]).buffer(2).buffer(-2)
    body = unary_union([G, ear, Point(A_PIVOT).buffer(8)])
    ok = [th for th in range(90, 181, 2)
          if affinity.rotate(body, -th, origin=A_PIVOT).distance(SWEEP) >= 2.0
          and affinity.rotate(body, -th, origin=A_PIVOT).distance(ST) >= 0.5]
    th = A_FOLD_DEG if A_FOLD_DEG in ok else ok[len(ok) // 2]
    f = affinity.rotate(body, -th, origin=A_PIVOT)
    path_ok = all(affinity.rotate(body, -a, origin=A_PIVOT).distance(ST) >= 0.3 for a in range(2, th + 1, 2))
    return body, (th, f, path_ok, [min(ok), max(ok)]), round(body.intersection(ST).area, 2)


def concept_C_folded(G):
    """C: grip swings 90 deg about an x-axis hinge at (y C_AXIS_Y, z C_AXIS_Z) to the -y side."""
    return {"y": [round(C_AXIS_Y - (C_AXIS_Z - G.bounds[1]), 1), round(C_AXIS_Y - 0.0, 1)],
            "z": [round(C_AXIS_Z - (WIDTH / 2 - C_AXIS_Y), 1), round(C_AXIS_Z - (-WIDTH / 2 - C_AXIS_Y), 1)]}


def folded_clash_3d(G, mode, th=None):
    """Count vertices of other parts inside the folded grip (an extruded prism, |y| <= WIDTH/2)."""
    skip = set(arm_parts()) | {"HandleSwivel-1", "HandleStock-1"}
    hits = {}
    for n in all_parts():
        if n in skip:
            continue
        m = world(n)
        if m.bounds[1][0] < -420 or m.bounds[0][0] > -150:
            continue
        v = np.asarray(m.vertices)
        if n in ("HandleLeft-1", "HandleRight-1"):
            v = v[v[:, 2] >= -28.0]  # cheeks cut at z -28
        if mode == "A":
            c, s = math.cos(math.radians(th)), math.sin(math.radians(th))  # undo the fold (rotate +th)
            x0, z0 = v[:, 0] - A_PIVOT[0], v[:, 2] - A_PIVOT[1]
            x, z, y = A_PIVOT[0] + c * x0 - s * z0, A_PIVOT[1] + s * x0 + c * z0, v[:, 1]
        else:  # C: undo the 90 deg swing about the x axis
            dy, dz = v[:, 1] - C_AXIS_Y, v[:, 2] - C_AXIS_Z
            y, z, x = C_AXIS_Y - dz, C_AXIS_Z + dy, v[:, 0]
        inside = np.abs(y) <= WIDTH / 2
        if not inside.any():
            continue
        pts = [Point(a, b) for a, b in zip(x[inside], z[inside])]
        k = sum(G.contains(p) for p in pts)
        if k:
            hits[n] = int(k)
    return hits


# ---------------------------------------------------------------- drawing helpers
def outline(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        x, y = p.exterior.xy
        ax.plot(x, y, **kw)


def fill(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        x, y = p.exterior.xy
        ax.fill(x, y, **kw)


def dim(ax, p, q, text, off=0.0, color="k", fs=7):
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    p2, q2 = p + n * off, q + n * off
    ax.annotate("", p2, q2, arrowprops=dict(arrowstyle="<->", lw=0.7, color=color, shrinkA=0, shrinkB=0))
    if off:
        ax.plot([p[0], p2[0]], [p[1], p2[1]], lw=0.4, color=color)
        ax.plot([q[0], q2[0]], [q[1], q2[1]], lw=0.4, color=color)
    m = (p2 + q2) / 2 + n * 3
    ax.text(m[0], m[1], text, fontsize=fs, color=color, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.85))


def hand(ax, G):
    """Schematic right hand, to scale (data units): ANSUR II 95th percentile male, breadth 96 mm (4 x 24 mm
    fingers), palm about 26 mm thick. Drawn on the grip's side face; thumb on the far side dashed."""
    fw = HAND["hand_breadth_p95"] / 4.0

    def P(u, v):  # u down the grip axis from the web, v forward from the backstrap
        return tuple(W0 + AX * u + NRM * v)

    sk = dict(fc="#f3d9c4", ec="#b07050", lw=0.7, alpha=0.55)
    palm = Polygon([P(-3, 2), P(-4, -10), P(30, -24), P(95, -26), P(140, -30), P(185, -36), P(185, 4),
                    P(128, 6), P(100, 4)])
    fill(ax, palm, zorder=2, **sk)
    u0 = 3.0  # index finger at the top, on the trigger
    idx = LineString([P(u0 + fw / 2 - 2, DEPTH_N - 8), (TRIGGER_FACE[0] - 6, TRIGGER_FACE[1] - 4)]).buffer(fw / 2 - 2.5)
    fill(ax, idx, zorder=4, **sk)
    for i in range(1, 4):
        c = u0 + fw * i + fw / 2
        cap = LineString([P(c, DEPTH_N + 2), P(c + 2, 9)]).buffer(fw / 2 - 1.5)
        fill(ax, cap, zorder=4, **sk)
    thumb = LineString([P(-2, -4), P(4, 18), P(2, DEPTH_N + 10)]).buffer(11)
    outline(ax, thumb, color="#b07050", lw=0.6, ls="--", zorder=4)
    end = u0 + 4 * fw
    t = P(end + 4, DEPTH_N + 6)
    ax.text(t[0], t[1], f"95th % male hand\n(4 fingers = {4 * fw:.0f} mm,\n{CLEAR - end:.0f} mm spare)",
            fontsize=6, color="#8a4a2a", ha="left", zorder=6)
    return end


def context(ax, today=True):
    for n, c in (("HandleMiddle-1", "0.45"), ("TopHandle-1", "0.45"), ("RiserLeft-1", "0.7"),
                 ("TriggerLeft-1", "k"), ("SliderBody_OutPlateV2-1", "0.75")):
        outline(ax, side(world(n)), color=c, lw=0.7)
    outline(ax, side(world("HandleLeft-1")).intersection(box(-400, -28, -150, 60)), color="0.45", lw=0.7)
    if today:
        outline(ax, unary_union([side(world("HandleLeft-1")), side(world("HandleSwivel-1"))]).intersection(
            box(-400, -200, -150, -28)), color="0.55", lw=0.8, ls=":")
    outline(ax, arm_at(ARM_STOP_DEG), color="tab:orange", lw=0.8, ls="--")
    # sweep boundary (only the part near the grip)
    outline(ax, SWEEP.intersection(box(-400, -175, -200, 30)), color="tab:orange", lw=0.5, alpha=0.6)
    ax.text(-372, -160, "cocking arm at rear stop\n(sweeps the orange zone,\n|y| <= 16.9)", fontsize=6,
            color="tab:orange")
    ax.text(-228, -48, "trigger", fontsize=6)
    ax.text(-318, 2, "HandleMiddle", fontsize=5.5, color="0.4")
    ax.text(-372, 8, "TopHandle", fontsize=5.5, color="0.4")


def frame(ax, title):
    ax.set_aspect("equal")
    ax.set_xlim(-450, -195)
    ax.set_ylim(-178, 32)
    ax.grid(True, lw=0.3, alpha=0.5)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("x_B forward (mm)", fontsize=7)
    ax.set_ylabel("z_B up (mm)", fontsize=7)
    ax.tick_params(labelsize=6)


def common_dims(ax):
    zt = -35.0
    dim(ax, (xb(zt), zt), TRIGGER_FACE, f"reach {REACH:.0f}", off=30)
    p = W0
    q = W0 + AX * CLEAR
    dim(ax, p, q, f"clear {CLEAR:.0f}", off=-14)
    m = W0 + AX * 62
    dim(ax, m, m + NRM * DEPTH_N, f"{DEPTH_N:.0f}", off=0)
    ax.plot([W0[0], W0[0] + AX[0] * 140], [W0[1], W0[1] + AX[1] * 140], lw=0.4, color="0.3", ls="-.")
    ax.plot([W0[0], W0[0]], [W0[1], W0[1] - 140], lw=0.4, color="0.3", ls=":")
    ax.text(W0[0] - 6, W0[1] - 128, f"{RAKE:.0f} deg", fontsize=7)


def section(ax, extra=None, title="Section S-S (normal to the grip axis, mid-grip)"):
    a, b = DEPTH_N / 2, WIDTH / 2
    ax.add_patch(Ellipse((0, 0), 2 * a, 2 * b, fc="#e8d3a9", ec="k", lw=1))
    ax.axhspan(-ARM_Y, ARM_Y, color="tab:orange", alpha=0.08)
    ax.axhline(ARM_Y, color="tab:orange", lw=0.6, ls="--")
    ax.axhline(-ARM_Y, color="tab:orange", lw=0.6, ls="--")
    ax.text(-40, ARM_Y + 1, f"arm band |y| <= {ARM_Y:.1f}", fontsize=6, color="tab:orange")
    dim(ax, (-a, -b - 7), (a, -b - 7), f"{DEPTH_N:.0f} (fore-aft)")
    dim(ax, (a + 7, -b), (a + 7, b), f"{WIDTH:.0f}")
    ax.text(0, 0, f"maple, grain along the axis\nperimeter {ellipse_perimeter(a, b):.0f} mm", fontsize=6,
            ha="center", va="center")
    ax.text(-a - 2, 0, "back", fontsize=6, ha="right", va="center")
    ax.text(a + 2, 2, "front", fontsize=6, ha="left")
    if extra:
        extra(ax)
    ax.set_aspect("equal")
    ax.set_xlim(-45, 45)
    ax.set_ylim(-35, 35)
    ax.set_title(title, fontsize=8)
    ax.set_xlabel("along x (mm)", fontsize=7)
    ax.set_ylabel("y (mm)", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.grid(True, lw=0.3, alpha=0.5)


def infobox(fig, text, x=0.70):
    fig.text(x, 0.04, text, fontsize=7, va="bottom", family="monospace",
             bbox=dict(fc="#f7f7f7", ec="0.6", boxstyle="round,pad=0.4"))


# ---------------------------------------------------------------- main
def main():
    today = measure_today()
    G = grip_body()
    ST = static_band()
    vol_grip = G.area * WIDTH * FILL
    m_grip = vol_grip * MAPLE
    mean_perim = ellipse_perimeter(DEPTH_N / 2, WIDTH / 2)

    # A: rear fold
    bodyA, resA, overlapA = concept_A(G, ST)
    thA, foldA, pathA, winA = resA
    mA = bodyA.area * WIDTH * FILL * MAPLE
    hitsA = folded_clash_3d(bodyA, "A", thA)
    # latch load: 100 N rearward at mid-grip, about the pivot
    mid = W0 + AX * 60 + NRM * DEPTH_N / 2
    M_A = F_DESIGN * abs(A_PIVOT[1] - mid[1])
    F_latchA = M_A / math.hypot(FRONT_PIN[0] - A_PIVOT[0], FRONT_PIN[1] - A_PIVOT[1])
    # B: hook + front ball-lock pin
    M_B = F_DESIGN * abs(B_HOOK[1] - mid[1])
    F_pinB = M_B / math.hypot(FRONT_PIN[0] - B_HOOK[0], FRONT_PIN[1] - B_HOOK[1])
    # C: side fold, roll moment carried by a plunger on the +y side
    M_C = F_DESIGN * abs(C_AXIS_Z - mid[1])
    F_latchC = M_C / math.hypot(WIDTH / 2 + 3 - C_AXIS_Y, 6)
    GC = G.intersection(box(-400, -200, -150, C_AXIS_Z))  # C: the whole grip sits below its hinge axis
    foldC = concept_C_folded(GC)
    hitsC = folded_clash_3d(GC, "C")
    c_clear_arm = round(-(C_AXIS_Y + 4.0) - ARM_Y, 1)  # Ø8 knuckles, inner face y -19

    nums = {
        "provenance": "geometry measured on data/cad_exports/2026-12-07_p2 (CAD); hand data sourced (ANSUR II); "
                      "loads, densities, section fill and reach target assumed",
        "hand_data": HAND, "targets": TARGET, "today": today,
        "arm": {"pivot_B": ARM_PIVOT, "half_band_y_mm": round(ARM_Y, 1), "rear_stop_deg": ARM_STOP_DEG,
                "sweep_min_x_at_z": {str(z): round(SWEEP.intersection(LineString([(-450, z), (-100, z)])).bounds[0], 1)
                                     for z in (-24, -30, -35, -40, -50)},
                "grip_area_in_sweep_frac": round(G.intersection(SWEEP).area / G.area, 3)},
        "common_grip": {"rake_deg": RAKE, "reach_mm": REACH, "clear_length_mm": CLEAR, "depth_mm": DEPTH_N,
                        "width_mm": WIDTH, "perimeter_mm": round(mean_perim, 1),
                        "z_range": [round(G.bounds[1], 1), round(G.bounds[3], 1)],
                        "x_range": [round(G.bounds[0], 1), round(G.bounds[2], 1)],
                        "mass_g_maple": round(m_grip, 1), "mass_g_if_6061": round(vol_grip * AL, 1)},
        "A": {"pivot_B": A_PIVOT, "pivot_to_sweep_mm": round(Point(A_PIVOT).distance(SWEEP), 1),
              "fold_deg": thA, "fold_window_deg": winA, "in_place_overlap_mm2": overlapA, "folded_to_sweep_mm": round(foldA.distance(SWEEP), 1),
              "folded_to_static_mm": round(foldA.distance(ST), 1),
              "folded_bounds_xz": [round(b, 1) for b in foldA.bounds],
              "ear_behind_backstrap_mm": round(xb(-28.5) - (A_PIVOT[0] - 10), 1), "fold_path_clear": pathA,
              "folded_3d_vertex_hits": hitsA, "mass_g_grip_maple": round(mA, 1), "hardware_g": 30,
              "latch_load_N": round(F_latchA, 1), "latch_bearing_MPa_6x8": round(F_latchA / (6 * 8), 2),
              "latch_bearing_margin": round(C_PERP_MAPLE / (F_latchA / (6 * 8)), 1)},
        "B": {"hook_pin_B": B_HOOK, "hook_pin_to_sweep_mm": round(Point(B_HOOK).distance(SWEEP) - 3.0, 1),
              "front_pin_B": FRONT_PIN, "mass_g_grip_maple": None, "hardware_g": 20,
              "front_pin_load_N": round(F_pinB, 1), "front_pin_bearing_MPa": round(F_pinB / (5 * 37), 2)},
        "C": {"hinge_axis": {"y": C_AXIS_Y, "z": C_AXIS_Z, "x": [-300, -255]}, "folded_box": foldC,
              "knuckle_clearance_to_arm_band_mm": c_clear_arm, "folded_3d_vertex_hits": hitsC,
              "mass_g_grip_maple": round(GC.area * WIDTH * FILL * MAPLE + 4.0, 1), "hardware_g": 35,
              "latch_load_N": round(F_latchC, 1), "latch_bearing_MPa_8x8": round(F_latchC / (8 * 8), 2),
              "latch_bearing_margin": round(C_PERP_MAPLE / (F_latchC / (8 * 8)), 1)},
        "design_load_N": F_DESIGN,
    }
    (OUT / "rear_handle_numbers.json").write_text(json.dumps(nums, indent=1), encoding="utf-8", newline="\n")

    hand_note = "hand: ANSUR II 95th % male, to scale (schematic)"
    # ---- A
    fig = plt.figure(figsize=(13, 7.2))
    ax = fig.add_axes([0.04, 0.08, 0.58, 0.84])
    ax2 = fig.add_axes([0.68, 0.42, 0.29, 0.5])
    context(ax)
    fill(ax, bodyA, fc="#e8d3a9", ec="k", lw=1.0, zorder=3)
    hand(ax, G)
    outline(ax, foldA, color="saddlebrown", lw=0.9, ls="--")
    ax.text(foldA.centroid.x - 20, foldA.centroid.y, f"folded {thA} deg\nrearward\n(for cocking)", fontsize=6,
            color="saddlebrown")
    ax.plot(*A_PIVOT, "o", ms=6, mfc="w", mec="r", zorder=5)
    ax.text(A_PIVOT[0] - 34, A_PIVOT[1] - 12, "pivot Ø6 steel pin\nin new cheek ears\n(-332, -34)", fontsize=6,
            color="r")
    ax.plot(*FRONT_PIN, "s", ms=5, mfc="w", mec="b", zorder=5)
    ax.text(FRONT_PIN[0] + 4, FRONT_PIN[1] - 7, "latch: twist-lock\nindex plunger Ø6\n(left cheek tab)",
            fontsize=6, color="b")
    common_dims(ax)
    frame(ax, "Concept A: rear-folding grip with a beavertail pivot (side view, frame B)")
    section(ax2)
    infobox(fig, f"A  rear-folding grip\n"
                 f"grip (maple)    {mA:5.0f} g\nhardware        {30:5.0f} g\n"
                 f"pivot to sweep  {nums['A']['pivot_to_sweep_mm']:5.1f} mm\n"
                 f"folded to arm   {nums['A']['folded_to_sweep_mm']:5.1f} mm\n"
                 f"latch load      {F_latchA:5.0f} N\n(100 N rearward at mid-grip)\n"
                 f"replaces swivel 95.7 g + lower\ncheeks 149.7 g (6061)\n{hand_note}")
    fig.savefig(OUT / "rear_handle_concept_A.png", dpi=130)
    plt.close(fig)

    # ---- B
    fig = plt.figure(figsize=(13, 7.2))
    ax = fig.add_axes([0.04, 0.08, 0.58, 0.84])
    ax2 = fig.add_axes([0.68, 0.42, 0.29, 0.5])
    context(ax)
    hook = Polygon([(xb(-28.5) + 2, -28.5), (B_HOOK[0] - 8, -28.5), (B_HOOK[0] - 8, -38), (B_HOOK[0] - 3, -42),
                    (xb(-46), -46)])
    notch = unary_union([Point(B_HOOK).buffer(3.1), box(B_HOOK[0] - 3.1, B_HOOK[1], B_HOOK[0] + 3.1, -20)])
    bodyB = unary_union([G, hook]).buffer(1.5).buffer(-1.5).difference(notch).intersection(box(-400, -200, -150, -28.5))
    nums["B"]["mass_g_grip_maple"] = round(bodyB.area * WIDTH * FILL * MAPLE, 1)
    fill(ax, bodyB, fc="#e8d3a9", ec="k", lw=1.0, zorder=3)
    hand(ax, G)
    ax.plot(*B_HOOK, "o", ms=6, mfc="w", mec="r", zorder=5)
    ax.text(B_HOOK[0] - 60, B_HOOK[1] - 4, "fixed Ø6 hook pin\n(-300, -30), stays;\n"
            f"{nums['B']['hook_pin_to_sweep_mm']:.1f} mm from the arm", fontsize=6, color="r")
    ax.plot(*FRONT_PIN, "s", ms=5, mfc="w", mec="b", zorder=5)
    ax.text(FRONT_PIN[0] + 4, FRONT_PIN[1] - 7, "Ø5 ball-lock pin\nthrough both cheek\ntabs (tethered)",
            fontsize=6, color="b")
    ax.annotate("off: pull the front pin,\npull the grip down\noff the hook pin", (xb(-110) - 5, -110), (-385, -95), fontsize=6,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    common_dims(ax)
    frame(ax, "Concept B: hook-on removable grip (side view, frame B)")
    section(ax2)
    infobox(fig, f"B  hook-on removable grip\n"
                 f"grip (maple)    {nums['B']['mass_g_grip_maple']:5.0f} g\nhardware        {20:5.0f} g\n"
                 f"front pin load  {F_pinB:5.0f} N\n(100 N rearward at mid-grip)\n"
                 f"no hinge, no fold arc;\ngrip off the bow to cock\n"
                 f"replaces swivel 95.7 g + lower\ncheeks 149.7 g (6061)\n{hand_note}")
    fig.savefig(OUT / "rear_handle_concept_B.png", dpi=130)
    plt.close(fig)

    # ---- C
    fig = plt.figure(figsize=(13, 7.2))
    ax = fig.add_axes([0.04, 0.08, 0.54, 0.84])
    ax2 = fig.add_axes([0.62, 0.42, 0.36, 0.5])
    context(ax)
    fill(ax, GC, fc="#e8d3a9", ec="k", lw=1.0, zorder=3)
    hand(ax, G)
    ax.plot([-300, -255], [C_AXIS_Z, C_AXIS_Z], color="r", lw=3, solid_capstyle="butt", zorder=5)
    ax.text(-300, C_AXIS_Z + 3, "hinge axis along x (right side, y -23)", fontsize=6, color="r")
    ax.plot(*FRONT_PIN, "s", ms=5, mfc="w", mec="b", zorder=5)
    ax.text(FRONT_PIN[0] + 4, FRONT_PIN[1] - 7, "latch: twist-lock\nplunger Ø8\n(left cheek tab)", fontsize=6,
            color="b")
    common_dims(ax)
    frame(ax, "Concept C: side-folding grip (side view, frame B)")

    # front view (looking rearward, y to the right... drawn as y horizontal, z up)
    ax2.axvspan(-ARM_Y, ARM_Y, color="tab:orange", alpha=0.08)
    ax2.axvline(-ARM_Y, color="tab:orange", lw=0.6, ls="--")
    ax2.axvline(ARM_Y, color="tab:orange", lw=0.6, ls="--")
    ax2.text(-ARM_Y + 1, 10, "arm band", fontsize=6, color="tab:orange")
    ax2.add_patch(FancyBboxPatch((-WIDTH / 2, G.bounds[1]), WIDTH, C_AXIS_Z - G.bounds[1], boxstyle="round,pad=0,rounding_size=12",
                                 fc="#e8d3a9", ec="k", lw=1))
    fy, fz = foldC["y"], foldC["z"]
    ax2.add_patch(FancyBboxPatch((fy[0], fz[0]), fy[1] - fy[0], fz[1] - fz[0], boxstyle="round,pad=0,rounding_size=12",
                                 fc="none", ec="saddlebrown", lw=0.9, ls="--"))
    ax2.text(fy[0] + 4, fz[0] - 9, "folded 90 deg to the right side", fontsize=6, color="saddlebrown")
    ax2.add_patch(plt.Circle((C_AXIS_Y, C_AXIS_Z), 4, fc="w", ec="r", lw=1))
    ax2.add_patch(plt.Rectangle((-23.6, C_AXIS_Z), 13.0, 50, fc="0.85", ec="0.4", lw=0.6))
    ax2.add_patch(plt.Rectangle((10.5, C_AXIS_Z), 13.0, 50, fc="0.85", ec="0.4", lw=0.6))
    ax2.text(-23, C_AXIS_Z + 30, "Handle\nRight", fontsize=5.5)
    ax2.text(11, C_AXIS_Z + 30, "Handle\nLeft", fontsize=5.5)
    ax2.plot([WIDTH / 2 + 2, 24], [-36, -36], color="b", lw=2)
    ax2.text(25, -38, "plunger", fontsize=6, color="b")
    dim(ax2, (-WIDTH / 2, -100), (WIDTH / 2, -100), f"{WIDTH:.0f}")
    ax2.set_aspect("equal")
    ax2.set_xlim(-160, 45)
    ax2.set_ylim(-160, 30)
    ax2.set_title("Front view (seen from the front: +y_B, the bow's left side, on the right)", fontsize=8)
    ax2.set_xlabel("y_B (mm)", fontsize=7)
    ax2.set_ylabel("z_B (mm)", fontsize=7)
    ax2.tick_params(labelsize=6)
    ax2.grid(True, lw=0.3, alpha=0.5)
    ax3 = fig.add_axes([0.60, 0.06, 0.18, 0.3])
    section(ax3, title="Section S-S")
    infobox(fig, f"C  side-folding grip\n"
                 f"grip (maple)    {m_grip + 4:5.0f} g\nhardware        {35:5.0f} g\n"
                 f"knuckles to arm {c_clear_arm:5.1f} mm\n"
                 f"latch load      {F_latchC:5.0f} N\n(100 N sideways at mid-grip)\n"
                 f"folded = side handle\nto hold the bow while cocking\n{hand_note}", x=0.80)
    fig.savefig(OUT / "rear_handle_concept_C.png", dpi=130)
    plt.close(fig)
    (OUT / "rear_handle_numbers.json").write_text(json.dumps(nums, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: nums[k] for k in ("today", "common_grip", "A", "B", "C", "arm")}, indent=1))


if __name__ == "__main__":
    main()
