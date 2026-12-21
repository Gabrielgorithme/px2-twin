"""TWIN-12: hand stress rows for the loaded parts nobody sized (AS-SIZE method).

Parts: midarm (PlateMidarmV2 pair), lever crank (PlateArm pair, crank pin, pivot pin), slotted body plates (slot
flanks, lever pivot bores), trigger pivot pins. Closed-form rows: stress = k * |load| ** n with n = 1. Every dimension
is read from a CAD snapshot under data/cad_snapshots by file and key (``snap``); scans of the CAD outlines (midarm and
lever sections) are recomputed here from the snapshot's own outline data. Allowables: AS-SIZE's material table
(docs/as_size/hand_checks.py SY: 6061-T6 276, CAD alloy steel 620.4, ISO 8734 dowel 1300, shear
0.577 Sy) and the handoffs named per row. Loads: the twin's picked build (px2_twin.twin.build.run_build('p2_pick'),
carriage_statics and latch_contact, E 35, simulated) for the cases table only; k does not depend on them except the
lever pivot reaction ratio (from carriage_statics, stated per row).

    python docs/twin/hand_rows.py   -> docs/twin/hand_rows.json
    python docs/twin/hand_rows.py --recorded   (E37-SWITCH: recompute the cases from the recorded E 35 loads, no build)

Frame B, mm, N, MPa. Nothing here is measured or validated. Results, not redesign: a utilisation above 1 is reported.
"""
from __future__ import annotations

import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
SNAP = ROOT / "data" / "cad_snapshots"
OUT = HERE / "hand_rows.json"
EFFORT = ROOT / "px2_twin" / "effort" / "rows_hand.json"
sys.path.insert(0, str(ROOT))
from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402

TZE = "2026-11-30_trigger_zone_envelope.json"
CAD03 = "2026-12-01_CAD-03_edits.json"
CADC = "2026-12-03_CAD-C_carriage_pin.json"
ASB = "2026-12-01_asbuilt.json"
ASB2 = "2026-12-01_asbuilt_2.json"
DOW = "2026-12-02_dowels_fits.json"
CADD1 = "2026-12-03_CAD-D1_nut.json"
CADD2 = "2026-12-03_CAD-D2_sear.json"
CADD3 = "2026-12-03_CAD-D3_trigger.json"
CADD4 = "2026-12-03_CAD-D4_plates.json"
TRIGHW = "docs/trigger_hw/trig_hw.json"


def _sy() -> dict:
    sys.path.insert(0, str(ROOT / "docs" / "as_size"))
    try:
        import hand_checks  # noqa: PLC0415  (AS-SIZE's material table, not typed twice)
        # 7075-T6: the build's one value (px2_twin/core/allowables.py, Gabriel 12-21), not AS-SIZE's typical 503
        return {**hand_checks.SY, "7075-T6": SY_7075_MPA}
    finally:
        sys.path.remove(str(ROOT / "docs" / "as_size"))


SY = _sy()
SHEAR = 0.577  # von Mises shear yield fraction, AS-SIZE convention (hand_checks.py)
COS_PEAK = 4.0 / math.pi  # cosine bearing distribution peak / mean, AS-SIZE convention


@lru_cache(maxsize=None)
def _snap(name: str) -> dict:
    return json.loads((SNAP / name).read_text(encoding="utf-8"))


def snap(name: str, *path):
    """Value at ``path`` in snapshot ``name``, with its citation."""
    v = _snap(name)
    for p in path:
        v = v[p]
    return v, {"file": f"data/cad_snapshots/{name}", "key": list(path)}


def at(src: dict, *idx) -> dict:
    """The same source, one level deeper (an index into a list value)."""
    return {"file": src["file"], "key": list(src["key"]) + list(idx)}


def inp(name, value, unit, src, label="from CAD", note="", expr=None, srcs=None):
    """One input. A value read at one key: ``src``. A value derived from several keys: ``expr`` in the variables
    a, b, c, ... bound to ``srcs`` in order (re-evaluated by the effort test)."""
    d = {"name": name, "value": value, "unit": unit, "label": label}
    d.update(src)
    if expr is not None:
        d["derived"] = {"expr": expr, "from": srcs}
    if note:
        d["note"] = note
    return d


# ---------------------------------------------------------------------------------------------------------------
# Outline geometry (trigger_zone_envelope side faces: line / arc / circle / polyline loops in (x_B, z_B))
# ---------------------------------------------------------------------------------------------------------------
def _arc_pts(s, tol=0.01):
    c = np.array(s["c"]); r = float(s["r"])
    a0 = math.atan2(s["p0"][1] - c[1], s["p0"][0] - c[0])
    a1 = math.atan2(s["p1"][1] - c[1], s["p1"][0] - c[0])
    if s["ccw"]:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    n = max(4, int(abs(a1 - a0) / (2 * math.acos(max(-1.0, 1 - tol / r))) + 1))
    a = np.linspace(a0, a1, n + 1)
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in a]


def loop_polygon(loop) -> Polygon:
    pts = []
    for s in loop["segments"]:
        t = s.get("type")
        if t == "circle":
            return Point(s["c"]).buffer(float(s["r"]), quad_segs=64)
        if t == "line":
            seg = [tuple(s["p0"]), tuple(s["p1"])]
        elif t == "arc":
            seg = _arc_pts(s)
        else:
            seg = [tuple(q) for q in s["pts"]]
        if pts and np.hypot(pts[-1][0] - seg[0][0], pts[-1][1] - seg[0][1]) > 1e-3:
            seg = seg[::-1] if np.hypot(pts[-1][0] - seg[-1][0], pts[-1][1] - seg[-1][1]) < 1e-3 else seg
        pts.extend(seg if not pts else seg[1:])
    return Polygon(pts).buffer(0)


def face_polygon(face) -> Polygon:
    outer = [loop_polygon(L) for L in face["loops"] if L.get("outer")]
    holes = [loop_polygon(L) for L in face["loops"] if not L.get("outer")]
    return unary_union(outer).difference(unary_union(holes)) if holes else unary_union(outer)


def through_holes(part) -> Polygon:
    """Every circular hole loop of the part's side faces (through holes: pins, tilt pins)."""
    holes = []
    for f in part["side_faces_B"]:
        for L in f["loops"]:
            if not L.get("outer") and len(L["segments"]) == 1 and L["segments"][0].get("type") == "circle":
                holes.append(loop_polygon(L))
    return unary_union(holes)


def section(layers, origin, u, s, half=80.0):
    """Layered section on the cut normal to u at station s: area, centroid offset t (along n = u rotated +90 deg),
    I about the centroid, extreme fibre c. layers: [(polygon, thickness_y)]."""
    n = np.array([-u[1], u[0]])
    p = np.asarray(origin) + s * np.asarray(u)
    line = LineString([tuple(p - half * n), tuple(p + half * n)])
    segs = []
    for poly, t in layers:
        g = poly.intersection(line)
        geoms = getattr(g, "geoms", [g])
        for gg in geoms:
            if gg.is_empty or gg.geom_type != "LineString":
                continue
            a, b = [float(np.dot(np.array(q) - p, n)) for q in (gg.coords[0], gg.coords[-1])]
            lo, hi = min(a, b), max(a, b)
            if hi - lo > 1e-6:
                segs.append((lo, hi, t))
    if not segs:
        return None
    A = sum((hi - lo) * t for lo, hi, t in segs)
    tc = sum((hi - lo) * t * 0.5 * (lo + hi) for lo, hi, t in segs) / A
    I = sum(t * ((hi - lo) ** 3 / 12 + (hi - lo) * (0.5 * (lo + hi) - tc) ** 2) for lo, hi, t in segs)
    c = max(max(abs(lo - tc), abs(hi - tc)) for lo, hi, t in segs)
    return dict(A=A, t_c=tc, I=I, c=c, segs=segs)


