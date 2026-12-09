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

import fe_knob as K  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "fe_knob_results.json"
# Pending until the knob / ExtLimbClamp seat masks pass tools/fe/test_fe.py's field check (handoff Next steps 2):
# then point this back at data/fe_fields/manifest.d/FE-KNOB.json and run with export.
MANIFEST_D = HERE / "manifest_pending.json"
SRC = "FE-KNOB (docs/fe/knob/fe_knob.py)"
GAP_TOL = 15.0


def key(slot):
    """Job name (run_knob.py) -> Winder cache key, as the runner saved it in fe_knob_results.json."""
    for f in (OUT, HERE / "fe_knob_results_local.json"):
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


def knob_spots(slot, kind):
    r = fe.load(key(slot))
    f = r.fields()
    sp = K.spot_points(kind)
    surf = _surface_nodes(f)
    X = f["nodes"]
    rad = np.hypot(X[:, 0] - K.KX, X[:, 1] - K.KY)
    groove_m = surf & (rad > 5.9) & (X[:, 2] > 18.45) & (X[:, 2] < 21.55)
    g = ball_max(f, sp["groove"], 2.5, groove_m)
    # countersink: knob surface nodes on the cone r = z - 15.7, away from its two edges (z 18.9 bore, z 22 top)
    on_cone = surf & (np.abs(rad - (X[:, 2] - 15.7)) < 0.03) & (X[:, 2] > 19.3) & (X[:, 2] < 21.6)
    c = ball_max(f, sp["countersink"], 2.5, on_cone)
    # normal pressure on the seat: outward normal of the knob on the cone is (-r_hat, +z)/sqrt 2
    rh = np.stack([(X[:, 0] - K.KX) / np.maximum(rad, 1e-9), (X[:, 1] - K.KY) / np.maximum(rad, 1e-9),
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


def m6_spots(slot="m6_brace"):
    r = fe.load(key(slot))
    f = r.fields()
    X, S, vm = f["nodes"], np.asarray(f["stress"], float), f["vm"]
    d = K._d3("brace")
    syz, sxz = S[:, 4], S[:, 5]  # read_frd order xx yy zz xy yz zx
    tau = sxz * d[0] + syz * d[1]
    rad = np.hypot(X[:, 0] - K.KX, X[:, 1] - K.KY)
    out = dict(key=key(slot), peak_vm=round(float(r["peak_vm"]), 2), peak_at=[round(float(v), 3) for v in r["peak_at"]],
               converged=r.get("converged"), change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
               eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"))
    sec = []
    for z in (18.1, 18.3, 18.5):
        m = (np.abs(X[:, 2] - z) < 0.06) & (rad < 3.01)
        if m.any():
            sec.append(dict(z=z, n=int(m.sum()), tau_max=round(float(np.abs(tau[m]).max()), 2),
                            tau_mean_centre=round(float(np.abs(tau[m & (rad < 0.8)]).mean()) if (m & (rad < 0.8)).any() else None, 2),
                            vm_max=round(float(vm[m].max()), 2)))
    out["sections"] = sec
    return out


def bush_spots(slot):
    r = fe.load(key(slot))
    return dict(key=key(slot), peak_vm=round(float(r["peak_vm"]), 2), peak_at=[round(float(v), 3) for v in r["peak_at"]],
                converged=r.get("converged"), change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
                eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"),
                per_fix={k: v.get("pct_of_applied") for k, v in ((r.get("reaction_audit") or {}).get("per_fix") or {}).items()})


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
        ("m6_screw_shear", "M6 shank shear at the ear face (z 18.3)",
         next(s["tau_max"] for s in m6["sections"] if s["z"] == 18.3),
         "hand: 4/3 F/A on the minor dia 4.773; FE: shank (unthreaded, d 6.0) max shear along the cable at z 18.3"),
        ("m6_screw_no_preload", "M6 shank von Mises at the ear face (z 18.3)",
         next(s["vm_max"] for s in m6["sections"] if s["z"] == 18.3),
         "hand: no preload, cantilever 2.5 from the ear face (upper bound); FE: head bonded in the knob seat, "
         "shank held in the ear (clamped joint), von Mises at 0.4 mm above the ear face"),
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


def _seat_rim(s):
    """The knob top face at the rim of the rigid bonded head seat: a modelling edge (decision 2), masked in every
    knob field whatever its own two-density result (brace -7.1 %, rear -0.6 %)."""
    return [{"where": "knob top face at the rim of the rigid M6 head seat (r 6.3-6.7, z 22)", "at_B": s["peak_at"],
             "radius_mm": 0.8, "values_MPa": [p for p in (s.get("peaks_by_pass") or [])],
             "note": "edge of the rigid bonded seat that stands for the steel head (decision 2): a modelling edge, "
                     "not a finite stress; brace two-density -7.1 % (not converged)"}]


def manifest(res):
    E = []
    kb, kr = res["knob"]["brace_fine"], res["knob"]["rear"]
    knob_common = dict(part="CableKnob#1", body=0, allowable_MPa=276.0, allowable_name="6061-T6 Sy 276 MPa (rows.json)",
                       mirror_parts=["CableKnob#2"], display_mesh=False)
    src_lin = "FE reference load 1000 N; Ts_N from the twin timeline"
    E.append(dict(knob_common, fe_key=kr["key"], load_case="latched_rear_knob", case_group="latched",
                  load="Ts 1000 N reference along the rear-stop cable direction of knob (b) (0.9213, 0.3889), cord "
                       "bearing on the groove; M6 head as a rigid bonded seat, underside on the ear (preloaded joint)",
                  source=f"{SRC}, knob_rear", scaling=_lin("Ts_N", K.F_REF, src_lin, "linear elastic: scales with Ts"),
                  not_converged=_seat_rim(kr)))
    for grp, lc in (("shot_peak", "shot_peak_brace_knob"), ("dry_fire", "dry_fire_brace_knob")):
        E.append(dict(knob_common, fe_key=kb["key"], load_case=lc, case_group=grp,
                      load="Ts 1000 N reference along the brace cable direction of knob (b) (0.7533, 0.6577), cord "
                           "bearing on the groove; M6 head as a rigid bonded seat, underside on the ear (preloaded joint)",
                      source=f"{SRC}, knob_brace_fine", scaling=_lin("Ts_N", K.F_REF, src_lin,
                                                                      "linear elastic: scales with Ts; dry fire above "
                                                                      "u 1 is past yield (valid_u_max)"),
                      not_converged=_seat_rim(res["knob"]["brace_coarse"])))
    b = res["bush"]["pull45"]
    E.append(dict(part="EccentricBush#1", body=0, fe_key=b["key"], load_case="trigger_overtravel_45N_bush",
                  case_group="shot_peak", mirror_parts=["EccentricBush#2"], display_mesh=False,
                  load="safety-stop bolt on the bore at the 45 N trigger-pull cap: 200 N on the bolt, 100 N per bush "
                       "(TRIG-HW s2), cosine bearing along z; outer surface held radially in the OutPlateV2 hole",
                  allowable_MPa=503.0, allowable_name="7075-T6 Sy 503 MPa (rows.json)", source=f"{SRC}, bush_pull45",
                  scaling={"mode": "none", "note": "the bolt load has no twin channel (trigger pull force): baked at "
                                                    "the 45 N pull cap; the 150 N yank is 3.335 x (handoff)"},
                  not_converged=_nc(b, "bush bore edge")))
    e = res["ext"]
    E.append(dict(part="ExtLimbClamp#1", body=0, fe_key=e["key"], load_case="shot_peak_154gr_E40_extclamp",
                  case_group="shot_peak", display_mesh=False,
                  mirror_parts=["MirrorExtLimbClamp#1", {"part": "ExtLimbClamp#2", "mirror_y": False, "mirror_z": 23.317206},
                                {"part": "MirrorExtLimbClamp#2", "mirror_y": True, "mirror_z": 23.317206}],
                  load="6X25 axle pin pressed into the half bore with 1844.5 N (FE-BOW 3-body assembly 7d844d7b306c3121 "
                       "at clamp_N 1985 N, 154 gr E40 (c)), cosine bearing; held at the two M3 countersunk screw seats",
                  allowable_MPa=503.0, allowable_name="7075-T6 Sy 503 MPa (rows.json)", source=f"{SRC}, extclamp_shot",
                  scaling=_lin("clamp_N", K.EXT_CLAMP_N, "FE-BOW clamp_N 1985 N (154 gr E40 (c) brace)",
                               "linear elastic: bore force / clamp_N = 0.929 from FE-BOW's contact assembly (assumed constant)"),
                  not_converged=_nc(e, "M3 seat edge")))
    MANIFEST_D.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_D.write_text(json.dumps({"entries": E}, indent=1), encoding="utf-8", newline="\n")
    return E


def main(export=True):
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"task": "FE-KNOB", "solves": {}}
    res["knob"] = {"brace_coarse": knob_spots("knob_brace_coarse", "brace"),
                   "brace_fine": knob_spots("knob_brace_fine", "brace"),
                   "rear": knob_spots("knob_rear", "rear")}
    c, fn = res["knob"]["brace_coarse"], res["knob"]["brace_fine"]
    res["knob"]["two_density"] = {k: dict(coarse=c[k], fine=fn[k], change_pct=round(100 * (fn[k] - c[k]) / c[k], 2))
                                  for k in ("groove_vm", "countersink_vm", "countersink_pressure")}
    try:
        res["m6"] = m6_spots()
    except KeyError:
        res["m6"] = None  # M6 solve not done yet (handoff: Next steps)
    res["table"] = table(res)
    res["bush"] = {"yank150": bush_spots("bush_yank"), "pull45": bush_spots("bush_pull45")}
    for b in res["bush"].values():
        b["not_converged_note"] = "rim-notch corner (TRIG-HW 1.0 x 0.8 notches, sharp CAD corner): grows with refinement"
    res["ext"] = bush_spots("extclamp_shot")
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
