"""SEAR-7075D: 2D FE of one trigger half with the R3 hook (CalculiX through tools/fe), converged at the peaks.

Model: plane-stress slab (T_SLAB thick, Z held on one face) of TriggerLeft's outer-face outline (hw_geom, CAD-D3 read-back,
5.25 mm per half) united with this task's hook body (hook.json: backing R_f..R_o and the belly; the 1.75 mm lips are
left out, so the channel floor carries the load alone: conservative; the channel ends keep the R1.0 of the
Ø2 end mill). Each half takes half the bush force (the two
halves are joined by the release block, the pivot pin and the screws; symmetric). Load: the bush force through the
liner onto the channel floor at R_f, as a bearing (cosine) patch +-6 deg about the contact direction, radial from the
trigger pivot (the force passes through the pivot); two contact positions, the ends of the impact window:
psi -18.2 deg (trigger at 2.0 deg, contact start) and -13.5 deg (trigger at 5.0 deg, deepest). Hold: trigger pivot bore
as a rigid radial pin, one tangential stabilizer at the stop-bolt slot (the force passes through the pivot: ~0 N).
Solved at 1000 N per half-pair (500 N on this half) and scaled: 600 N stiff reel 907 N, 408 N stiff reel 677 N
(stop_dyn.json, 4.0 mm liner, dynamic maxima). Read: max von Mises in the new hook/belly, the arm behind the belly,
the 2.94 mm neck at B(-200.09, -3.10) and the pivot bore; two densities (h_spot 0.15 / 0.075).

    python docs/sear_cad/hook_fe.py --coarse -> docs/sear_cad/hook_fe_coarse.json (SEAR-CAD: hook.json at v -1.00 / rest -1.55)
Labels: geometry simulated (CAD-D3 outline + this design); loads simulated (stop_dyn); stresses simulated (CalculiX 2D).
"""
import gc
import json
import os
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trigger_hw", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from tools import fe  # noqa: E402

T_SLAB, T_HALF = 0.08, 5.25
PT = (-215.89, 6.0)
NECK = (-200.09, -3.10)
F_REF = 1000.0
F_CASES = {"600_stiff": 912.4, "408_stiff": 680.6}     # SEAR-CAD session 5: stop_dyn dynamic maxima at v -0.52 / rest -0.95 (t4.0 stiff matched mf5); session 3 (v -0.85): 913.2 / 681.2; stop_dyn dynamic maxima at v -0.85 / rest -1.30 (v -1.00: 913.7 / 681.6)
PSI = {"start_th2_p1820": -18.2, "deep_th5_p1347": -13.47, "fastpull2ms_p875": -8.752}   # SEAR-CAD session 5 (v -0.52 / -0.95): contact dir -20.2 / -18.47 + trigger 2 / 5 deg (hook.json), fast pull 2 ms psi_max (stop_ext.json); psi in the key so no checkpoint of another point is reused. Session 3 (v -0.85): -17.65 / -12.88 / -8.19; contact dir -19.65 / -17.88 + trigger 2 / 5 deg (hook.json); fast pull, 2 ms (stop_ext.json); v -1.00: -17.41 / -12.62 / -7.94
CKPT = ROOT / "scratch" / "searcad_hookfe_ckpt.json"