# ---------------------------------------------------------------------------------------------------------------
# Midarm: two-force member, straight-beam section scan of each plate (eccentric axial load, the link is curved)
# ---------------------------------------------------------------------------------------------------------------
def midarm_geometry() -> dict:
    tze = _snap(TZE)
    r_eye_new, src_eye = snap(CADC, "midarm", "eye")  # text, cited only
    out = {"plates": {}}
    for k, part in enumerate(tze["midarm_plates"]):
        crank = next(h for h in part["pin_holes"] if h["which"] == "crank pin")["centre_B_xz"]
        rear = next(h for h in part["pin_holes"] if h["which"].startswith("slider"))["centre_B_xz"]
        L = float(np.hypot(rear[0] - crank[0], rear[1] - crank[1]))
        u = ((rear[0] - crank[0]) / L, (rear[1] - crank[1]) / L)
        holes = through_holes(part)
        layers = []
        for sl in part["y_slabs"]:
            for sec in sl["section_B"]:
                poly = Polygon(sec["exterior"]).buffer(0).difference(holes)
                layers.append((poly, sl["y1"] - sl["y0"]))
        out["plates"][part["name"]] = dict(crank=crank, rear=rear, L=L, u=u, layers=layers,
                                           key=["midarm_plates", k, "y_slabs"])
    return out


def midarm_scan(step=0.05) -> dict:
    """Max over stations of 1/A + |e| c / I (per N carried by one plate). Stations from the crank eye radius R3.5
    (CAD-03, unchanged) to the CAD-C rear eye radius R4.75 measured from each pin centre: the 11-30 outline differs
    from today's only inside the CAD-C eye disc (union with R4.75, bore 3.1 -> 5.1)."""
    g = midarm_geometry()
    r_crank_eye = 3.5  # checked below against CAD-03 key
    sk = snap(CAD03, "midarm_smallest_section", "crank_pin_eye", "sketch")[0]
    assert "R3.5" in sk
    r_rear_eye = 4.75
    assert "R4.75" in snap(CADC, "midarm", "eye")[0]
    res = {}
    for name, p in g["plates"].items():
        best = None
        amin = None
        for s in np.arange(r_crank_eye, p["L"] - r_rear_eye + 1e-9, step):
            sec = section(p["layers"], p["crank"], p["u"], float(s))
            if sec is None:
                continue
            f = 1.0 / sec["A"] + abs(sec["t_c"]) * sec["c"] / sec["I"]
            if best is None or f > best["f"]:
                best = dict(f=f, s=float(s), A=sec["A"], e=sec["t_c"], I=sec["I"], c=sec["c"])
            if amin is None or sec["A"] < amin["A"]:
                amin = dict(A=sec["A"], s=float(s), f=f)
        res[name] = dict(worst=best, least_area=amin, L=p["L"], key=p["key"])
    return res


# ---------------------------------------------------------------------------------------------------------------
# Lever (PlateArm pair): in-plane bending of the arm, section scan normal to the pivot -> grip line
# ---------------------------------------------------------------------------------------------------------------
def lever_geometry() -> dict:
    tze = _snap(TZE)
    part = tze["lever_plates_bonus"]["parts"][0]  # PlateArm-1 (PlateArm_ M-1 is its mirror, same outline)
    faces = {(f["level_mm"], round(f["area_mm2"], 1)): (i, f) for i, f in enumerate(part["side_faces_B"])}
    i_thick, f_thick = next(v for k, v in faces.items() if k[0] == 7.5)
    i_outer, f_outer = next(v for k, v in faces.items() if k[0] == 14.5)
    thick_poly = face_polygon(f_thick)
    outer_poly = face_polygon(f_outer)
    t_thick = f_outer["level_mm"] - f_thick["level_mm"]  # 7.5 .. 14.5
    web_levels = sorted({f["level_mm"] for f in part["side_faces_B"]} & {12.6})
    t_web = f_outer["level_mm"] - web_levels[0]  # 12.6 .. 14.5
    layers = [(thick_poly, t_thick), (outer_poly.difference(thick_poly), t_web)]
    P = tze["linkage"]["lever_pivot_P_B"]
    G = _snap(ASB)["lever_grip"]["proposed_grip_point_B"]
    Rg = float(np.hypot(G[0] - P[0], G[1] - P[1]))
    u = ((G[0] - P[0]) / Rg, (G[1] - P[1]) / Rg)
    Cp = tze["linkage"]["validation_vs_saved_assembly"]["cad_crank_pin_B_PlateArm_bore"]
    s_c = float((Cp[0] - P[0]) * u[0] + (Cp[1] - P[1]) * u[1])
    d_perp = float(-(Cp[0] - P[0]) * u[1] + (Cp[1] - P[1]) * u[0])
    # the per-slab outlines (exact, clipped to x <= -165) check the two-layer face model where both exist
    slabs = [(Polygon(sec["exterior"]).buffer(0), sl["y1"] - sl["y0"]) for sl in part["y_slabs"]
             for sec in sl["section_B_clipped"]]
    return dict(part=part, layers=layers, slabs=slabs, P=P, G=G, Rg=Rg, u=u, Cp=Cp, s_c=s_c, d_perp=d_perp,
                t_thick=t_thick, t_web=t_web, i_thick=i_thick, i_outer=i_outer,
                x_thick_start=float(thick_poly.bounds[0]))


def lever_scan(step=0.1) -> dict:
    g = lever_geometry()
    P, u, Rg, s_c = g["P"], g["u"], g["Rg"], g["s_c"]
    s0 = (g["x_thick_start"] + 1.0 - P[0]) / u[0]  # where the 7.0 thick band starts (face model valid)
    s1 = Rg - 8.0  # the grip end: ArmSpacer screw holes, moment -> 0
    best, amin_in = None, None
    for s in np.arange(s0, s1, step):
        sec = section(g["layers"], P, u, float(s))
        if sec is None:
            continue
        m = (Rg - s) if s >= s_c else s * (Rg / s_c - 1.0)  # moment per N of hand force (normal to P->G)
        f = m * sec["c"] / sec["I"]
        if best is None or f > best["f"]:
            best = dict(f=f, s=float(s), m=m, A=sec["A"], I=sec["I"], c=sec["c"])
        if s < s_c and (amin_in is None or sec["A"] < amin_in["A"]):
            amin_in = dict(A=sec["A"], s=float(s))
    # face model vs exact slabs where both exist (x_B -188 .. -166)
    checks = []
    for s in np.arange(s0 + 1.0, (-166.0 - P[0]) / u[0], 4.0):
        a = section(g["layers"], P, u, float(s))
        b = section(g["slabs"], P, u, float(s))
        if a and b:
            checks.append(dict(s=round(float(s), 2), I_faces=round(a["I"], 1), I_slabs=round(b["I"], 1),
                               A_faces=round(a["A"], 2), A_slabs=round(b["A"], 2)))
    return dict(worst=best, least_area_inboard=amin_in, s0=float(s0), s1=float(s1), checks=checks, geom=g)


