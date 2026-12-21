"""FE-KNOB post-processing, no solving: spots from the cached Winder solves, two-density checks, the spot table against
the hand rows (px2_twin/effort/rows.json), docs/fe/knob/fe_knob_results.json, manifest.d/FE-KNOB.json, export-all.

Usage: python docs/fe/knob/export_knob.py [--no-export]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))

import fe_knob as K  # noqa: E402
from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "fe_knob_results.json"
MANIFEST_D = REPO / "data" / "fe_fields" / "manifest.d" / "FE-KNOB.json"
SRC = "FE-KNOB (docs/fe/knob/fe_knob.py)"
GAP_TOL = 15.0


def key(slot):
    """Job name (run_knob.py) -> cache key, as the runner saved it: the msi file first (every current solve ran
    there, decision 7); fe_knob_results.json's own "solves" keeps the first, discarded Winder knob runs."""
    for f in (HERE / "fe_knob_results_local.json", OUT):
        if f.exists():
            s = json.loads(f.read_text(encoding="utf-8"))["solves"]
            if slot in s:
                return s[slot]["key"]
    raise KeyError(slot)


def _nodes_body(f, b):
    nb = np.full(len(f["nodes"]), -1)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    return nb == b


def _surface_nodes(f, b=0):
    from tools.fe.twin import fe_surface
    _, ids = fe_surface(f["tets"][f["body"] == b], full=True)
    m = np.zeros(len(f["nodes"]), bool)
    m[ids] = True
    return m


def ball_max(f, centre, r, extra=None):
    X, vm = f["nodes"], f["vm"]
    m = np.linalg.norm(X - np.asarray(centre), axis=1) <= r
    if extra is not None:
        m &= extra
    i = int(np.argmax(np.where(m, vm, -1)))
    return float(vm[i]), X[i].tolist(), int(m.sum())


def sig_n(S, n):
    """normal stress n.S.n; S rows [xx, yy, zz, xy, yz, zx] (tools/fe read_frd order)."""
    sxx, syy, szz, sxy, syz, sxz = S.T
    nx, ny, nz = n.T
    return (sxx * nx * nx + syy * ny * ny + szz * nz * nz + 2 * sxy * nx * ny + 2 * sxz * nx * nz + 2 * syz * ny * nz)