def profile():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    import hw_geom as H
    T = H.trigger_faces()["-5.25"]
    T = max(getattr(T, "geoms", [T]), key=lambda g: g.area)
    hk = json.loads((HERE / "hook.json").read_text())
    body = Polygon(hk["outline_body_B"])
    # lips out (keep backing + belly): remove the lip annulus R_lip..R_f
    import hook as HK
    psi0, psi1 = hk.get("psi_channel_deg", hk["psi_deg"])
    # the lip zone out; the pocket ends keep the end mill's radius (R1.0 from a Ø2; full round R2.0 from a Ø4)
    rc = min(hk.get("r_channel_end_mm", 1.0), 0.5 * (hk["R_f_mm"] - hk["R_s_mm"]) - 0.005)
    body = body.difference(HK.sector(hk["R_s_mm"] - 0.01, hk["R_f_mm"], psi0, psi1).buffer(-rc, 64).buffer(rc, 64))
    body = max(getattr(body, "geoms", [body]), key=lambda x: x.area)   # drops slivers the rounded cut leaves (< 0.1 mm2)
    g = unary_union([Polygon(T.exterior.coords), body]).buffer(0)
    # the belly's top edge meets the arm's real (CAD) lower edge in a notch: the drawing gives it R1.5 (fill the
    # re-entrant corners within 3 mm of the junction only)
    from shapely.geometry import Point
    jn = Point(hk["x_arm_join"], -6.0).buffer(2.0)          # 2.0: stays off the 2.94 mm neck (2.9 mm away)
    if hk.get("ext_deg") or hk.get("belly_drop_mm"):
        # v4 (full-round channel): every re-entrant corner of the belly gets the drawing's R1.5, also where the belly's
        # top edge meets the trigger's own outline at B(-197.9, -6.0) (sharp in v3: 1097 MPa/1000 N, singular); the box
        # stays 1.9 mm below and right of the 2.94 mm neck, so the neck's section is unchanged
        from shapely.geometry import box as _box
        jn = jn.union(_box(-199.5, -16.0, -180.0, -5.0))
    g = unary_union([g, g.buffer(1.5, 32).buffer(-1.5, 32).intersection(jn)]).buffer(0)
    g = Polygon(g.exterior.coords).simplify(0.005, preserve_topology=True)
    holes = [Polygon(i.coords) for i in T.interiors]
    return g, holes, hk


def slab(gmsh):
    g, holes, _ = profile()
    occ = gmsh.model.occ
    pts = [occ.addPoint(x, y, 0.0) for x, y in list(g.exterior.coords)[:-1]]
    lines = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    outer = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    cut_s = []
    for h in holes:
        hc = h.simplify(0.005)
        if hc.area < 0.5:
            continue
        hp = [occ.addPoint(x, y, 0.0) for x, y in list(hc.exterior.coords)[:-1]]
        hl = [occ.addLine(hp[i], hp[(i + 1) % len(hp)]) for i in range(len(hp))]
        cut_s.append((2, occ.addPlaneSurface([occ.addCurveLoop(hl)])))
    srf = [(2, outer)]
    if cut_s:
        srf, _ = occ.cut(srf, cut_s)
    occ.extrude(srf, 0, 0, T_SLAB)
    occ.synchronize()


def tag(hk):
    t = f"hb{int(round(10 * hk['h_backing_mm']))}"
    if abs(hk["R_s_mm"] - 25.339) > 1e-6:          # session 3: the channel radius in the name (the checkpoint is keyed by name)
        t += f"_rs{int(round(1000 * hk['R_s_mm']))}"
    if hk.get("ext_deg") or hk.get("belly_drop_mm"):
        t += f"_e{int(round(10 * hk['ext_deg']))}_d{int(round(10 * hk['belly_drop_mm']))}"
    return t


