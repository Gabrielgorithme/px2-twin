"""CAM-STRONGER, load fix: the same cases as run_fe.py's lean recipe with the hook's cable load split over the two halves of
its groove (above and below the cord's centre plane, part z -2.1). run_fe.py puts it on as one bearing load; on some meshes
that lands up to 80 % of it on one wall, a false tilt moment of up to 4200 N mm (load_check.json). Here each half carries
half the force, with equal and opposite wedge forces along z (0.485 of the in-plane force, what the balanced decks show).
Every deck's hook moment is checked BEFORE it is solved; over MAX_M (scaled with the load) it is not solved.
mid = h 0.06 mm in balls r 0.25 at the uncorrected shot's peaks and KNOWN (s8 to s13: an earlier shape's, plus a row up the wider post blend and, s9, the wider lobe round);
fine = h 0.04 mm in balls r 0.18 on the hottest node of every spot of the corrected mid shot with u >= 0.6 (s12, s13: s11's);
tip = h 0.025 mm at the pad's run-out by the window's tip only: read that spot (window_under) from it and nothing else.
tip2, tip3 = h 0.025 and 0.016 mm centred on that spot's crease, a second opinion on tip (CAM-STRONGER-CAD).
  python docs/cam_stronger/run_fe_bal.py mid|fine|tip|tip2|tip3|top6|top4 shot|dry today,s13 [check] [local]     -> fe_balanced.json
top6, top4 = h 0.06 and 0.04 mm at the final shape's hub, post foot, floor end and cable groove (cad_r02 / cad_r03).
local = on this PC behind tools/fe/memgate.py, zones at h 0.6 instead of 0.3 to stay under 3 GB (12-23, Winder off limits); slot name + "_loc".
"""
import json
import math
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from docs.cam_stronger import load_check as L  # noqa: E402
from docs.cam_stronger import run_fe as R  # noqa: E402
from docs.cam_stronger.shapes import LOBE_C  # noqa: E402
from docs.fe.cam.cam_loads import Z_B0, h1_groove_selector  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe import case as K, ccx, mesh as M  # noqa: E402
from tools.fe.memgate import wait_for_memory  # noqa: E402

OUT = R.HERE / "fe_balanced.json"
K190 = 1415.75 / 1404.0            # today's 190 gr shot at the design limb E 37 (DRYFIRE-REJUDGE shot_load.json; E 35: 1348.7)
WEDGE, MAX_M = 0.485, 350.0        # N/N; N mm at the shot's Ts 1404 N (today mid, the good deck, has 343)


def hook_field(h=0.3):
    """The hook's cable groove at h: a coarse groove's facets are what tilts the load."""
    xp, yp = R.C._part_xy_exprs()
    rr = f"Sqrt(({xp}-({R.H1[0]}))^2+({yp}-({R.H1[1]}))^2)"
    return f"{h}+0.9*Sqrt(Max(0,Abs({rr}-7.3)-0.9)^2+Max(0,Abs(z-({Z_B0:.6f})+2.1)-1.6)^2)"


def split(loads):
    sel, out = h1_groove_selector(), []
    for ld in loads:
        if ld.get("on") != sel or "bearing" not in ld:
            out.append(ld)
            continue
        F = np.array(ld["bearing"]) / 2
        lo, hi = sel["box"]
        for z0, z1, s in ((lo[2], Z_B0 - 2.1, -1), (Z_B0 - 2.1, hi[2], 1)):
            on = dict(sel, box=[[lo[0], lo[1], z0], [hi[0], hi[1], z1]])
            out.append(fe.bearing(on, [F[0], F[1], s * WEDGE * float(np.hypot(F[0], F[1]))]))
    assert len(out) == len(loads) + 1
    return out