def knob_spots(slot, kind, part="CableKnob#1"):
    r = fe.load(key(slot))
    f = r.fields()
    cx, cy = K.KNOB_AXES[part]
    dx, dy = K.DIRS[kind]
    sp = K.spot_points(kind, cx, cy, (dx, dy if cy > 0 else -dy))
    surf = _surface_nodes(f)
    X = f["nodes"]
    rad = np.hypot(X[:, 0] - cx, X[:, 1] - cy)
    groove_m = surf & (rad > 5.9) & (X[:, 2] > 18.45) & (X[:, 2] < 21.55)
    g = ball_max(f, sp["groove"], 2.5, groove_m)
    # countersink: knob surface nodes on the cone r = z - 15.7, away from its two edges (z 18.9 bore, z 22 top)
    on_cone = surf & (np.abs(rad - (X[:, 2] - 15.7)) < 0.03) & (X[:, 2] > 19.3) & (X[:, 2] < 21.6)
    c = ball_max(f, sp["countersink"], 2.5, on_cone)
    # normal pressure on the seat: outward normal of the knob on the cone is (-r_hat, +z)/sqrt 2
    rh = np.stack([(X[:, 0] - cx) / np.maximum(rad, 1e-9), (X[:, 1] - cy) / np.maximum(rad, 1e-9),
                   np.zeros(len(X))], 1)
    n = (-rh + np.array([0, 0, 1.0])) / np.sqrt(2)
    sn = sig_n(np.asarray(f["stress"], float), n)
    # seat pressure at the bearing centre: mean over the cone nodes within 0.7 mm of the spot (single surface nodes
    # are noisy on C3D10 corner / mid-side pairs; the patch mean passes the two-density check)
    patch = on_cone & (np.linalg.norm(X - np.asarray(sp["countersink"]), axis=1) < 0.7)
    pc = float(-sn[patch].mean())
    # sharp edges (fixed seat edges) for not_converged bookkeeping: global peak
    return dict(key=key(slot), groove_vm=round(g[0], 2), groove_at=[round(v, 3) for v in g[1]],
                countersink_vm=round(c[0], 2), countersink_at=[round(v, 3) for v in c[1]],
                countersink_pressure=round(pc, 2), peak_vm=round(float(r["peak_vm"]), 2),
                peak_at=[round(float(v), 3) for v in r["peak_at"]], converged=r.get("converged"),
                change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
                eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"), n_nodes=len(X))


A_MINOR = np.pi / 4 * 4.773 ** 2  # mm2, M6 minor diameter (the hand rows' section)
W_MINOR = np.pi / 32 * 4.773 ** 3  # mm3
Z_EAR = 18.0  # ear face (knob underside), the hand rows' section


def m6_spots(slot="m6_brace"):
    """M6: the model's shank is smooth d 6.0 and its corners are sharp (underhead z 18.7, the rigid ear hold edge
    z 17.9): local peaks there are singular and the thread is not modelled, so no FE point stress is quoted. What the
    FE gives is the load path: the section resultants (shear V, axial N, moment M) integrated over the shank at
    z 18.1 / 18.3 / 18.5 (exact by equilibrium, insensitive to the corners), carried to the ear face, then put on the
    hand rows' threaded section (minor dia 4.773): sigma = N/A + M/W, tau = 4/3 V/A, vM = sqrt(sigma^2 + 3 tau^2)."""
    from tools.fe.twin import interpolate
    r = fe.load(key(slot))
    f = r.fields()
    X, S = f["nodes"], np.asarray(f["stress"], float)
    out = dict(key=key(slot), peak_vm=round(float(r["peak_vm"]), 2), peak_at=[round(float(v), 3) for v in r["peak_at"]],
               converged=r.get("converged"), change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
               eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"), wedge=K.WEDGE)
    g = np.linspace(-3.0, 3.0, 121)
    xx, yy = np.meshgrid(g, g)
    m = xx ** 2 + yy ** 2 <= 2.98 ** 2
    dA = (g[1] - g[0]) ** 2
    sec = []
    for z in (18.1, 18.3, 18.5):
        Q = np.stack([K.KX + xx[m], K.KY + yy[m], np.full(m.sum(), z)], 1)
        s_, _ = interpolate(X, f["tets"], S, Q)
        sxx, syy, szz, sxy, syz, szx = s_.T   # read_frd order xx yy zz xy yz zx
        V = np.array([szx.sum(), syz.sum()]) * dA
        N = float(szz.sum() * dA)
        rel = Q - [K.KX, K.KY, z]
        M = np.array([(rel[:, 1] * szz).sum(), -(rel[:, 0] * szz).sum()]) * dA
        sec.append(dict(z=z, V_N=round(float(np.hypot(*V)), 1), N_N=round(N, 1), M_Nmm=round(float(np.hypot(*M)), 1)))
    # exact resultants at the ear face by statics from the applied nodal loads (*CLOAD of the final mesh); the section
    # integration above checks them (it reads a few % low: the 2.98 mm sampling disc misses the outer skin)
    inp = next(Path(r.dir).glob("*.inp"))
    txt = inp.read_text(encoding="utf-8")
    nid, xyz = [], []
    for ln in txt.split("NSET=NALL" + chr(10), 1)[1].split("*", 1)[0].strip().splitlines():
        v = ln.split(",")
        nid.append(int(v[0]))
        xyz.append([float(t) for t in v[1:4]])
    pos = {n: i for i, n in enumerate(nid)}
    xyz = np.array(xyz)
    Fn = {}
    for ln in txt.split("*CLOAD" + chr(10), 1)[1].split("*", 1)[0].strip().splitlines():
        n_, dof, v = ln.split(",")
        Fn.setdefault(int(n_), np.zeros(3))[int(dof) - 1] += float(v)
    P = xyz[[pos[n_] for n_ in Fn]]
    Fv = np.array(list(Fn.values()))
    o = np.array([K.KX, K.KY, Z_EAR])
    Mv = np.cross(P - o, Fv).sum(0)
    Ft = Fv.sum(0)
    V0, N0, M0 = float(np.hypot(Ft[0], Ft[1])), float(Ft[2]), float(np.hypot(Mv[0], Mv[1]))
    for sct in sec:   # statics at each section, for the check
        Ms = np.cross(P - [K.KX, K.KY, sct["z"]], Fv).sum(0)
        sct["M_statics_Nmm"] = round(float(np.hypot(Ms[0], Ms[1])), 1)
        sct["M_check_pct"] = round(100 * (sct["M_Nmm"] / sct["M_statics_Nmm"] - 1), 2)
        sct["N_check_pct"] = round(100 * (sct["N_N"] / N0 - 1), 2)
        sct["V_check_pct"] = round(100 * (sct["V_N"] / V0 - 1), 2)
    zc = float((P[:, 2] * (Fv[:, :2] @ (Ft[:2] / V0))).sum() / V0)
    sig = abs(N0) / A_MINOR + M0 / W_MINOR
    tau = 4.0 / 3.0 * V0 / A_MINOR
    sig_lat = (zc - Z_EAR) * V0 / W_MINOR   # lateral load alone (no wedge), FE load centroid
    out.update(sections=sec, M_ear_Nmm=round(M0, 1), V_ear_N=round(V0, 2), N_ear_N=round(N0, 2),
               lateral_centroid_z=round(zc, 3), arm_lateral_mm=round(zc - Z_EAR, 3), arm_equiv_mm=round(M0 / V0, 3),
               tau_minor=round(tau, 2), sigma_minor=round(sig, 2),
               vm_minor=round(float(np.sqrt(sig ** 2 + 3 * tau ** 2)), 2),
               vm_minor_no_wedge=round(float(np.sqrt(sig_lat ** 2 + 3 * tau ** 2)), 2))
    return out


def bush_spots(slot):
    r = fe.load(key(slot))
    return dict(key=key(slot), peak_vm=round(float(r["peak_vm"]), 2), peak_at=[round(float(v), 3) for v in r["peak_at"]],
                converged=r.get("converged"), change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
                eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"),
                per_fix={k: v.get("pct_of_applied") for k, v in ((r.get("reaction_audit") or {}).get("per_fix") or {}).items()})


def ext_bore_edge(k_coarse, k_fine):
    """ExtLimbClamp governing spot outside the rigid M3 seats (K.EXT_BORE_EDGE, the half-bore edge at the end face):
    max surface von Mises within 0.5 mm of it on the base mesh (h 0.5) and the refined one (h 0.2): two-density."""
    out = {}
    for tag, k in (("coarse_h0.5", k_coarse), ("fine_h0.2", k_fine)):
        f = fe.load(k).fields()
        surf = _surface_nodes(f)
        v, at, n = ball_max(f, K.EXT_BORE_EDGE, 0.5, surf)
        out[tag] = dict(key=k, vm=round(v, 2), at=[round(x, 3) for x in at], n=n)
    a, b = out["coarse_h0.5"]["vm"], out["fine_h0.2"]["vm"]
    out["change_pct"] = round(100 * (b - a) / b, 2)
    return out


def rows():
    d = json.loads((REPO / "px2_twin" / "effort" / "rows.json").read_text(encoding="utf-8"))
    return {r["id"]: r for r in d["rows"]}


def table(res):
    R = rows()
    kb = res["knob"]["brace_fine"]
    m6 = res.get("m6")
    out = []
    # FE values at F_REF, scaled to each Ts (linear); hand = k * Ts
    spots = [
        ("cableknob_groove", "groove von Mises at the cable contact", kb["groove_vm"],
         "hand is the mean cord pressure 2T/(D d) with T = Ts; FE is von Mises under the cosine cord bearing"),
        ("cableknob_countersink", "countersink seat normal pressure", kb["countersink_pressure"],
         "hand: cos-peak bearing on 35.2 mm2 projected; FE: normal stress on the rigid bonded seat (preloaded head)"),
    ] + ([] if not m6 else [
        ("m6_screw_shear", "M6 shear 4/3 V/A on the minor dia at the ear face, V from the FE section resultant",
         m6["tau_minor"],
         "hand: 4/3 Ts/A on the minor dia 4.773; FE: the same formula with the shank shear resultant the FE carries "
         "across the ear face (all of Ts: no friction in the loose-screw model)"),
        ("m6_screw_no_preload", "M6 von Mises on the minor dia at the ear face from the FE section resultants",
         m6["vm_minor"],
         "GAP: the hand row has the lateral Ts on a 2.5 mm arm only. A loose countersunk head is wedged up by its cone: "
         "frictionless, the cone pushes back 4/pi Ts axially on its loaded side, about 3.6 mm off the axis; that "
         "tension and its moment take the ear-face moment from 2.34 Ts (lateral, FE load centroid) to 6.97 Ts. "
         f"Lateral load alone the same FE gives {m6['vm_minor_no_wedge']:.0f} MPa per kN (0.95 x hand). Upper bound "
         "of a screw with no preload and no friction; with the required preload the head does not wedge (row "
         "m6_screw_shear governs)"),
    ])
    for rid, what, fe_ref, note in spots:
        row = R[rid]
        for case, (ts, _kind, grp, src) in K.TS.items():
            fe_v = fe_ref * ts / K.F_REF
            hand = row["k"] * ts
            out.append(dict(row=rid, spot=what, case=case, case_group=grp, Ts_N=ts, fe_MPa=round(fe_v, 1),
                            hand_MPa=round(hand, 1), ratio=round(fe_v / hand, 3), allowable_MPa=row["allowable"],
                            margin_fe=round(row["allowable"] / fe_v, 2), gap_over_15pct=abs(fe_v / hand - 1) * 100 > GAP_TOL,
                            note=note))
    return out


def _lin(channel, ref, src, note):
    return {"mode": "linear", "channel": channel, "ref_load_N": float(ref), "ref_source": src, "ratio_check": None,
            "valid_u_max": 1.0, "note": note}


def _nc(s, label):
    """A solve whose own two-density check failed: its peak is a sharp corner, masked, never quoted."""
    if s.get("converged") is not False:
        return []
    return [{"where": f"{label} (two-density change {s['change_pct']:.1f} %)", "at_B": s["peak_at"], "radius_mm": 0.8,
             "values_MPa": [p for p in (s.get("peaks_by_pass") or [])],
             "note": "sharp edge at a fixed (rigid) seat boundary or a CAD corner: grows with refinement, not a finite stress"}]


def _seat_rim(part, values):
    """Both edges of the rigid bonded head seat (decision 2), all round: the top rim (r 6.3, z 22: brace two-density
    -7.1 %, not converged) and the bottom edge where the cone meets the bore (r 3.2, z 18.9). Modelling edges of the
    rigid seat that stands for the steel head, masked in every knob field, never quoted (balls along each ring)."""
    cx, cy = K.KNOB_AXES[part]
    out = []
    for r0, z0, rad, n, what in ((6.4, 22.0, 0.75, 40, "top rim (r 6.3, z 22)"),
                                 (3.2, 18.9, 0.6, 24, "bottom edge at the bore (r 3.2, z 18.9)")):
        for k in range(n):
            a = 2 * np.pi * k / n
            out.append({"where": f"knob, rigid M6 head seat {what}, {np.degrees(a):.0f} deg",
                        "at_B": [round(cx + r0 * np.cos(a), 4), round(cy + r0 * np.sin(a), 4), z0], "radius_mm": rad,
                        "values_MPa": values,
                        "note": "edge of the rigid bonded seat that stands for the steel head (decision 2): a modelling "
                                "edge, not a finite stress (revolved-profile brace two-density -7.1 %)"})
    return out


def _bush_notches(values):
    """EccentricBush#1: the four floor / wall edges of its two rim notches (y 11.7 .. 12.5): sharp CAD corners
    (two-density +26 / +28 %), balls along each edge and up the wall at the bore and at the held outer face (where
    the wall meets the rigid hold: a modelling edge)."""
    lines = [((-221.673, 5.109), (-220.018, 4.991)), ((-221.488, 7.703), (-219.833, 7.585)),
             ((-224.705, 5.326), (-225.351, 4.369)), ((-224.520, 7.919), (-225.313, 8.673))]
    out = []
    for (bx, bz), (ox, oz) in lines:
        pts = [(bx, 11.7, bz), ((bx + ox) / 2, 11.7, (bz + oz) / 2), (ox, 11.7, oz), (bx, 12.1, bz), (bx, 12.5, bz),
               (ox, 12.1, oz), (ox, 12.5, oz)]   # + the wall's outer edge on the held outer face
        for p in pts:
            out.append({"where": "EccentricBush rim notch edge (sharp CAD corner)", "at_B": list(p), "radius_mm": 0.9,
                        "values_MPa": values, "note": "notch floor / wall edge: grows with refinement (+26 to +28 %)"})
    return out


def _ext_seats(values):
    """ExtLimbClamp: each M3 countersunk seat held rigid (the screw head, decision 6): the cone and a 1 mm band past
    its rim (R 3.2 + 1.0) carry the rigid-edge effect (twin vertex 150 MPa on the rim): masked, never quoted."""
    import bow_geom as BG
    return [{"where": f"ExtLimbClamp rigid M3 seat (clamp x {x})", "at_B": np.round(BG.clamp_to_B([x, -13.6, -13.0]), 4).tolist(),
             "radius_mm": K.EXT_SEAT_MASK_R, "values_MPa": values,
             "note": "rim of a rigid held seat: a modelling edge (118.3 MPa FE node 0.24 mm past the rim, 150 MPa twin "
                     "vertex on it)"} for x in (3.493, 16.507)]


HELD_FILE = HERE / "manifest_pending.json"
EXT_HELD_REASON = (
    "ExtLimbClamp field fails tools/fe's field check: outside the rigid M3 seats (masked, R 4.2) only 9 twin vertices "
    "above 0.2 x peak coincide with FE nodes (needs 20): the twin mesh is coarse (edge median 0.94 mm, up to 8 mm) and "
    "its edge vertices are not FE nodes after re-parametrisation. Seat-rim-only masks give 19 points but the peak "
    "check -33 %; the twin triangles kept as the FE surface give garbage (bore edge 255 vs 83 MPa). Registering it "
    "needs Gabriel's 'approximate' tag (DESIGN_LOCK 3) or a finer twin mesh of the part.")


def manifest(res):
    E, HELD = [], []
    src_lin = "FE reference load 1000 N; Ts_N from the twin timeline"
    seat_vals = [res["knob"]["brace_coarse"]["peak_vm"], res["knob"]["brace_fine"]["peak_vm"]]  # rim, h 0.35 both
    for part in ("CableKnob#1", "CableKnob#2"):
        n = part[-1]
        tb, tr = res["knob_twin"][f"brace_{n}"], res["knob_twin"][f"rear_{n}"]
        common = dict(part=part, body=0, allowable_MPa=SY_7075_MPA, allowable_name="7075-T6 Sy 460 MPa (rows.json)",
                      display_mesh=False, not_converged=_seat_rim(part, seat_vals))
        sgn = "" if n == "1" else "-"
        E.append(dict(common, fe_key=tr["key"], load_case="latched_rear_knob", case_group="latched",
                      load=f"Ts 1000 N reference along the rear-stop cable direction of knob (b) (0.9213, {sgn}0.3889), "
                           "cord bearing on the groove; M6 head as a rigid bonded seat, underside on the ear (preloaded "
                           "joint); solved on the twin's own knob mesh (decision 9)",
                      source=f"{SRC}, knobtwin_rear_{n}", scaling=_lin("Ts_N", K.F_REF, src_lin, "linear elastic: scales with Ts")))
        for grp, lc in (("shot_peak", "shot_peak_brace_knob"), ("dry_fire", "dry_fire_brace_knob")):
            E.append(dict(common, fe_key=tb["key"], load_case=lc, case_group=grp,
                          load=f"Ts 1000 N reference along the brace cable direction of knob (b) (0.7533, {sgn}0.6577), "
                               "cord bearing on the groove; M6 head as a rigid bonded seat, underside on the ear "
                               "(preloaded joint); solved on the twin's own knob mesh (decision 9)",
                          source=f"{SRC}, knobtwin_brace_{n}",
                          scaling=_lin("Ts_N", K.F_REF, src_lin, "linear elastic: scales with Ts; dry fire above u 1 "
                                                                 "is past yield (valid_u_max)")))
    b = res["bush"]["pull45"]
    E.append(dict(part="EccentricBush#1", body=0, fe_key=b["key"], load_case="trigger_overtravel_45N_bush",
                  case_group="shot_peak", mirror_parts=["EccentricBush#2"], display_mesh=False,
                  load="safety-stop bolt on the bore at the 45 N trigger-pull cap: 200 N on the bolt, 100 N per bush "
                       "(TRIG-HW s2), cosine bearing along z; outer surface held in the OutPlateV2 hole",
                  allowable_MPa=SY_7075_MPA, allowable_name="7075-T6 Sy 460 MPa (rows.json)", source=f"{SRC}, bush_pull45",
                  scaling={"mode": "none", "note": "the bolt load has no twin channel (trigger pull force): baked at "
                                                    "the 45 N pull cap; the 150 N yank is 3.335 x (handoff)"},
                  not_converged=_bush_notches([p["vm"] for p in (b.get("peaks_by_pass") or [])]),
                  # the governing unmasked peak lies inside the notch floor face, 0.32 mm from the nearest twin vertex
                  # (the twin has vertices only on its edges): carried onto that vertex, never lowered (FE-CAM opt-in)
                  peak_to_nearest_vertex=True))
    e = res["ext"]
    HELD.append(dict(part="ExtLimbClamp#1", body=0, fe_key=e["key"], load_case="shot_peak_154gr_E40_extclamp",
                  case_group="shot_peak", display_mesh=False,
                  mirror_parts=["MirrorExtLimbClamp#1", {"part": "ExtLimbClamp#2", "mirror_y": False, "mirror_z": 23.317206},
                                {"part": "MirrorExtLimbClamp#2", "mirror_y": True, "mirror_z": 23.317206}],
                  load="6X25 axle pin pressed into the half bore with 1844.5 N (FE-BOW 3-body assembly 7d844d7b306c3121 "
                       "at clamp_N 1985 N, 154 gr E40 (c)), cosine bearing; held at the two M3 countersunk screw seats",
                  allowable_MPa=SY_7075_MPA, allowable_name="7075-T6 Sy 460 MPa (rows.json)", source=f"{SRC}, extclamp_shot",
                  scaling=_lin("clamp_N", K.EXT_CLAMP_N, "FE-BOW clamp_N 1985 N (154 gr E40 (c) brace)",
                               "linear elastic: bore force / clamp_N = 0.929 from FE-BOW's contact assembly (assumed constant)"),
                  not_converged=_ext_seats([p["vm"] for p in (e.get("peaks_by_pass") or [])])))
    MANIFEST_D.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_D.write_text(json.dumps({"entries": E}, indent=1), encoding="utf-8", newline="\n")
    # held back (DESIGN_LOCK 3: a field that fails its accuracy check enters the twin only by Gabriel's decision):
    # ExtLimbClamp shows 9 coinciding stressed twin vertices outside the rigid M3 seats, the check needs 20 (handoff)
    HELD_FILE.write_text(json.dumps({"entries": HELD, "reason": EXT_HELD_REASON}, indent=1), encoding="utf-8",
                         newline="\n")
    return E


def main(export=True):
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    loc = json.loads((HERE / "fe_knob_results_local.json").read_text(encoding="utf-8"))["solves"]
    # the solves the results stand on (all on msi); every earlier run is kept under "discarded" with its reason
    use = ["knob_brace_coarse", "knob_brace_fine", "knob_rear", "knobtwin_brace_1", "knobtwin_rear_1",
           "knobtwin_brace_2", "knobtwin_rear_2", "m6_brace", "bush_yank", "bush_pull45", "extclamp_shot",
           "extclamp_bore_edge"]
    res = {"task": "FE-KNOB", "solves": {k: loc[k] for k in use}}
    res["discarded"] = dict(old.get("discarded") or {})
    for k, v in (old.get("solves") or {}).items():
        if v["key"] not in {s_["key"] for s_ in res["solves"].values()}:
            res["discarded"][v["key"]] = dict(slot=k, name=v.get("name"), reason=(
                "groove selector sliced z uniformly: its edge slices took the outer lips (26 % of the cable load "
                "outside the groove, decision 10)" if k.startswith("knob") else "superseded"))
    res["discarded"].update({
        "120ead57d19d763b": dict(slot="m6_brace", reason="M6 bearing selector reached the head top and rim (box "
                                                          "widened by tol): spurious couple, section moment 2x statics"),
        "b75fdce7d0a3342f": dict(slot="knobtwin_brace_1", reason="h_spot 0.12: 3.95 GB, over the 3 GB cap"),
        "dce3d3743a8944e3": dict(reason="selector overlap (first session)"),
        "a99c29ac0a2407fc": dict(reason="selector overlap (first session)"),
        "4d93918220069adf": dict(reason="bush stabilizer leak 6.2 % (decision 5)"),
        "a19283c20f083268": dict(reason="bush stabilizer leak (decision 5)")})
    res["not_converged_no_field"] = {
        "m6_brace": "sharp underhead corner (z 18.7) and the rigid ear-hold edge (z 17.9), thread not modelled: no "
                    "point stress quoted; the table uses the section resultants (exact by statics)",
        "bush_yank": "rim-notch corner of the 150 N yank check: the field is the 45 N case (same corners masked); "
                     "not quoted"}
    res["knob"] = {"brace_coarse": knob_spots("knob_brace_coarse", "brace"),
                   "brace_fine": knob_spots("knob_brace_fine", "brace"),
                   "rear": knob_spots("knob_rear", "rear")}
    c, fn = res["knob"]["brace_coarse"], res["knob"]["brace_fine"]
    res["knob"]["two_density"] = {k: dict(coarse=c[k], fine=fn[k], change_pct=round(100 * (fn[k] - c[k]) / c[k], 2))
                                  for k in ("groove_vm", "countersink_vm", "countersink_pressure")}
    res["knob_twin"] = {}
    for n in ("1", "2"):
        for kind in ("brace", "rear"):
            t = knob_spots(f"knobtwin_{kind}_{n}", kind, f"CableKnob#{n}")
            t["groove_vs_revolved_pct"] = round(100 * (t["groove_vm"] / res["knob"]["brace_fine" if kind == "brace" else "rear"]["groove_vm"] - 1), 2)
            res["knob_twin"][f"{kind}_{n}"] = t
    try:
        res["m6"] = m6_spots()
    except KeyError:
        res["m6"] = None  # M6 solve not done yet (handoff: Next steps)
    res["table"] = table(res)
    res["bush"] = {"yank150": bush_spots("bush_yank"), "pull45": bush_spots("bush_pull45")}
    for b in res["bush"].values():
        b["not_converged_note"] = "rim-notch corner (TRIG-HW 1.0 x 0.8 notches, sharp CAD corner): grows with refinement"
    res["ext"] = bush_spots("extclamp_shot")
    res["ext_bore_edge"] = ext_bore_edge(res["ext"]["key"], key("extclamp_bore_edge"))
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: res["knob"][k] for k in ("two_density",)}, indent=1))

    for t in res["table"]:
        if t["case"] in ("shot154_E40_b", "dry_EA1200_bal04"):
            print(t["row"], t["case"], t["fe_MPa"], t["hand_MPa"], t["ratio"], t["margin_fe"])
    manifest(res)
    if export:
        import subprocess
        subprocess.run([sys.executable, "-m", "tools.fe", "export-all"], cwd=str(REPO), check=True)
    return res


if __name__ == "__main__":
    main(export="--export" in sys.argv)