def case(pos, h_spot):
    _, holes, hk = profile()
    R_f = hk["R_f_mm"]
    psi = math.radians(PSI[pos])
    u = np.array([math.cos(psi), math.sin(psi)])
    c = np.array(PT) + R_f * u
    F = 0.5 * F_REF * T_SLAB / T_HALF * u
    half = R_f * math.radians(6.0)
    patch = {**fe.cyl([PT[0], PT[1], 0.0], [0, 0, 1], R_f, tol=0.03),
             "box": [[c[0] - half - 0.5, c[1] - half - 0.5, -1], [c[0] + half + 0.5, c[1] + half + 0.5, 1]]}
    xa = hk["x_arm_join"]
    i0 = hk["corners_B"]["liner_inner_low"]
    refine = [dict(at=[xa, -6.0, T_SLAB / 2], r=1.6, h=h_spot), dict(at=[i0[0], i0[1], T_SLAB / 2], r=1.6, h=h_spot),
              dict(at=[NECK[0], NECK[1], T_SLAB / 2], r=1.4, h=h_spot), dict(at=[PT[0], PT[1], T_SLAB / 2], r=2.2, h=h_spot),
              dict(at=[c[0], c[1], T_SLAB / 2], r=2.5, h=2 * h_spot)]
    pc = math.radians(hk.get("psi_channel_deg", hk["psi_deg"])[0])
    rm = 0.5 * (hk["R_s_mm"] + hk["R_f_mm"])
    refine.append(dict(at=[PT[0] + rm * math.cos(pc), PT[1] + rm * math.sin(pc), T_SLAB / 2], r=3.2, h=h_spot))  # channel's lower end
    fix = [fe.fix(fe.cyl([PT[0], PT[1], 0.0], [0, 0, 1], 1.5, tol=0.03), "x", cyl=[[PT[0], PT[1], 0.0], [0, 0, 1]]),
           fe.stabilize([-223.0, 2.0, T_SLAB / 2], "y", label="tangential stabilizer (stop slot side)"),
           fe.fix(fe.plane("z", 0.0), "z")]
    return dict(name=f"searcad_hookfe{4 if (hk.get('ext_deg') or hk.get('belly_drop_mm')) else 3}_{tag(hk)}_{pos}_h{int(round(h_spot * 1000)):03d}",
                geometry={"py": "docs.sear_cad.hook_fe:slab", "cache_tag": ("searcad_hook_v4_" if (hk.get("ext_deg") or hk.get("belly_drop_mm")) else "searcad_hook_v3_") + str(hk["area_body_mm2"])},
                material={"E": 71700.0, "nu": 0.33, "Sy": 460.0}, h=0.6, refine=refine, fix=fix,
                loads=[fe.bearing(patch, [float(F[0]), float(F[1]), 0.0])],
                peak_in={"box": [[-212.0, -16.0, -1], [-183.0, 4.0, 1]]}, allowable=460.0)


def spots(r):
    f = r.fields()
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    _, _, hk = profile()
    xa = hk["x_arm_join"]

    def mx(m):
        if not m.any():
            return None
        i = int(np.argmax(np.where(m, vm, -1)))
        return {"vm_MPa_at_1000N": round(float(vm[i]), 2), "at": [round(float(X[i, 0]), 3), round(float(X[i, 1]), 3)]}
    rp = np.hypot(X[:, 0] - PT[0], X[:, 1] - PT[1])
    out = {"hook_and_belly": mx((X[:, 0] > xa - 0.3) & (X[:, 1] < -5.0) | (rp > hk["R_f_mm"] - 0.01) & (X[:, 0] > -194)),
           "arm_behind_belly": mx((X[:, 0] < xa - 0.3) & (X[:, 0] > -213.0) & (rp > 2.0)),
           "neck_2p94": mx(np.hypot(X[:, 0] - NECK[0], X[:, 1] - NECK[1]) < 1.0),
           "pivot_bore": mx(rp < 2.2), "global": mx(np.ones(len(X), bool))}
    pc = math.radians(hk.get("psi_channel_deg", hk["psi_deg"])[0])
    rm = 0.5 * (hk["R_s_mm"] + hk["R_f_mm"])
    # above the cheek-band cut (hook.json cheek_band_rule, z_B > -0.3 at the trigger's highest pose) only the centre
    # band (3.5 of 5.25 mm per half) is there: the 2D value x 1.5 is the estimate (row "hook_above_cut_x1.5")
    zc = hk.get("cheek_band_rule", {}).get("z_cheek_max_B", 99.0)
    hb = mx((X[:, 1] > zc) & (rp > hk["R_s_mm"] - 0.01) & (X[:, 0] > -197.0))
    if hb:
        hb["vm_MPa_at_1000N"] = round(1.5 * hb["vm_MPa_at_1000N"], 2)
    out["hook_above_cut_x1.5"] = hb
    out["channel_low_end"] = mx(np.hypot(X[:, 0] - PT[0] - rm * math.cos(pc), X[:, 1] - PT[1] - rm * math.sin(pc)) < 2.6)
    del f, X, vm
    gc.collect()
    return out