def places(s, level):
    if s == "cad_r02g":                    # study copy: also R0.1 on the cable groove's end corner (sharp in the CAD, his cutter leaves a radius)
        return [[1.58, 10.89, -0.6], [1.593, 10.98, -0.6], [1.605, 11.07, -0.6], [1.618, 11.16, -0.6], [1.634, 11.262, -0.6], [1.41, 11.34, -0.47]]
    if s.startswith("cad_r"):              # the round on that crease: along it and at the cable groove's end beside it; tip3: tip2's hottest three
        if level in ("top6", "top4"):      # the final shape's other hot spots, where the unrounded export's mid and fine meshes read them
            d = json.loads(OUT.read_text(encoding="utf-8"))
            return [d[f"cad_shot_{m}"]["spots"][k]["at_part"] for k in ("hub", "post_root", "floor_end", "cable_grooves") for m in ("mid", "fine")]
        if level == "tip3":
            f = json.loads(OUT.read_text(encoding="utf-8"))[f"{s}_shot_tip2_loc"]["round_peaks"]
            return [v["at_part"] for v in f[:3]]
        return [[1.636, 11.275, -0.6], [1.749, 11.289, -0.6], [1.45, 11.36, -0.56], [1.6, 11.38, -0.47], [1.76, 11.43, -0.32], [1.55, 11.58, -0.35]]
    if level in ("tip2", "tip3"):          # the crease between run-out and foot, centred on tip's one 272 MPa node (cad)
        return [[1.3, 11.262, -0.495], [1.477, 11.318, -0.387], [1.6, 11.385, -0.325]]
    if s == "cad":                         # the SolidWorks export: s13's places, plus its own hot spots on the fine mesh
        P = places("s13", level)
        if level == "fine":
            P = [v["at_part"] for k, v in json.loads(OUT.read_text(encoding="utf-8"))["cad_shot_mid"]["spots"].items() if v["u"] >= 0.6 and k != "part_max"] + P
        return P
    TIP = [[0.88, 11.19, -0.59], [1.03, 11.23, -0.54], [1.25, 11.28, -0.5], [1.6, 11.31, -0.5]]        # along the run-out's foot
    if s == "s13":
        TIP = [[1.2, 11.23, -0.58], [1.32, 11.25, -0.53], [1.6, 11.3, -0.49]]
    if level == "tip" and s in ("s12", "s13"):
        return TIP
    if level == "tip":                     # h 0.025 mm at the one spot where the two meshes still differed
        return [json.loads(OUT.read_text(encoding="utf-8"))[f"{s}_shot_fine"]["spots"]["window_under"]["at_part"]]
    if level == "fine":
        sp = json.loads(OUT.read_text(encoding="utf-8"))[f"{'s11' if s in ('s12', 's13') else s}_shot_mid"]["spots"]
        P = [v["at_part"] for k, v in sp.items() if v["u"] >= 0.6 and k != "part_max"]
        return P + ([[0.91, 11.2, -0.55], [1.2, 11.24, -0.52]] if s == "s11" else TIP if s in ("s12", "s13") else [])     # where s10's two meshes disagreed
    pk = json.loads((OUT if s in ("s9", "s10", "s11", "s12", "s13") else R.OUT).read_text(encoding="utf-8"))[f"{dict(s8='s7', s9='s8', s10='s9', s11='s10', s12='s11', s13='s11').get(s, s)}_shot_mid"]["peaks"]
    P = [v["at_part"] for v in pk if v["vm_MPa"] > 0.72 * (261.0 if s == "s10" else pk[0]["vm_MPa"])] + R.KNOWN
    if s in ("s8", "s9", "s10", "s11", "s12", "s13"):                          # the R8 post blend, toward the hub where s7 peaked
        d = np.array([-1.287, -4.851]) / 5.019
        for rp, z in ((4.5, 0.32), (4.85, 0.245), (5.2, 0.18), (5.55, 0.139), (5.9, 0.112)):
            P.append([*(R.POST + rp * d).tolist(), z])
    if s in ("s9", "s10", "s11", "s12", "s13"):                          # foot of the R1.5 lobe round
        P += [[LOBE_C[0] + 2.6 * math.cos(a), LOBE_C[1] + 2.6 * math.sin(a), 0.602] for a in (2.85, 3.2, 3.55, 3.9)]
    if s in ("s10", "s11", "s12", "s13"):                         # the pad's run-out against the hub blend, up to the window's tip
        P += [[0.85, 11.18, -0.59], [1.05, 11.23, -0.51], [1.3, 11.27, -0.48], [1.62, 11.29, -0.5], [1.72, 11.42, -0.35]]
    if s == "s13":
        P += TIP
    return P