# ---------------------------------------------------------------------------------------------------------------
# Loads (simulated, picked build) for the cases table and the lever pivot reaction ratio
# ---------------------------------------------------------------------------------------------------------------
def build_loads() -> dict:
    sys.path.insert(0, str(ROOT))
    from px2_twin.twin.build import run_build  # noqa: PLC0415

    r = run_build("p2_pick")
    cs = r.sims["carriage_statics"]
    cs = cs if isinstance(cs, dict) else cs.model_dump()
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump()
    pts = cs["hook_points"] + cs["overtravel_points"]
    full = cs["hook_points"][-1]
    rear = cs["rear_stop"]
    hp = max(cs["hook_points"], key=lambda p: p["hand_N"])

    def lp(p):
        return dict(midarm_N=p["C_N"], hand_N=p["hand_N"], slot_front_N=abs(p["N1_N"]), slot_rear_N=abs(p["N2_N"]),
                    draw_mm=p["draw_mm"])

    return dict(
        K_uneven=float(r.design.plates_sliders.K_uneven),
        source="px2_twin.twin.build.run_build('p2_pick') (TWIN-1B), carriage_statics hook_points + overtravel_points "
               "(string on the hooks, E 35) and latch_contact; simulated",
        cases={
            "full_draw_hooks_E35": lp(full),
            "rear_stop_E35": lp(rear),
            "hand_peak_hooks_E35": lp(hp),
            "latched_build_E35": dict(nut_string_N=lc["F_string_N"], N_ns_N=lc["latched_N_ns_N"],
                                      N_st_N=lc["latched_N_st_N"]),
        },
        points=[dict(C=p["C_N"], hand=p["hand_N"], J=p["lever_joint_B"], u=p["u_coupler"],
                     lever_deg=p["lever_angle_deg"]) for p in pts],
    )


def _cross(a, b) -> float:
    return float(a[0] * b[1] - a[1] * b[0])


def pivot_ratio(points, g) -> dict:
    """|R_pivot| / C over the cocking stroke on the hooks, from carriage_statics' own forces: midarm C along
    u_coupler at the crank pin J, hand normal to the pivot -> grip line (grip turned with the crank), R = -(C + H)."""
    P = np.array(g["P"]); Cp0 = np.array(g["Cp"]); G0 = np.array(g["G"])
    a_g = math.atan2(*(G0 - P)[::-1]) - math.atan2(*(Cp0 - P)[::-1])  # grip angle - crank angle (rigid lever)
    Cmax = max(p["C"] for p in points)
    best = None
    for p in points:
        if p["C"] < 0.2 * Cmax:
            continue
        J = np.array(p["J"]); Cv = p["C"] * np.array(p["u"])
        a = math.atan2(*(J - P)[::-1]) + a_g
        rg = np.array([math.cos(a), math.sin(a)])
        h = np.array([-rg[1], rg[0]])
        mC = _cross(J - P, Cv)
        H = -math.copysign(p["hand"], mC) * h  # hand moment opposes the midarm moment
        if abs(_cross(g["Rg"] * rg, H) + mC) > 0.02 * abs(mC) + 1.0:
            raise ValueError("hand moment does not balance the midarm moment: grip radius or angle mismatch")
        R = -(Cv + H)
        rho = float(np.linalg.norm(R) / p["C"])
        if best is None or rho > best["rho"]:
            best = dict(rho=rho, C=p["C"], hand=p["hand"], R=float(np.linalg.norm(R)), lever_deg=p["lever_deg"])
    return best


# ---------------------------------------------------------------------------------------------------------------
# Rows
# ---------------------------------------------------------------------------------------------------------------
DOWEL_LOCK = ("run2/DESIGN_LOCK.md section 4, dowel pins (coordinator 12-04 06:45, from TWIN-12): every Ø3 dowel in "
              "the lever, midarm and carriage is a hardened ISO 8734 dowel (m6, through-hardened, Rm about 1300 MPa); "
              "the twin's allowables use it")