def main():
    ck = json.loads(CKPT.read_text()) if CKPT.exists() else {}
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "F_cases_N": F_CASES, "psi_deg": PSI, "runs": {}}
    for pos in PSI:
        for h in ((float(os.environ.get("SEARCAD_HOOKFE_H", "0.145")),) if "--coarse" in sys.argv else (0.15, 0.075)):   # SEAR-CAD: 0.14 (R25.221) and 0.145 (R24.963) left an inside-out element
            c = case(pos, h)
            if c["name"] in ck:
                out["runs"][c["name"]] = ck[c["name"]]
                continue
            r = fe.solve(c, where="local")
            res = {"key": r["key"], "peak_vm_at_1000N": r.peak_vm, "peak_at": r.peak_at,
                   "equilibrium_ok": r.reaction_audit.get("equilibrium_ok"),
                   "stabilizer_N": {k: v.get("mag_N") for k, v in r.reaction_audit.get("per_fix", {}).items() if v.get("stabilizer")},
                   "spots": spots(r)}
            ck[c["name"]] = res
            CKPT.parent.mkdir(exist_ok=True)
            CKPT.write_text(json.dumps(ck, indent=1, default=str), encoding="utf-8", newline="\n")
            out["runs"][c["name"]] = res
            print(c["name"], json.dumps(res["spots"]), flush=True)
            del r
            gc.collect()
    if "--coarse" in sys.argv:
        (HERE / "hook_fe_coarse.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
        return
    rows = {}
    hb = tag(json.loads((HERE / "hook.json").read_text()))
    for pos in PSI:
        a = out["runs"][f"searcad_hookfe4_{hb}_{pos}_h150"]["spots"]
        b = out["runs"][f"searcad_hookfe4_{hb}_{pos}_h075"]["spots"]
        for k in b:
            if not b[k]:
                continue
            v = b[k]["vm_MPa_at_1000N"]
            conv = round(100 * (v - a[k]["vm_MPa_at_1000N"]) / a[k]["vm_MPa_at_1000N"], 2)
            s600, s408 = v * F_CASES["600_stiff"] / F_REF, v * F_CASES["408_stiff"] / F_REF
            rows[f"{pos}:{k}"] = {"at": b[k]["at"], "conv_pct": conv, "600N_MPa": round(s600, 1), "u_600_vs_460": round(s600 / 460, 3),
                                  "408N_MPa": round(s408, 1), "u_408_vs_369.8_25k": round(s408 / 369.8, 3)}
    out["rows"] = rows
    (HERE / "hook_fe.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps(rows, indent=1))


def summary():
    """Continuation 1: every v4 run (full-round channel ends) from the checkpoint -> hook_fe_c1.json, rows at 600 N
    (x 0.907) against 460 MPa and at 408 N (x 0.677) against 369.8 MPa (25k)."""
    ck = json.loads(CKPT.read_text())
    out = {"_labels": __doc__.split("Labels:")[1].strip() + " Convergence: tools/fe adaptive refinement at the peak, "
           "two densities inside each solve (h_peak 0.038 -> 0.019 mm).", "F_cases_N": F_CASES, "psi_deg": PSI,
           "runs": {k: v for k, v in ck.items() if k.startswith("searcad_hookfe4")}, "rows": {}}
    for k, v in out["runs"].items():
        for spot, d in v["spots"].items():
            if not d or spot == "global":
                continue
            s1 = d["vm_MPa_at_1000N"]
            out["rows"][f"{k}:{spot}"] = {"at": d["at"], "600N_MPa": round(s1 * 0.907, 1), "u_600": round(s1 * 0.907 / 460, 3),
                                          "408N_MPa": round(s1 * 0.677, 1), "u_408_25k": round(s1 * 0.677 / 369.8, 3)}
    (HERE / "hook_fe_rows.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    for k, r in out["rows"].items():
        print(k, r)


if __name__ == "__main__":
    if "summary" in sys.argv:
        summary()
    else:
        main()