def main():
    level, tag, shapes = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    local = "local" in sys.argv
    sfx = "_loc" if local else ""
    for s in shapes:
        lc = R.load_case(tag)
        balls = R._balls(places(s, level), *dict(tip=(0.2, 0.025), tip2=(0.16, 0.025), tip3=((0.08 if s == "cad_r02g" else 0.11) if local else 0.13, 0.016), fine=(0.18, 0.04), top6=(0.25, 0.06), top4=(0.18, 0.04)).get(level, (0.25, 0.06)))
        for f in (1.0, 0.9, 1.1, 0.8):
            c, tf = R.make(f"camstrB_{s}_{tag}_{level}{sfx}" + ("" if f == 1 else f"_r{int(100 * f)}"), s, lc, 0.6 if local else 0.3,
                           [dict(b, r=round(b["r"] * f, 4)) for b in balls])
            c["loads"] = split(c["loads"])
            c["fields"] = c["fields"] + [hook_field()]
            try:
                n = K.normalise(c)
                m, _ = M.build_mesh(n, n["h"], n["refine"])
                p = REPO / f"scratch/cs/{c['name']}.inp"
                ccx.write_inp(p, m, n)
                break
            except fe.FEError as e:
                print(c["name"], str(e)[:200], flush=True)
                if f == 0.8:
                    raise
        g = L.groups(*L.read(p))
        e = float(np.hypot(*g["hook cable"]["Mxy_error_Nmm"]))
        print(time.strftime("%H:%M:%S"), c["name"], "nodes", len(m.nodes), {k: v["Mxy_error_Nmm"] for k, v in g.items()}, flush=True)
        del m
        if e > MAX_M * lc["Ts_N"] / 1404 or "check" in sys.argv:
            print("  not solved, hook moment", round(e), flush=True)
            continue
        if local:
            print(wait_for_memory(3.0), flush=True)
        r = fe.checkpoint_solve(R.CKPT, c["name"], c, where="local" if local else "winder", timeout_s=7200, quiet=True)
        sp = R.spots(r)
        k = K190 / R.FAT if tag == "shot" else 1 / R.SY
        for v in sp.values():
            v["u"] = round(v["vm_MPa"] * k, 3)
        near = None
        if s.startswith("cad_r"):          # the round's own local maxima, 0.1 mm apart, within 0.7 mm of it
            X, vm, near = R.B_to_part(r.fields()["nodes"]), r.fields()["vm"].copy(), []
            vm[(np.linalg.norm(X - [1.6, 11.4, -0.45], axis=1) > 0.7) | (X[:, 2] < -0.75)] = 0
            for _ in range(6):
                j = int(vm.argmax())
                near.append(dict(vm_MPa=round(float(vm[j]), 1), u=round(float(vm[j]) * k, 3), at_part=X[j].round(3).tolist()))
                vm[np.linalg.norm(X - X[j], axis=1) < 0.1] = 0
            print("  round", near, flush=True)
        eq = R.C.check_equilibrium(r, tf, lc, c["loads"], fix_mode="frictionless_pin")
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        res[f"{s}_{tag}_{level}{sfx}"] = dict(key=r["key"], where=r["where"], mem_GB=r.get("mem_GB"), ball_r_factor=f, n_nodes=r["n_nodes"], loads=g, spots=sp, peaks=R.peaks(r), equilibrium=eq, label="simulated", **({"round_peaks": near} if near else {}))
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(time.strftime("%H:%M:%S"), f"[{s} {tag} {level}] {r['key']} " + ", ".join(f"{a} {v['vm_MPa']}/{v['u']}" for a, v in sp.items()), flush=True)


if __name__ == "__main__":
    main()
