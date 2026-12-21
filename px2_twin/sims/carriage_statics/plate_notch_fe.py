"""STR-16: plate FE of the PlateSliderV3 notch under the rear-stop side load (replaces STR-12's hand bracket).

    python -m px2_twin.sims.carriage_statics.plate_notch_fe [--quick] [--workers N]

Writes docs/strings/plate_slider_notch_metrics.json. Write-up: docs/strings/plate_slider_notch.md.

Model (each item labelled in the JSON):
- Geometry: CAD (plate_notch_geom: CAD-09 face export of PlateSliderV3, mapped to C with CAD-11's merged snapshot).
  3D, TET10, 2D mesh extruded through the 1.9 thickness (fe_tet10).
- Load (simulated, STR-12 `docs/strings/carriage_rear_stop_metrics.json`, hook_outer, handoff seat x):
  per plate, side Tp (1 - |u_y|) toward the centre plane (-s) and hook/2 along C +x, both applied together where
  the cord turns round the sharp outer edge (CAD-11: it leaves each plate at |y| 10.0 round a 90 deg edge):
  a traction over the notch surface within `d` of the outer face (d 0.5 mm nominal, `assumed`; 0.25 / 1.0 / 1.9 as
  sensitivity), spread along the notch contour as described in plate_notch_geom.channel_contact (`assumed`).
- Supports (CAD-11 merged, `side_load_backing_at_seat_height`):
  * SliderSpacer strut against the inner face (s = 0) over its CAD outline: compression only (faces in tension are
    released, iterated to a fixed set). Variant `bonded`: the whole outline bonded in s (bracket).
  * M3x20 in the V3 tapped hole: the hole wall held in s (the screw clamps the plate on the spacer).
  * MidPlate 0.6 mm away: not a support (STR-12: plate deflection <= 0.083 mm; re-checked here on the FE deflection).
  * In plane: rear pin hole C(0, 0) held in x and z (midarm and slot), front pin hole C(20, 11) held in z (slot).
- Material: linear elastic, E 71.7 GPa (7075-T6) / 68.9 GPa (6061-T6), nu 0.33 (`assumed`). With force loading
  and fixed supports the stresses do not depend on E; both are run to show it.
- Convergence: element size halved twice everywhere (in plane and through the thickness): levels 0, 1, 2.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from shapely.geometry import Point
from shapely import contains_xy

from px2_twin.core.allowables import FATIGUE_7075_25K_MPA, SY_7075_MPA
from px2_twin.sims.carriage_statics import fe_tet10 as fe
from px2_twin.sims.carriage_statics.plate_notch_geom import T_PLATE, channel_contact, hole_near, plate_geometry

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "strings" / "plate_slider_notch_metrics.json"
PARTIAL = ROOT / "audit_out" / "STR-16_plate_notch_partial.jsonl"  # git-ignored; one line per finished job
STR12_JSON = ROOT / "docs" / "strings" / "carriage_rear_stop_metrics.json"

NU = 0.33
E_AL = {"7075-T6": 71700.0, "6061-T6": 68900.0}  # MPa, assumed (ASM / MatWeb)
# Static: yield, labelled assumed; 7075 is the build's one value (px2_twin/core/allowables.py, Gabriel 12-21).
YIELD = {
    "6061-T6": dict(Sy=240.0, Su=290.0, src="ASTM B209 6061-T651 plate minimum: Sy 240, Su 290 MPa (assumed)"),
    "7075-T6": dict(Sy=SY_7075_MPA, Su=572.0,
                    src="460 MPa, the build's one 7075-T6 yield (px2_twin/core/allowables.py; plate-standard minimum); "
                        "Su 572 typical (assumed)"),
}
# Fatigue, smooth specimens, fully reversed, Basquin sigma_a = sf (2N)^b (assumed, textbook constants)
BASQUIN = {
    "7075-T6": dict(sf=1466.0, b=-0.143, src="Dowling, Mechanical Behavior of Materials, Table 9.1 (7075-T6)"),
    "6061-T6": dict(sf=None, b=None, src="not used: 6061-T6 is judged on static strength first"),
}
SURFACE_KA_MACHINED = (4.51, -0.265)  # Shigley Marin surface factor, machined: ka = a Su^b (assumed)

D_NOMINAL = 0.5  # mm, depth of the cord's bearing band from the outer face (assumed)
D_SENS = (0.25, 0.5, 1.0, 1.9)
LEVELS = (0, 1, 2)
H_ZONE0 = 0.4  # mm at level 0, halved per level
H_FAR = 1.0  # mm, not halved
LAYERS0 = 2
ZONE_R = 1.6  # radius of the fine zone round the channel middle
GROW = 0.3  # size growth per mm outside the zone
NOTCH_R = 3.0  # nodes within this distance of the channel lower-arc centre are "the notch"


def _str12_loads() -> dict:
    d = json.loads(STR12_JSON.read_text(encoding="utf-8"))
    hf = d["hook_force_and_side_load"]
    out = {}
    for E in ("30.0", "35.0", "40.0"):
        ho = hf[E]["hook_outer"]
        for pos, key in (("rear_stop", "rear_stop_handoff_seat"), ("full_draw", "full_draw")):
            v = ho[key]
            out[f"E{E[:2]}_{pos}"] = dict(side_N=v["side_per_plate_N"], x_N=v["x_per_plate_N"], hook_N=v["hook_N"],
                                          string_x_B=v["string_x_B"], provenance="simulated (STR-12 hook_outer, "
                                          f"{key}, E {E[:2]})")
    rs = out["E35_rear_stop"]
    k600 = 600.0 / rs["hook_N"]
    out["hook600_rear_stop"] = dict(side_N=rs["side_N"] * k600, x_N=rs["x_N"] * k600, hook_N=600.0,
                                    provenance="600 N on the hooks at the rear-stop direction (E 35 direction "
                                               "scaled; STR-09's reading of the 600 N overload)")
    k = 600.0 / 517.0
    out["overload_600_517_E35_rear_stop"] = dict(side_N=rs["side_N"] * k, x_N=rs["x_N"] * k,
                                                 hook_N=rs["hook_N"] * k,
                                                 provenance="E 35 rear stop x 600/517 (the carriage's overload "
                                                            "ratio applied on top of the nominal rear stop)")
    return out


def _size_fn(level: int, centre):
    """Edge length: H_ZONE0 / 2^level within ZONE_R of the channel middle, growing GROW per mm outside, capped at
    H_FAR. Only the zone is halved per level (with the layers through the thickness); the far field, where nothing
    is read, stays at H_FAR (stated in the write-up)."""
    hz = H_ZONE0 / 2**level
    c = np.asarray(centre)

    def f(xy):
        r = np.linalg.norm(np.atleast_2d(xy) - c, axis=1)
        return np.minimum(H_FAR, hz + GROW * np.maximum(r - ZONE_R, 0.0))

    return f


def build(level: int, seat: str = "channel_bottom"):
    g = plate_geometry()
    ch = g["channel"]
    mid = 0.5 * (np.array(ch["axis_from_bottom"]) + np.array(ch["axis_to_top"]))
    P2, T2 = fe.mesh2d(g["poly"], _size_fn(level, mid))
    m = fe.extrude(P2, T2, T_PLATE, max(1, int(round(LAYERS0 * 2**level))))
    return g, m


def _hole_nodes(m, h, tol=1e-6):
    r = np.hypot(m.nodes[:, 0] - h["centre_C"][0], m.nodes[:, 1] - h["centre_C"][1])
    return np.where(r < h["r"] + 2e-3 + tol)[0]


def _load_sets(m, faces, g, seat, d, w_face):
    """The cord's pressure where it turns round the outer edge (compatible normal pressures, no shear at the edge):
    - the pull along C +x as a pressure on the notch surface within d of the outer face (s >= T - d);
    - the side load (-s) as a pressure on the outer face (s = T) within w_face forward of the notch contour;
    both spread along the contour over the cord's contact (plate_notch_geom.channel_contact).
    Returns [(faces, weight_fn, unit direction)] for the x and the side component."""
    X = m.nodes[faces]
    cen = X[:, :3].mean(1)
    cc = channel_contact(seat, g)
    top = np.all(X[:, :3, 2] > T_PLATE - 1e-9, axis=1)
    reach = X[:, :3, 2].max(1) > T_PLATE - d + 1e-9
    if cc["kind"] == "arc":
        c = cc["centre"]
        r = np.hypot(X[:, :3, 0] - c[0], X[:, :3, 1] - c[1])
        th = np.arctan2(cen[:, 1] - c[1], cen[:, 0] - c[0])
        in_arc = (th >= cc["th_lo"] - 0.2) & (th <= cc["th_hi"] + 0.2)
        wall = reach & np.all(np.abs(r - cc["r"]) < 1e-3, axis=1) & in_arc
        rc = np.hypot(cen[:, 0] - c[0], cen[:, 1] - c[1])
        face = top & (rc < cc["r"] + w_face + 0.6) & in_arc

        def ang_w(xg):
            t = np.arctan2(xg[:, 1] - c[1], xg[:, 0] - c[0])
            return np.where((t >= cc["th_lo"]) & (t <= cc["th_hi"]), np.clip(np.cos(t - cc["th_peak"]), 0, None), 0.0)

        def w_wall(xg):
            return ang_w(xg) * (xg[:, 2] >= T_PLATE - d)

        def w_face_fn(xg):
            rr = np.hypot(xg[:, 0] - c[0], xg[:, 1] - c[1])
            return ang_w(xg) * (rr <= cc["r"] + w_face)
    else:
        p, n, tg = cc["point"], cc["normal"], cc["tangent"]
        dn = (X[:, :3, :2] - p) @ n
        dtc = (cen[:, :2] - p) @ tg
        wall = reach & np.all(np.abs(dn) < 1e-3, axis=1) & (np.abs(dtc) <= cc["half_w"] + 0.3)
        face = top & ((cen[:, :2] - p) @ n < w_face + 0.6) & ((cen[:, :2] - p) @ n > -0.1) &             (np.abs(dtc) <= cc["half_w"] + 0.6)

        def w_wall(xg):
            return ((np.abs((xg[:, :2] - p) @ tg) <= cc["half_w"]) & (xg[:, 2] >= T_PLATE - d)).astype(float)

        def w_face_fn(xg):
            q = xg[:, :2] - p
            return ((np.abs(q @ tg) <= cc["half_w"]) & (q @ n >= 0) & (q @ n <= w_face)).astype(float)
    if not wall.any() or not face.any():
        raise ValueError(f"no load faces for seat {seat}, d {d}")
    return [(faces[wall], w_wall), (faces[face], w_face_fn)]


def solve_case(level: int, side_N: float, x_N: float, seat: str = "channel_bottom", d: float = D_NOMINAL,
               support: str = "contact", material: str = "7075-T6", mesh=None, K=None,
               w_face: float | None = None, load_sets_fn=None, notch_fn=None) -> dict:
    """One solve. `load_sets_fn(m, faces)` and `notch_fn(nodes) -> bool mask` replace the sharp-edge load patch and
    the notch zone (used by plate_notch_round for the rounded edge)."""
    t0 = time.time()
    w_face = d if w_face is None else w_face
    g, m = mesh if mesh is not None else build(level, seat)
    E = E_AL[material]
    if K is None:
        K = fe.assemble_K(m, E, NU)
    faces = fe.boundary_faces(m)
    if load_sets_fn is None:
        (lf_w, w_w), (lf_f, w_f) = _load_sets(m, faces, g, seat, d, w_face)
    else:
        (lf_w, w_w), (lf_f, w_f) = load_sets_fn(m, faces)
    f = np.zeros(3 * len(m.nodes))
    if x_N:
        f += fe.face_load(m, lf_w, w_w, np.array([x_N, 0.0, 0.0]))
    if side_N:
        f += fe.face_load(m, lf_f, w_f, np.array([0.0, 0.0, -side_N]))  # (x_C, z_C, s): toward -s
    lf = np.vstack([lf_w, lf_f])

    # supports
    rear = _hole_nodes(m, hole_near(g, (0.0, 0.0)))
    front = _hole_nodes(m, hole_near(g, (20.0, 11.0)))
    screw_h = hole_near(g, (5.636, 23.5916))
    screw = _hole_nodes(m, screw_h)
    fixed_base = np.concatenate([3 * rear, 3 * rear + 1, 3 * front + 1, 3 * screw + 2])
    inner = faces[np.all(m.nodes[faces][:, :, 2] < 1e-9, axis=1)]
    fp = g["spacer_footprint"]
    cen = m.nodes[inner][:, :3, :2].mean(1)
    in_fp = contains_xy(fp, cen[:, 0], cen[:, 1])
    hole_r = np.hypot(cen[:, 0] - screw_h["centre_C"][0], cen[:, 1] - screw_h["centre_C"][1])
    cand = inner[in_fp & (hole_r > screw_h["r"])]
    active = np.ones(len(cand), bool)
    it = 0
    M = None
    while True:
        it += 1
        nodes_c = np.unique(cand[active].ravel())
        fixed = np.unique(np.concatenate([fixed_base, 3 * nodes_c + 2]))
        u, info, M = fe.solve_identity(K, f, fixed, m.nodes, M=M)
        if support == "bonded":
            break
        R = K @ u - f  # reaction on the plate from the supports
        Rs = R[2::3]
        # pressure on each candidate face: sum of its nodes' reactions shared among the active faces holding them
        share = np.zeros(len(m.nodes))
        np.add.at(share, cand[active].ravel(), 1.0)
        face_R = np.array([(Rs[fc] / np.maximum(share[fc], 1)).sum() if a else 0.0 for fc, a in zip(cand, active)])
        pen = u[2::3][cand].mean(1) < -1e-9  # released faces that went into the strut
        new = active.copy()
        new[active & (face_R < 0)] = False  # strut pulling the plate: release
        new[~active & pen] = True
        if np.array_equal(new, active) or it > 30:
            break
        active = new
    avg, el = fe.nodal_stress(m, u, E, NU)
    vm = fe.von_mises(avg)
    vm_el = fe.von_mises(el)
    p1 = fe.principal(avg)[:, 2]
    c0 = np.array(g["channel"]["axis_from_bottom"])
    rn = np.hypot(m.nodes[:, 0] - c0[0], m.nodes[:, 1] - c0[1])
    notch = rn <= NOTCH_R if notch_fn is None else notch_fn(m.nodes)
    in_patch = np.zeros(len(m.nodes), bool)
    in_patch[np.unique(lf.ravel())] = True
    # unaveraged peak in the notch: over elements with any node in the notch zone
    el_notch = notch[m.tets].any(1)
    i_n = np.where(notch)[0][np.argmax(vm[notch])]
    i_g = int(np.argmax(vm))
    i_np = np.where(notch & ~in_patch)[0][np.argmax(vm[notch & ~in_patch])]
    i_p1 = np.where(notch)[0][np.argmax(p1[notch])]
    fp_nodes = contains_xy(fp, m.nodes[:, 0], m.nodes[:, 1])
    # what carries the side load (reactions on the plate along s, N) and the strut's bearing pressure
    Rfin = K @ u - f
    Rs_fin = Rfin[2::3]
    act = cand[active]
    act_nodes = np.unique(act.ravel())
    Xa = m.nodes[act]
    a_area = 0.5 * np.linalg.norm(np.cross(Xa[:, 1] - Xa[:, 0], Xa[:, 2] - Xa[:, 0]), axis=1)
    share_f = np.zeros(len(m.nodes))
    np.add.at(share_f, act.ravel(), 1.0)
    p_face = np.array([(Rs_fin[fc] / np.maximum(share_f[fc], 1)).sum() for fc in act]) / np.maximum(a_area, 1e-12)
    spacer = dict(reaction_s_spacer_N=float(Rs_fin[act_nodes].sum()),
                  reaction_s_screw_N=float(Rs_fin[screw].sum()),
                  contact_area_mm2=float(a_area.sum()),
                  footprint_area_mm2=float(fp.area),
                  mean_pressure_MPa=float(Rs_fin[act_nodes].sum() / max(a_area.sum(), 1e-12)),
                  peak_face_pressure_MPa=float(p_face.max()) if len(p_face) else 0.0)
    res = dict(
        level=level, seat=seat, d_mm=d, support=support, material=material, side_N=side_N, x_N=x_N,
        n_nodes=int(len(m.nodes)), n_tets=int(len(m.tets)), dofs=int(3 * len(m.nodes)), mesh=m.info,
        h_zone_mm=H_ZONE0 / 2**level, contact_iters=it, contact_faces_active=int(active.sum()),
        contact_faces_total=int(len(cand)),
        vm_notch_peak_MPa=float(vm[i_n]), vm_notch_peak_at=m.nodes[i_n].round(4).tolist(),
        vm_notch_peak_in_patch=bool(in_patch[i_n]),
        vm_notch_peak_unaveraged_MPa=float(vm_el[el_notch].max()),
        vm_notch_outside_patch_MPa=float(vm[i_np]), vm_notch_outside_patch_at=m.nodes[i_np].round(4).tolist(),
        p1_notch_peak_MPa=float(p1[i_p1]), p1_notch_peak_at=m.nodes[i_p1].round(4).tolist(),
        vm_global_peak_MPa=float(vm[i_g]), vm_global_peak_at=m.nodes[i_g].round(4).tolist(),
        vm_at_spacer_footprint_max_MPa=float(vm[fp_nodes].max()),
        spacer=spacer, u_s_min_mm=float(u[2::3].min()), u_s_at_patch_mm=float(u[2::3][in_patch].min()),
        load_resultant_N=[float(f[0::3].sum()), float(f[2::3].sum())],
        solver=info, seconds=round(time.time() - t0, 1),
    )
    return res


def _job(args):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    level, side, x, seat, d, support, mat = args
    return solve_case(level, side, x, seat, d, support, mat)


def run(quick: bool = False, workers: int = 4) -> dict:
    loads = _str12_loads()
    levels = (0, 1) if quick else LEVELS
    finest = levels[-1]
    jobs = {}
    # convergence: E 35 and E 40 rear stop, both seats, nominal d, contact
    for lvl in levels:
        for case in ("E35_rear_stop", "E40_rear_stop"):
            for seat in ("channel_bottom", "no_sliding"):
                L = loads[case]
                jobs[f"conv|{case}|{seat}|L{lvl}"] = (lvl, L["side_N"], L["x_N"], seat, D_NOMINAL, "contact",
                                                      "7075-T6")
    # the other load cases: one direction check (full draw has the most different side / x ratio)
    for seat in ("channel_bottom", "no_sliding"):
        L = loads["E35_full_draw"]
        jobs[f"case|E35_full_draw|{seat}"] = (finest, L["side_N"], L["x_N"], seat, D_NOMINAL, "contact", "7075-T6")
    # sensitivities at level 1 (compared with the level-1 convergence row of the same case)
    L = loads["E40_rear_stop"]
    sl = 1 if finest >= 1 else 0
    for d in D_SENS:
        for seat in ("channel_bottom", "no_sliding"):
            jobs[f"d|{d}|{seat}"] = (sl, L["side_N"], L["x_N"], seat, d, "contact", "7075-T6")
    jobs["support|bonded"] = (sl, L["side_N"], L["x_N"], "no_sliding", D_NOMINAL, "bonded", "7075-T6")
    jobs["split|side_only"] = (sl, L["side_N"], 0.0, "no_sliding", D_NOMINAL, "contact", "7075-T6")
    jobs["split|x_only"] = (sl, 0.0, L["x_N"], "no_sliding", D_NOMINAL, "contact", "7075-T6")
    # identical jobs are solved once
    uniq = {}
    for k, a in jobs.items():
        uniq.setdefault(a, []).append(k)
    out = {}
    order = sorted(uniq, key=lambda a: -a[0])  # finest first: they take longest
    PARTIAL.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers) as ex, PARTIAL.open("a", encoding="utf-8") as fp:
        futs = {ex.submit(_job, a): a for a in order}
        from concurrent.futures import as_completed

        for fu in as_completed(futs):
            a = futs[fu]
            r = fu.result()
            for k in uniq[a]:
                out[k] = r
                fp.write(json.dumps({"key": k, "result": r}, default=float) + chr(10))
                fp.flush()
    return dict(loads=loads, results=out)


METRICS = ("vm_notch_peak_MPa", "vm_notch_outside_patch_MPa", "p1_notch_peak_MPa", "vm_at_spacer_footprint_max_MPa")


def summarise(raw: dict) -> dict:
    """Convergence table; every load case from the finest E 40 solve scaled by the load magnitude (linear, same
    direction within the side / x ratio spread, checked against the direct E 35 and full-draw solves); safety factors
    per material; fatigue for 7075 on the largest tensile principal stress."""
    r = raw["results"]
    loads = raw["loads"]
    levels = sorted({v["level"] for k, v in r.items() if k.startswith("conv|")})
    fin = levels[-1]
    conv = {}
    for case in ("E35_rear_stop", "E40_rear_stop"):
        for seat in ("channel_bottom", "no_sliding"):
            rows = [r[f"conv|{case}|{seat}|L{lv}"] for lv in levels]
            conv[f"{case}|{seat}"] = {m: [round(x[m], 1) for x in rows] for m in METRICS} | dict(
                dofs=[x["dofs"] for x in rows], h_zone_mm=[x["h_zone_mm"] for x in rows],
                layers=[x["mesh"]["n_layers"] for x in rows],
                peak_at=[x["vm_notch_peak_at"] for x in rows],
                change_last_halving_pct={m: round(100 * (rows[-1][m] / rows[-2][m] - 1), 1) for m in METRICS})

    def mag(L):
        return math.hypot(L["side_N"], L["x_N"])

    scaled = {}
    for seat in ("channel_bottom", "no_sliding"):
        ref = r[f"conv|E40_rear_stop|{seat}|L{fin}"]
        Lref = loads["E40_rear_stop"]
        for case, L in loads.items():
            k = mag(L) / mag(Lref)
            scaled[f"{case}|{seat}"] = {m: round(ref[m] * k, 1) for m in METRICS} | dict(
                side_N=round(L["side_N"], 1), x_N=round(L["x_N"], 1), scale=round(k, 4))
        # check of the scaling against direct solves at the finest level
        chk = {}
        for case, key in (("E35_rear_stop", f"conv|E35_rear_stop|{seat}|L{fin}"),
                          ("E35_full_draw", f"case|E35_full_draw|{seat}")):
            if key in r:
                chk[case] = {m: round(100 * (scaled[f"{case}|{seat}"][m] / r[key][m] - 1), 2) for m in METRICS}
        scaled[f"scaling_error_pct|{seat}"] = chk
    mats = {}
    for mat, y in YIELD.items():
        rows = {}
        for k, v in scaled.items():
            if k.startswith("scaling"):
                continue
            rows[k] = dict(SF_peak=round(y["Sy"] / v["vm_notch_peak_MPa"], 3),
                           SF_outside_patch=round(y["Sy"] / v["vm_notch_outside_patch_MPa"], 3))
        mats[mat] = dict(Sy=y["Sy"], src=y["src"], rows=rows,
                         passes_everywhere_on_peak=all(x["SF_peak"] >= 1 for x in rows.values()),
                         passes_everywhere_outside_patch=all(x["SF_outside_patch"] >= 1 for x in rows.values()))
    worst_p1 = max(v["p1_notch_peak_MPa"] for k, v in scaled.items() if not k.startswith("scaling"))
    sens = {k: {m: round(v[m], 1) for m in METRICS} | dict(level=v["level"], d_mm=v["d_mm"], seat=v["seat"],
                                                           support=v["support"], side_N=round(v["side_N"], 1),
                                                           x_N=round(v["x_N"], 1))
            for k, v in r.items() if k.split("|")[0] in ("d", "support", "split")}
    return dict(levels=levels, convergence=conv, cases_scaled_from_E40=scaled, materials=mats,
                sensitivity_level1=sens, fatigue_7075=fatigue_7075(worst_p1),
                deflection_u_s_min_mm=round(min(v["u_s_min_mm"] for v in r.values()), 4))


def fatigue_7075(peak_p1_MPa: float) -> dict:
    """R = 0 (each shot loads and unloads the notch). The verdict is "build": the build's one 7075-T6 fatigue value, 338
    MPa at 25 000 cycles (px2_twin/core/allowables.py). Beside it, as information only, the 1e5-cycle smooth-specimen
    Basquin model STR-16 and MID-BR used, with two mean-stress corrections. All constants assumed."""
    b = BASQUIN["7075-T6"]
    Su = YIELD["7075-T6"]["Su"]
    sar = b["sf"] * (2e5) ** b["b"]
    ka = SURFACE_KA_MACHINED[0] * Su ** SURFACE_KA_MACHINED[1]
    out = {"build": dict(smax_allow_MPa=FATIGUE_7075_25K_MPA, cycles=25000, SF=round(FATIGUE_7075_25K_MPA / peak_p1_MPa, 3))}
    for tag, s in (("smooth", sar), ("machined_ka", sar * ka)):
        smax_swt = math.sqrt(2.0) * s  # SWT: smax * sa = sar^2 with sa = smax / 2
        smax_good = 2.0 / (1.0 / s + 1.0 / Su)  # Goodman with sa = sm = smax / 2
        out[tag] = dict(sigma_ar_MPa=round(s, 1), smax_allow_SWT_MPa=round(smax_swt, 1),
                        smax_allow_Goodman_MPa=round(smax_good, 1),
                        SF_SWT=round(smax_swt / peak_p1_MPa, 3), SF_Goodman=round(smax_good / peak_p1_MPa, 3))
    out["ka"] = round(ka, 3)
    out["peak_max_principal_MPa"] = round(peak_p1_MPa, 1)
    out["src"] = b["src"] + "; Marin ka (Shigley, machined); SWT and Goodman mean-stress corrections"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--summarise-only", action="store_true",
                    help="recompute the summary from the existing JSON (or the partial jsonl) without solving")
    a = ap.parse_args(argv)
    if a.summarise_only:
        if OUT.exists():
            res = json.loads(OUT.read_text(encoding="utf-8"))
        else:
            res = dict(task="STR-16", loads=_str12_loads(), results={})
            for line in PARTIAL.read_text(encoding="utf-8").splitlines():
                j = json.loads(line)
                res["results"][j["key"]] = j["result"]
        res.pop("summary_error", None)
        res["summary"] = summarise(res)
        OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline=chr(10))
        print(json.dumps(res["summary"], indent=1)[:6000])
        return
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"  # one thread per worker process; at most `workers` processes (CPU rule, 2026-12-01)
    t0 = time.time()
    raw = run(a.quick, a.workers)
    res = dict(task="STR-16", provenance=dict(
        geometry="CAD: data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json (faces), C frame from "
                 "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json (CAD-11, merged)",
        loads="simulated: docs/strings/carriage_rear_stop_metrics.json (STR-12)",
        stresses="simulated (linear-elastic FE, this module)",
        materials="assumed (handbook)", load_patch="assumed (d, contact arc)",
        supports="CAD geometry (CAD-11 backing read); compression-only strut is a modelling choice"),
        model=__doc__, **raw)
    res["wall_s"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline=chr(10))
    try:
        res["summary"] = summarise(raw)
    except Exception as e:  # the raw results are already on disk
        res["summary_error"] = repr(e)
    OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")
    print(f"wrote {OUT} in {res['wall_s']} s")


if __name__ == "__main__":
    main()