def rows(K_uneven: float, rho: dict) -> tuple[list[dict], dict]:
    """Every row and the geometry it read. K_uneven and rho (lever pivot reaction ratio) are the two sim-side inputs
    k depends on (stored in hand_rows.json, so k can be re-derived without running the build)."""
    R = []
    geo = {}
    s7075, salloy, sdowel = SY["7075-T6"], SY["alloy steel (CAD library)"], SY["dowel ISO 8734 (hardened)"]

    # ---------------- midarm (7075-T6), load midarm_N = C shared by the two plates
    tze = _snap(TZE)
    mp = tze["midarm_plates"][0]
    y_lo, s_ylo = snap(TZE, "midarm_plates", 0, "side_faces_B", 0, "level_mm")
    y_thin, s_ythin = snap(TZE, "midarm_plates", 0, "side_faces_B", 4, "level_mm")
    y_hi, s_yhi = snap(TZE, "midarm_plates", 0, "side_faces_B", 3, "level_mm")
    assert mp["side_faces_B"][0]["normal_sign"] == -1 and mp["side_faces_B"][4]["normal_sign"] == 1
    t_thin, t_full = y_thin - y_lo, y_hi - y_lo
    n_pl = 2
    split = inp("plates sharing C", n_pl, "-", {"file": f"data/cad_snapshots/{TZE}", "key": ["midarm_plates"]},
                label="assumed", note="equal split: both plates carry the same pin line, sections equal within 0.01 mm2 "
                                      "(CAD-03 midarm_smallest_section.both_plates)")
    scan = midarm_scan()
    geo["midarm_scan"] = {k: dict(worst={kk: round(vv, 4) for kk, vv in v["worst"].items()},
                                  least_area={kk: round(vv, 4) for kk, vv in v["least_area"].items()},
                                  pin_line_mm=round(v["L"], 4)) for k, v in scan.items()}
    wname = max(scan, key=lambda k: scan[k]["worst"]["f"])
    w = scan[wname]["worst"]
    R.append(dict(
        id="midarm_shank", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm plate shank: axial + bending from the curved outline (load on the pin line, centroid offset e), "
              "worst station of a 0.05 mm scan, straight-beam theory",
        formula="sigma = C / n * max_s (1/A + |e| c / I)", load="midarm_N", n=1.0,
        k=(1.0 / n_pl) * w["f"],
        inputs=[split,
                inp("max_s (1/A + |e| c / I)", round(w["f"], 6), "1/mm2",
                    {"file": f"data/cad_snapshots/{TZE}", "key": scan[wname]["key"]},
                    label="from CAD (scan)",
                    note=f"plate {wname}, station {w['s']:.2f} mm from the crank pin along the pin line: A {w['A']:.2f} mm2, "
                         f"e {w['e']:.3f} mm, I {w['I']:.1f} mm4, c {w['c']:.3f} mm; y-slab outlines minus every through "
                         "hole of the side faces; stations R3.5 (crank eye, CAD-03) to L - 4.75 (rear eye, CAD-C)")],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa (px2_twin/core/allowables.py, assumed)", material="7075-T6",
        tag="hand (assumed model) on simulated loads",
        note="Curvature of the link (curved-beam inner-fibre factor) not included; the lobe sections are deep, the "
             "correction is small at e/depth < 1 (assumed)."))

    d_rear, s_drear = snap(CADC, "plateslider_v3", "rear_bore_D2_mm", 1)
    w_rear, s_wrear = snap(CADC, "midarm", "wall_at_rear_bore_mm")
    lig_old, s_ligold = snap(CAD03, "midarm_smallest_section", "rear_pin_eye", "ligaments_across_mm")
    b_old, s_bold = snap(CADC, "midarm", "rear_bore_D3_mm")
    far_lig = lig_old[1] + b_old[0] / 2 - b_old[1] / 2
    R.append(dict(
        id="midarm_rear_eye_bearing", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm rear eye (thin zone 2.5): Ø5 pin bearing, cos peak", formula="sigma = C / n * (4/pi) / (d t)",
        load="midarm_N", n=1.0, k=(1.0 / n_pl) * COS_PEAK / (d_rear * t_thin),
        inputs=[split, inp("d pin", d_rear, "mm", s_drear, note="5x33 dowel in line-to-line Ø5.0 carriage plate bores (CAD-C)"),
                inp("t thin zone", t_thin, "mm", s_ythin, expr="a - b", srcs=[s_ythin, s_ylo])],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))
    a_net = (w_rear + far_lig) * t_thin
    R.append(dict(
        id="midarm_rear_eye_net", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm rear eye: net section across the Ø5.1 bore, mean (ductile net-section yield)",
        formula="sigma = C / n / ((w_near + w_far) t)", load="midarm_N", n=1.0, k=(1.0 / n_pl) / a_net,
        inputs=[split, inp("w_near (least wall)", w_rear, "mm", s_wrear),
                inp("w_far", far_lig, "mm", at(s_ligold, 1), expr="a + b / 2 - c / 2",
                    srcs=[at(s_ligold, 1), at(s_bold, 0), at(s_bold, 1)],
                    note=f"CAD-03 far ligament {lig_old[1]} at the Ø{b_old[0]} bore, bore grown to Ø{b_old[1]} "
                         f"({s_bold['key']}); the far side outline (6.2 from the centre) lies outside the R4.75 disc "
                         "CAD-C added, so it is unchanged (derived)"),
                inp("t thin zone", t_thin, "mm", s_ythin, expr="a - b", srcs=[s_ythin, s_ylo])],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa (px2_twin/core/allowables.py, assumed)", material="7075-T6",
        tag="hand (assumed model) on simulated loads",
        note="Mean net-section stress; the elastic peak at the bore edge is about 2-3x (lug Kt), relevant to fatigue."))
    R.append(dict(
        id="midarm_rear_eye_shear_out", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm rear eye: shear-out of the end wall, two planes of the least wall 2.2",
        formula="tau = C / n / (2 a t)", load="midarm_N", n=1.0, k=(1.0 / n_pl) / (2 * w_rear * t_thin),
        inputs=[split, inp("a end wall (least wall)", w_rear, "mm", s_wrear),
                inp("t thin zone", t_thin, "mm", s_ythin, expr="a - b", srcs=[s_ythin, s_ylo])],
        allowable=round(SHEAR * s7075, 3), allowable_basis="7075-T6 shear yield 0.577 x 460 (px2_twin/core/allowables.py, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))

    d_crank, s_dcrank = snap(DOW, "pins", "A. Arm-1/3x27 Dowel-1", "pin_d_mm")
    a_crank_net, s_acn = snap(CAD03, "midarm_smallest_section", "crank_pin_eye", "net_section_through_bore_normal_to_pin_line_mm2")
    lig_crank, s_ligc = snap(CAD03, "midarm_smallest_section", "crank_pin_eye", "ligament_mm")
    R.append(dict(
        id="midarm_crank_eye_bearing", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm crank eye (full 6.45): Ø3 crank pin bearing, cos peak", formula="sigma = C / n * (4/pi) / (d t)",
        load="midarm_N", n=1.0, k=(1.0 / n_pl) * COS_PEAK / (d_crank * t_full),
        inputs=[split, inp("d crank pin", d_crank, "mm", s_dcrank),
                inp("t full", t_full, "mm", s_yhi, expr="a - b", srcs=[s_yhi, s_ylo])],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))
    R.append(dict(
        id="midarm_crank_eye_net", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm crank eye: net section through the Ø3.1 bore normal to the pin line, mean",
        formula="sigma = C / n / A_net", load="midarm_N", n=1.0, k=(1.0 / n_pl) / a_crank_net,
        inputs=[split, inp("A_net", a_crank_net, "mm2", s_acn)],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa (px2_twin/core/allowables.py, assumed)", material="7075-T6",
        tag="hand (assumed model) on simulated loads", note="Mean net-section stress (lug Kt not applied)."))
    R.append(dict(
        id="midarm_crank_eye_shear_out", part="midarm", contract_parts=["midarm"], cad_products=["^PlateMidarmV2(_M)?$"],
        check="midarm crank eye: shear-out, two planes of the 1.95 ligament x 6.45",
        formula="tau = C / n / (2 a t)", load="midarm_N", n=1.0, k=(1.0 / n_pl) / (2 * lig_crank * t_full),
        inputs=[split, inp("a ligament", lig_crank, "mm", s_ligc),
                inp("t full", t_full, "mm", s_yhi, expr="a - b", srcs=[s_yhi, s_ylo])],
        allowable=round(SHEAR * s7075, 3), allowable_basis="7075-T6 shear yield 0.577 x 460 (px2_twin/core/allowables.py, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))

    # ---------------- crank pin (3x27 dowel): simply supported in the lever plates, midarm load over the midarm width
    lv_in, s_lvin = snap(TZE, "lever_plates_bonus", "parts", 0, "side_faces_B", 4, "level_mm")  # 7.5
    m_lo, s_mlo = snap(TZE, "midarm_plates", 1, "y_range_B")
    m_hi, s_mhi = snap(TZE, "midarm_plates", 0, "y_range_B")
    w_mid = m_hi[1] - m_lo[0]
    a_half = lv_in + 0.5
    zpin = math.pi * d_crank ** 3 / 32
    k_cp = 0.5 * (a_half - w_mid / 4) / zpin
    cp_inputs = [inp("d crank pin", d_crank, "mm", s_dcrank),
                 inp("half span a (lever plate inner face + 0.5)", a_half, "mm", s_lvin, expr="a + 0.5", srcs=[s_lvin],
                     note="support 0.5 mm into the lever bores (TRIG-HW pin convention, assumed)"),
                 inp("w midarm stack", w_mid, "mm", at(s_mhi, 1), expr="a - b", srcs=[at(s_mhi, 1), at(s_mlo, 0)])]
    for rid, allow, basis, mat in (
            ("crank_pin_bending_alloy_steel", salloy, "alloy steel (CAD library) yield (AS-SIZE table, assumed)",
             "alloy steel (CAD library)"),
            ("crank_pin_bending_dowel", sdowel, "dowel ISO 8734 (hardened) yield (AS-SIZE table, assumed)",
             "hardened dowel ISO 8734")):
        R.append(dict(
            id=rid, part="lever", contract_parts=["lever", "midarm"], cad_products=["^3x27 Dowel$"],
            check=f"crank pin Ø3 (3x27 dowel): bending, simply supported in the lever plates, C over the midarm width ({mat})",
            formula="sigma = C/2 * (a - w/4) / (pi d^3 / 32)", load="midarm_N", n=1.0, k=k_cp, inputs=cp_inputs,
            allowable=allow, allowable_basis=basis, material=mat, tag="hand (assumed model) on simulated loads",
            active=rid.endswith("_dowel"),
            note=(f"Governs: {DOWEL_LOCK}." if rid.endswith("_dowel") else
                  f"Reference row (inactive, TWIN-CHK): the CAD's library steel, superseded by {DOWEL_LOCK}.")))

    # ---------------- lever (PlateArm pair, 7075-T6 since PLATE-FIX)
    ls = lever_scan()
    g = ls["geom"]
    geo["lever_scan"] = dict(worst={k: round(v, 4) for k, v in ls["worst"].items()},
                             least_area_inboard={k: round(v, 4) for k, v in ls["least_area_inboard"].items()},
                             s_range=[round(ls["s0"], 3), round(ls["s1"], 3)], grip_radius=round(g["Rg"], 4),
                             crank_station=round(g["s_c"], 4), crank_offset_from_line=round(g["d_perp"], 4),
                             face_model_vs_slabs=ls["checks"])
    w = ls["worst"]
    src_scan = {"file": f"data/cad_snapshots/{TZE}", "key": ["lever_plates_bonus", "parts", 0, "side_faces_B"]}
    _, s_grip = snap(ASB, "lever_grip", "proposed_grip_point_B")
    R.append(dict(
        id="lever_arm_bending", part="lever", contract_parts=["lever"], cad_products=["^PlateArm(_ ?M)?$"],
        check="lever plate in-plane bending from the hand force, worst section of a 0.1 mm scan normal to the pivot -> "
              "grip line (moment hand x (Rg - s) outboard of the crank pin, rising linearly from the pivot inboard)",
        formula="sigma = hand / 2 * max_s m(s) c / I", load="hand_N", n=1.0, k=0.5 * w["f"],
        inputs=[inp("plates", 2, "-", src_scan, label="assumed", note="PlateArm and PlateArm_ M share the moment (mirror outlines)"),
                inp("max_s m c / I", round(w["f"], 6), "1/mm2", src_scan, label="from CAD (scan)",
                    note=f"station {w['s']:.1f} mm from the pivot, m {w['m']:.1f} mm, A {w['A']:.2f}, I {w['I']:.1f}, "
                         f"c {w['c']:.3f}; two layers: face y {g['t_thick'] + 7.5} outline minus holes x {g['t_thick']} "
                         f"thick (faces {g['i_thick']}, {g['i_outer']}) and the web outside it x {g['t_web']:.1f}"),
                inp("grip point", g["G"], "mm", s_grip, note=f"radius {g['Rg']:.3f} from the lever pivot")],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa (px2_twin/core/allowables.py, assumed)", material="7075-T6",
        tag="hand (assumed model) on simulated loads",
        note="Inboard of the crank pin the midarm's axial component adds C / (2 A) (row lever_inboard_axial)."))
    a_in = ls["least_area_inboard"]["A"]
    R.append(dict(
        id="lever_inboard_axial", part="lever", contract_parts=["lever"], cad_products=["^PlateArm(_ ?M)?$"],
        check="lever plate between pivot and crank pin: axial bound C / (2 A_min) (the whole midarm force along the arm)",
        formula="sigma = C / 2 / A_min", load="midarm_N", n=1.0, k=0.5 / a_in,
        inputs=[inp("A_min inboard", round(a_in, 4), "mm2", src_scan, label="from CAD (scan)",
                    note=f"at {ls['least_area_inboard']['s']:.1f} mm from the pivot")],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa (px2_twin/core/allowables.py, assumed)", material="7075-T6",
        tag="hand (assumed bound) on simulated loads", note="Adds to lever_arm_bending at the crank-pin section."))
    t_src = [{"file": f"data/cad_snapshots/{TZE}",
              "key": ["lever_plates_bonus", "parts", 0, "side_faces_B", i, "level_mm"]} for i in (g["i_outer"], g["i_thick"])]
    R.append(dict(
        id="lever_crank_bore_bearing", part="lever", contract_parts=["lever"], cad_products=["^PlateArm(_ ?M)?$"],
        check="lever plate crank-pin bore (7.0 thick band): Ø3 pin bearing, cos peak",
        formula="sigma = C / 2 * (4/pi) / (d t)", load="midarm_N", n=1.0, k=0.5 * COS_PEAK / (d_crank * g["t_thick"]),
        inputs=[inp("d crank pin", d_crank, "mm", s_dcrank),
                inp("t", g["t_thick"], "mm", t_src[0], expr="a - b", srcs=t_src,
                    note="faces y 7.5 and 14.5 both carry the Ø3.0 crank bore")],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))

    d_piv, s_dpiv = snap(DOW, "pins", "A. Arm-1/3x33 Dowel-1", "pin_d_mm")
    boss_lo, s_blo = snap(TZE, "lever_plates_bonus", "parts", 0, "y_slabs", 1, "y0")  # 12.6
    boss_hi, s_bhi = snap(TZE, "lever_plates_bonus", "parts", 0, "y_slabs", 2, "y1")  # 16.9
    t_boss = boss_hi - boss_lo
    rho_in = inp("rho = max |R_pivot| / C", round(rho["rho"], 5), "-",
                 {"file": "px2_twin.twin.build.run_build('p2_pick')", "key": ["carriage_statics", "hook_points + overtravel_points"]},
                 label="simulated", note=f"at C {rho['C']:.1f} N, hand {rho['hand']:.1f} N (points with C >= 0.2 C_max); "
                                          "R = -(C + H), H normal to the pivot -> grip line")
    R.append(dict(
        id="lever_pivot_bore_bearing", part="lever", contract_parts=["lever"], cad_products=["^PlateArm(_ ?M)?$"],
        check="lever plate pivot bore (boss y 12.6..16.9): Ø3 pin bearing, cos peak",
        formula="sigma = rho C / 2 * (4/pi) / (d t)", load="midarm_N", n=1.0,
        k=rho["rho"] * 0.5 * COS_PEAK / (d_piv * t_boss),
        inputs=[rho_in, inp("d pivot pin", d_piv, "mm", s_dpiv),
                inp("t boss", t_boss, "mm", s_bhi, expr="a - b", srcs=[s_bhi, s_blo])],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
        material="7075-T6", tag="hand (assumed model) on simulated loads", note=""))
    out_y, s_outy = snap(TZE, "neighbours", 2, "y_range_B")  # SliderBody_OutPlateV2-1
    assert _snap(TZE)["neighbours"][2]["name"].startswith("SliderBody_OutPlateV2")
    t_out = out_y[1] - out_y[0]
    arm = 0.5 * (boss_lo + boss_hi) - (out_y[1] - 0.5)
    for rid, allow, basis, mat in (
            ("lever_pivot_pin_bending_alloy_steel", salloy, "alloy steel (CAD library) yield (AS-SIZE table, assumed)",
             "alloy steel (CAD library)"),
            ("lever_pivot_pin_bending_dowel", sdowel, "dowel ISO 8734 (hardened) yield (AS-SIZE table, assumed)",
             "hardened dowel ISO 8734")):
        R.append(dict(
            id=rid, part="lever", contract_parts=["lever"], cad_products=["^3x33 Dowel$"],
            check=f"lever pivot pin Ø3 (3x33 dowel): bending as a cantilever from the body plate stack to the lever boss "
                  f"mid-thickness ({mat})",
            formula="sigma = rho C / 2 * arm / (pi d^3 / 32)", load="midarm_N", n=1.0,
            k=rho["rho"] * 0.5 * arm / (math.pi * d_piv ** 3 / 32),
            inputs=[rho_in, inp("d pivot pin", d_piv, "mm", s_dpiv),
                    inp("arm", arm, "mm", s_bhi, expr="(a + b) / 2 - (c - 0.5)", srcs=[s_blo, s_bhi, at(s_outy, 1)],
                        note=f"boss mid y {0.5 * (boss_lo + boss_hi):.2f} minus OutPlateV2 outer face y {out_y[1]} + 0.5 "
                             "(support 0.5 mm into the bore, TRIG-HW convention, assumed)")],
            allowable=allow, allowable_basis=basis, material=mat, tag="hand (assumed model) on simulated loads",
            active=rid.endswith("_dowel"),
            note=(f"Governs: {DOWEL_LOCK}." if rid.endswith("_dowel") else
                  f"Reference row (inactive, TWIN-CHK): the CAD's library steel, superseded by {DOWEL_LOCK}.")))
    R.append(dict(
        id="body_plate_pivot_bore_bearing", part="slotted_body_plates", contract_parts=[],
        cad_products=["^(Mirror)?SliderBody_OutPlateV2$"],
        check="OutPlateV2 lever pivot bore: Ø3 pin bearing, half the pivot reaction on the 2.0 outer plate alone, cos peak",
        formula="sigma = rho C / 2 * (4/pi) / (d t_out)", load="midarm_N", n=1.0,
        k=rho["rho"] * 0.5 * COS_PEAK / (d_piv * t_out),
        inputs=[rho_in, inp("d pivot pin", d_piv, "mm", s_dpiv),
                inp("t_out", t_out, "mm", at(s_outy, 1), expr="a - b", srcs=[at(s_outy, 1), at(s_outy, 0)],
                    note="SliderBody_OutPlateV2-1")],
        allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
        material="7075-T6", tag="hand (assumed bound) on simulated loads",
        note="Upper bound: the inner plates (MidPlate2, MidPlateV2) share the load in reality."))

    # ---------------- slotted body plates: slot flank bearing of the W300 sliders on the 7075 flanks
    flat, s_flat = snap(ASB2, "sliders", "stadium", "flat_length_mm")
    flat_txt, s_flatr = snap(CADC, "sliders_W300", "4.3x0 Oblong Slider")
    flat_r = float(re.search(r"flat ([0-9.]+)", flat_txt).group(1))
    mid_y, s_midy = snap(TZE, "neighbours", 0, "y_range_B")  # SliderBody_MidPlateV2-1
    t_mid = mid_y[1] - mid_y[0]
    K = K_uneven
    k_unev = inp("K_uneven", K, "-", {"file": "px2_twin.twin.build.run_build('p2_pick').design",
                                      "key": ["plates_sliders", "K_uneven"]}, label="assumed",
                 note="the sim's own load-sharing factor (p1 = K |N1| / area)")
    for rid, load, nm, fl, fl_in in (
            ("slot_flank_front", "slot_front_N", "front", flat, inp("slider flat", flat, "mm", s_flat)),
            ("slot_flank_rear", "slot_rear_N", "rear", flat_r,
             inp("slider flat", flat_r, "mm", s_flatr, expr="float(re.search(r'flat ([0-9.]+)', a).group(1))",
                 srcs=[s_flatr]))):
        R.append(dict(
            id=rid, part="slotted_body_plates", contract_parts=[],
            cad_products=["^(Mirror)?SliderBody_(MidPlateV2|OutPlateV2)$"],
            check=f"{nm} pin slot flanks (7075): W300 slider flat bearing on the four slotted plates, K uneven",
            formula="p = K |N| / (2 flat (t_out + t_mid))", load=load, n=1.0, k=K / (2 * fl * (t_out + t_mid)),
            inputs=[k_unev, fl_in,
                    inp("t_out", t_out, "mm", at(s_outy, 1), expr="a - b", srcs=[at(s_outy, 1), at(s_outy, 0)]),
                    inp("t_mid", t_mid, "mm", at(s_midy, 1), expr="a - b", srcs=[at(s_midy, 1), at(s_midy, 0)],
                        note="SliderBody_MidPlateV2-1")],
            allowable=s7075, allowable_basis="7075-T6 yield 460 MPa as the bearing allowable (AS-SIZE convention, assumed)",
            material="7075-T6", tag="hand (assumed model) on simulated loads",
            note="Same contact pressure as carriage_statics p1 / p2 (the slider side is the carriage_flank row)."))

    # ---------------- trigger pivot pins (CAD-D4: Ø3 x 24, through-hardened h6, bonded in H7 plates)
    hw = json.loads((ROOT / TRIGHW).read_text(encoding="utf-8"))["pins"]
    d_pin, s_dpin = snap(CADD1, "nut", "checks", "bore_D_mm")
    pin_geo, s_pg = snap(CADD4, "saved_parts", "TriggerPivotPin (new, Components)", "geometry")
    assert pin_geo.startswith("D3.000")
    w_nut, s_wnut = snap(CADD1, "nut", "dimensions", "D1@Boss-Extrude1", "value")
    sear_box, s_sbox = snap(CADD2, "sear", "bodies", "Sear cheek -Y", "box_mm")
    w_sear = sear_box[5]  # box [xmin, ymin, zmin, xmax, ymax, zmax]: cheek -Y ends at z 10.5, the +Y cheek starts at 0
    cp_box, s_cpbox = snap(CADD2, "sear", "bodies", "Sear centre plate", "box_mm")
    w_sear_plate = cp_box[5] - cp_box[2]
    trig_box, s_tbox = snap(CADD3, "parts", "TriggerLeft", "box_mm")
    w_trig_half = trig_box[5] - trig_box[2]
    geo["trigger_pins_cad_vs_trig_hw"] = dict(nut_width=[w_nut, 6.6], sear_width=[w_sear, 10.5],
                                              trigger_width=[2 * w_trig_half, 10.5], pin_d=[d_pin, 3.0])
    allow_pin = 1200.0
    w_nut_in = inp("part width (CAD check)", w_nut, "mm", s_wnut,
                   note="TRIG-HW used nut 6.6 / sear 10.5 / trigger 10.5: equal to the CAD within 0.025 mm")
    w_sear_in = inp("part width (CAD check)", w_sear, "mm", at(s_sbox, 5),
                    note="sear: both cheeks and the centre plate, z 0 .. 10.5 (the -Y cheek's box top)")
    w_trig_in = inp("part width (CAD check)", 2 * w_trig_half, "mm", at(s_tbox, 5), expr="2 * (a - b)",
                    srcs=[at(s_tbox, 5), at(s_tbox, 2)], note="two TriggerLeft/Right halves")
    w_plate_in = inp("w", w_sear_plate, "mm", at(s_cpbox, 5), expr="a - b", srcs=[at(s_cpbox, 5), at(s_cpbox, 2)],
                     note="sear centre plate")
    for rid, key, fkey, load, w_in, extra in (
            ("trigger_nut_pin_bending", "nut_pin", "nut_N", "nut_string_N", w_nut_in, ""),
            ("trigger_sear_pin_bending", "sear_pin", "sear_N", "nut_string_N", w_sear_in, ""),
            ("trigger_trigger_pin_bending", "trigger_pin", "trigger_N", "nut_string_N", w_trig_in,
             " The trigger pin force has a constant 54 N finger term (|N_st| + 45 x 1.2): k is the largest ratio "
             "over TRIG-HW's cases (331 N), conservative above 331 N.")):
        F, best = max(((float(k[:-1]), c) for k, c in hw.items()), key=lambda fc: fc[1][key][1] / fc[0])
        R.append(dict(
            id=rid, part="trigger_pins", contract_parts=["nut", "sear", "trigger"], cad_products=["^TriggerPivotPin$"],
            check=f"{key.replace('_', ' ')} Ø3 h6 through-hardened: bending, simply supported 0.5 mm into the plates, "
                  "load over the part width (TRIG-HW section 5)",
            formula="sigma = M / (pi d^3 / 32), M = R/2 (a - w/4), R = latched statics (TRIG-HW)",
            load=load, n=1.0, k=best[key][1] / F,
            inputs=[inp(f"TRIG-HW sigma at F {F:g} N", best[key][1], "MPa",
                        {"file": TRIGHW, "key": ["pins", f"{F:g}N", key, 1]}, label="assumed (hand) on simulated statics"),
                    inp(f"TRIG-HW pin force at F {F:g} N", best["forces_N"][fkey], "N",
                        {"file": TRIGHW, "key": ["pins", f"{F:g}N", "forces_N", fkey]}, label="simulated (latched statics, scaled)"),
                    w_in,
                    inp("d pin (CAD check)", d_pin, "mm", s_dpin, note=f"pin {pin_geo} ({s_pg['key']})")],
            allowable=allow_pin, allowable_basis="0.6 Rm, Rm 2000 at 58-62 HRC (TRIG-HW section 5, assumed)",
            material="through-hardened steel pin h6", tag="hand (assumed model) on simulated latch statics",
            note="Scaled by the string force on the nut. Fatigue limit 700 MPa pulsating at the real load (TRIG-HW)."
                 + extra))
    for rid, key, fkey, wid, w_in, allow, basis, mat in (
            ("trigger_sear_bore_bearing", "sear_pin", "sear_N", w_sear_plate, w_plate_in, s7075,
             "7075-T6 yield 460 MPa as the bearing allowable (the sear is all 7075 since Gabriel 12-17; "
             "px2_twin/core/allowables.py, assumed)", "7075-T6"),
            ("trigger_halves_bore_bearing", "trigger_pin", "trigger_N", 2 * w_trig_half, w_trig_in, 250.0,
             "7075 bearing allowable 250 (TRIG-FIX, DESIGN_LOCK 3)", "7075-T6")):
        F, best = max(((float(k[:-1]), c) for k, c in hw.items()), key=lambda fc: fc[1]["forces_N"][fkey] / fc[0])
        ratio = best["forces_N"][fkey] / F
        R.append(dict(
            id=rid, part="trigger_pins", contract_parts=["sear"] if "sear" in rid else ["trigger"],
            cad_products=["^Sear$"] if "sear" in rid else ["^Trigger(Left|Right)$"],
            check=f"{'sear' if 'sear' in rid else 'trigger halves'} pivot bore: Ø3 pin bearing over the part width, cos peak",
            formula="sigma = (R / F) F * (4/pi) / (d w)", load="nut_string_N", n=1.0,
            k=ratio * COS_PEAK / (d_pin * wid),
            inputs=[inp(f"R / F at F {F:g} N", ratio, "-", {"file": TRIGHW, "key": ["pins", f"{F:g}N", "forces_N", fkey]},
                        label="simulated (latched statics, scaled)", expr=f"a / {F:g}",
                        srcs=[{"file": TRIGHW, "key": ["pins", f"{F:g}N", "forces_N", fkey]}]),
                    inp("d pin", d_pin, "mm", s_dpin), w_in],
            allowable=allow, allowable_basis=basis, material=mat, tag="hand (assumed model) on simulated latch statics",
            note="Sear: the 7.0 centre plate only (cheeks not counted)." if "sear" in rid else "Both 5.25 halves."))
    return R, geo


def main(recorded: bool = False) -> dict:
    """recorded (E37-SWITCH): keep the rows, geometry and E 35 load cases already in hand_rows.json and recompute only
    the cases from them (no build re-run), so a change of the scaled design case moves nothing else. The judgement text
    (check, allowable, its basis, material) is taken from rows() below, so an allowable change comes through."""
    if recorded:
        rec = json.loads(OUT.read_text(encoding="utf-8"))
        loads = {"K_uneven": rec["K_uneven"], "source": rec["load_source"], "cases": rec["load_cases"]}
        rho, geo = rec["lever_pivot_ratio"], rec["geometry"]
        R = [dict(r) for r in rec["rows"]]  # key order kept; cases and worst_case are recomputed below
        now = {r["id"]: r for r in rows(rec["K_uneven"], rho)[0]}
        for r in R:
            r.update({k: now[r["id"]][k] for k in ("check", "allowable", "allowable_basis", "material")})
    else:
        loads = build_loads()
        rho = pivot_ratio(loads["points"], lever_geometry())
        R, geo = rows(loads["K_uneven"], rho)
    cases = loads["cases"]
    static = ["full_draw_hooks_E35", "rear_stop_E35", "hand_peak_hooks_E35", "rear_stop_E37x", "hand_peak_hooks_E37x"]
    case_by_load = {"midarm_N": static, "hand_N": static, "slot_front_N": static, "slot_rear_N": static,
                    "nut_string_N": ["latched_build_E35", "latch_517N", "latch_600N"]}
    # E37-SWITCH (DESIGN_LOCK 2, Gabriel 12-14 "E37"; was E40 x 40/35): the design case is E 37, the E 35 loads x 37/35
    e_design = 37.0 / 35.0
    extra = {"latch_517N": {"nut_string_N": 517.0}, "latch_600N": {"nut_string_N": 600.0},
             "rear_stop_E37x": {k: v * e_design for k, v in cases["rear_stop_E35"].items() if k != "draw_mm"},
             "hand_peak_hooks_E37x": {k: v * e_design for k, v in cases["hand_peak_hooks_E35"].items() if k != "draw_mm"}}
    for r in R:
        r["k"] = float(r["k"])
        r["cases"] = {}
        for c in case_by_load[r["load"]]:
            L = (extra.get(c) or cases[c])[r["load"]]
            s = r["k"] * abs(L) ** r["n"]
            r["cases"][c] = dict(load=round(L, 3), stress=round(s, 3), u=round(s / r["allowable"], 4),
                                 margin=round(r["allowable"] / s, 3) if s > 0 else None)
        worst = max(r["cases"], key=lambda c: r["cases"][c]["u"])
        r["worst_case"] = worst
    out = dict(
        task="TWIN-12", format="px2_hand_rows", version=1,
        provenance="geometry from CAD snapshots (file and key per input, outline scans recomputed here); loads simulated "
                   "(picked build, E 35; latch cases at 517 / 600 N of string force scaled by the latched statics); "
                   "methods and allowables assumed (hand formulas, AS-SIZE material table and the handoffs named per row). "
                   "Nothing measured or validated.",
        note="Cases *_E37x: the E 35 loads x 37/35, the design case E 37 (DESIGN_LOCK 2, E37-SWITCH; was *_E40x x 40/35; linear scaling assumed, as AS-SIZE and BAL-04 do). latch_517N / latch_600N are string forces "
             "on the nut (DESIGN_LOCK 2 nominal and hard limit).",
        loads={
            "midarm_N": "carriage_statics C_N (contract force midarm_on_carriage)",
            "hand_N": "carriage_statics hand_N (contract force hand_on_lever)",
            "slot_front_N": "|carriage_statics N1_N| (contract contact front_pin_slot normal_force_N)",
            "slot_rear_N": "|carriage_statics N2_N| (contract contact rear_pin_slot normal_force_N)",
            "nut_string_N": "string force on the nut (contract force string_on_nut; latch_contact F_string_N)",
        },
        load_source=loads["source"], load_cases=cases, K_uneven=loads["K_uneven"], lever_pivot_ratio=rho,
        geometry=geo, rows=R,
        no_model=[
            dict(part="Riser and limb pocket, limb retainers and their screws",
                 reason="no snapshot gives the riser pocket walls or where the retainer post (Ø9.7, CAD-B "
                        "CylLimbRetainerStock D1@Sketch2 4.85 / D4@Sketch2 30.1) is held in the riser, so the post "
                        "span, the pocket bearing area and the screw group cannot be read; left out (acceptance: no "
                        "dimension typed without a snapshot)"),
            dict(part="Midarm tilt pins (Tilt1, Tilt2, 3x10, 3X11.9) and the lever ArmSpacer / grip",
                 reason="no load path is modelled through them (the midarm plates carry C on the pin line)"),
            dict(part="Trigger pivot holes in the body plates",
                 reason="the plate stack each pivot pin is bonded into (OutPlateV2, MidPlate2, MidPlateV2 steps per pin) "
                        "is not tabulated per pin in a snapshot; TRIG-HW section 5 gives <= 109 MPa at 600 N vs 250 "
                        "(sear pin on the 2 mm MidPlateV2)"),
        ],
    )
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    EFFORT.write_text(json.dumps(effort_table(out), indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


VALID = {
    "midarm_N": "cocking stroke on the hooks and the rear stop (carriage_statics, E 35; x 37/35 at the design case E 37, assumed). No "
                "shot load path: the carriage carries no string after the nut holds it",
    "hand_N": "cocking stroke on the hooks and the rear stop (carriage_statics); no shot load path",
    "slot_front_N": "cocking stroke and the rear stop (carriage_statics); no shot load path",
    "slot_rear_N": "cocking stroke and the rear stop (carriage_statics); no shot load path",
    "nut_string_N": "latched (string held by the nut) and the trigger pull: TRIG-HW latched statics scaled by the "
                    "string force on the nut",
}


def effort_table(out: dict) -> dict:
    """The effort module's second table (px2_twin/effort/rows_hand.json), same row format as rows.json."""
    rows_e = []
    for r in out["rows"]:
        rows_e.append(dict(
            id=r["id"], part=r["part"], contract_parts=r["contract_parts"], cad_products=r["cad_products"],
            check=r["check"], load=r["load"], mode="scaled", k=r["k"], n=r["n"], stress_unit="MPa",
            allowable=r["allowable"], allowable_basis=r["allowable_basis"], material=r["material"],
            source_file="docs/twin/hand_rows.json", source_key=f"rows[id='{r['id']}'] (k, cases)", tag=r["tag"],
            valid_for=VALID[r["load"]], active=r.get("active", True), derive={"kind": "twin12_hand", "id": r["id"]},
            note=(r["formula"] + ". " + r["note"]).strip()))
    return dict(
        format="px2_effort_rows", version=1, task="TWIN-12",
        note="Second effort table: TWIN-12 hand rows (docs/twin/hand_rows.py writes this file and hand_rows.json). "
             "stress = k * |load| ** n, u = stress / allowable. k is re-derived from docs/twin/hand_rows.json and the "
             "CAD snapshots by px2_twin/effort/test_rows_hand.py. Frame B, N, MPa. Nothing here is measured or validated.",
        loads={
            "slot_front_N": {"unit": "N", "meaning": "front carriage pin slot normal force (all four slotted plates)",
                             "supplier": "carriage_statics |N1_N| (contract contact front_pin_slot normal_force_N)"},
            "slot_rear_N": {"unit": "N", "meaning": "rear carriage pin slot normal force (all four slotted plates)",
                            "supplier": "carriage_statics |N2_N| (contract contact rear_pin_slot normal_force_N)"},
        },
        rows=rows_e,
        covers={
            "Midarm (PlateMidarmV2 pair, Tilt1, Tilt2)": ["^PlateMidarmV2(_M)?$"],
            "Lever: crank and grip (PlateArm pair, ArmSpacer, lever pivot pin)": ["^PlateArm(_ ?M)?$", "^3x33 Dowel$"],
            "Slotted body plates (slot flanks)": ["^(Mirror)?SliderBody_(MidPlate2|MidPlateV2|OutPlateV2)$"],
        },
        # TWIN-4 groups TWIN-12 leaves without a model get TWIN-12's reason (same part name); new entries are added.
        # The tilt pins / ArmSpacer entry is not repeated: those products stay in the midarm and lever groups.
        no_model=[dict(part=g["part"], cad_products=[], reason=g["reason"], follow_up=None) for g in out["no_model"]
                  if not g["part"].startswith("Midarm tilt pins")],
    )


if __name__ == "__main__":
    res = main(recorded="--recorded" in sys.argv)
    for r in res["rows"]:
        c = r["cases"][r["worst_case"]]
        print(f"{r['id']:38s} k {r['k']:.6f}  {r['worst_case']:22s} L {c['load']:8.1f}  s {c['stress']:8.2f} / "
              f"{r['allowable']:7.1f}  u {c['u']:.3f}")
    print(json.dumps(res["geometry"], indent=1)[:3000])
