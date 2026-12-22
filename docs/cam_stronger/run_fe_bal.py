"""CAM-STRONGER, load fix: the same cases as run_fe.py's lean recipe with the hook's cable load split over the two halves of
its groove (above and below the cord's centre plane, part z -2.1). run_fe.py puts it on as one bearing load; on some meshes
that lands up to 80 % of it on one wall, a false tilt moment of up to 4200 N mm (load_check.json). Here each half carries
half the force, with equal and opposite wedge forces along z (0.485 of the in-plane force, what the balanced decks show).
Every deck's hook moment is checked BEFORE it is solved; over MAX_M (scaled with the load) it is not solved.
  python docs/cam_stronger/run_fe_bal.py mid|fine shot|dry today,s7 [check]     -> fe_balanced.json
"""
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from docs.cam_stronger import load_check as L  # noqa: E402
from docs.cam_stronger import run_fe as R  # noqa: E402
from docs.fe.cam.cam_loads import Z_B0, h1_groove_selector  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe import case as K, ccx, mesh as M  # noqa: E402

OUT = R.HERE / "fe_balanced.json"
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


def main():
    level, tag, shapes = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    old = json.loads(R.OUT.read_text(encoding="utf-8"))
    for s in shapes:
        lc = R.load_case(tag)
        pk = old[f"{s}_shot_mid"]["peaks"]
        P = [v["at_part"] for v in pk if v["vm_MPa"] > 0.72 * pk[0]["vm_MPa"]] + R.KNOWN
        balls = R._balls(P, 0.25, 0.03 if level == "fine" else 0.06)
        for f in (1.0, 0.9, 1.1, 0.8):
            c, tf = R.make(f"camstrB_{s}_{tag}_{level}" + ("" if f == 1 else f"_r{int(100 * f)}"), s, lc, 0.3,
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
        r = fe.checkpoint_solve(R.CKPT, c["name"], c, where="winder", timeout_s=7200, quiet=True)
        sp = R.spots(r)
        k = R.K190 / R.FAT if tag == "shot" else 1 / R.SY
        for v in sp.values():
            v["u"] = round(v["vm_MPa"] * k, 3)
        eq = R.C.check_equilibrium(r, tf, lc, c["loads"], fix_mode="frictionless_pin")
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        res[f"{s}_{tag}_{level}"] = dict(key=r["key"], ball_r_factor=f, n_nodes=r["n_nodes"], loads=g, spots=sp, peaks=R.peaks(r), equilibrium=eq, label="simulated")
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(time.strftime("%H:%M:%S"), f"[{s} {tag} {level}] {r['key']} " + ", ".join(f"{a} {v['vm_MPa']}/{v['u']}" for a, v in sp.items()), flush=True)


if __name__ == "__main__":
    main()
