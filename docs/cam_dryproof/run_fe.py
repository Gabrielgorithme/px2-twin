"""CAM-DRYPROOF: the study cams under the dry fire and the 190 gr shot, on CAM-STRONGER's model (docs/cam_stronger/run_fe_bal.py:
wrapped string and cable loads, hook load split over its groove, frictionless pin, 7075-T6, linear C3D10, CalculiX on this PC).

Loads (simulated): dry = the real cord's true peak, Tp 1712 / Ts 3481 N (docs/dryfire/ea_load/ea_load.json, EA 313 kN, limb E 37), or a
candidate's own peak from price.json; shot = Tp 646 / Ts 1415.7 N (docs/dryfire/rejudge/shot_load.json).
Meshes: scr = h 0.95 mm (today, c1, c4: 0.7) over the whole loaded middle of the cam; mid / fine = h 1.05 / 1.15 there + balls (r 0.22, h 0.10 / r 0.18, h 0.05) on
the hottest places the earlier meshes of the same shape found.
Memory: no deck over MAX_NODES is solved. Estimate 19.3 GB x (nodes / 447 000)^(4/3), from the one uniform mesh of this study that
was stopped at 19.3 GB; the 60 past solves of 230 000 to 340 000 nodes used 5.7 to 11.3 GB (tools/fe results).
  python -m docs.cam_dryproof.run_fe scr|mid|fine|fine2|ep dry|shot|own c1 c2    -> fe.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
from docs.cam_stronger import load_check as L  # noqa: E402
from docs.cam_stronger import run_fe as R  # noqa: E402
from docs.cam_stronger import run_fe_bal as B  # noqa: E402
from docs.cam_dryproof.shapes import POST, step_of  # noqa: E402
from docs.fe.cam.cam_loads import Z_B0  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe import case as K, ccx, mesh as M  # noqa: E402
from tools.fe.memgate import wait_for_memory  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT, CKPT = HERE / "fe.json", HERE / "fe_ckpt.json"
SY, FAT = 460.0, 338.0
EP = {"name": "7075-T6-ep460", "E": 71700.0, "nu": 0.33, "Sy": 460.0, "plastic": [[460.0, 0.0], [529.0, 0.05]]}     # DRY-FIX's hardening slope from 460
MAX_NODES = 112_000                # this PC, under 3 GB (12-23: Winder off limits; cad_r02's decks of 107 000 to 120 000 nodes took 2.2 to 2.9 GB)
R.step_of = step_of
DRY = dict(Tp_N=1712.20, Ts_N=3481.11, axle_sim_N=4534.5)
SHOT = dict(Tp_N=645.85, Ts_N=1415.75, axle_sim_N=1814.0)
SAME = {"d10": "d9", "d11": "d9", "d12": "d9", "d12core": "d9", "cad": "d9"}               # d10 is d9 with one corner of the wall pulled back 0.2 mm off the groove cutter: d9's hot places serve
BOX = (-14.0, 17.5, -15.0, 18.0, -4.3, 4.3)


def load_case(tag, shape):
    v = DRY if tag == "dry" else SHOT
    if tag == "own":
        p = json.loads((HERE / "price.json").read_text(encoding="utf-8"))[SAME.get(shape, shape)]["dry_fire_EA313"]
        v = dict(Tp_N=p["Tp"], Ts_N=p["Ts"], axle_sim_N=p["pin"])
    R.LOADS["x"] = ("shot_154gr_E35_p2_sized" if tag == "shot" else "dry_fire_EA300_b", v)
    return R.load_case("x")


def box_field(h, box, slope=0.9):
    xp, yp = R.C._part_xy_exprs()
    zp = f"(z-({Z_B0:.6f}))"
    x0, x1, y0, y1, z0, z1 = box
    return (f"{h}+{slope}*Sqrt(Max(0,({x0})-{xp})^2+Max(0,{xp}-({x1}))^2+Max(0,({y0})-{yp})^2+Max(0,{yp}-({y1}))^2"
            f"+Max(0,({z0})-{zp})^2+Max(0,{zp}-({z1}))^2)")


def solve(level, tag, s):
    core, src = s.endswith("core"), s.removesuffix("core")                # d12core: d12 with the bonded steel core, on the balls of d12's own mesh
    want = level                                                       # fine2: the fine balls on the hottest places away from the string post (plate, rib round)
    ep, level = level == "ep", "fine" if level in ("ep", "fine2") else level      # ep: the fine mesh, elastic-plastic
    lc = load_case(tag, s)
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    P = []
    if level != "scr":
        for k, v in res.items():
            if k.startswith((s + "_", (SAME.get(s, s) if s == "d10" else src) + "_")) and "_shot_" not in k and k.endswith("scr" if level == "mid" else "mid"):
                pk = v["peaks"]
                if want == "fine2":
                    pk = [q for q in pk if q["at_part"][0] < 6]
                P += [q["at_part"] for q in pk if q["vm_MPa"] > (0.86 if level == "mid" or want == "fine2" else 0.92) * pk[0]["vm_MPa"]]
    r0, h0 = dict(scr=(1, 1), mid=(0.22, 0.10), fine=(0.18, 0.05))[level]
    balls = R._balls(P, r0, h0)[:9 if level == "mid" else 5 if want == "fine2" else 7] if P else []
    for f in (1.0, 0.9, 1.1, 0.8, 1.2):
        c, tf = R.make(f"cdp_{s}_{tag}_{want}" + ("" if f == 1 else f"_r{int(100 * f)}"), src, lc, 0.3, [dict(b, r=round(b["r"] * f, 4)) for b in balls])
        c["fields"] = [box_field(round(dict(scr=0.95, mid=1.05, fine=1.15)[level] * f, 3), BOX), B.hook_field(0.35)]
        c["loads"] = B.split(c["loads"])
        if ep:
            c["material"] = EP
        if core:
            c["geometry"] = {"py": "docs.cam_dryproof.shapes:build_core_B", "args": {"step": step_of(src), "d": 4.0}}
            c["material"] = ["7075-T6", "steel"]
        try:
            n = K.normalise(c)
            m, _ = M.build_mesh(n, n["h"], n["refine"])
            if core:                                                   # which body is the core
                y = R.B_to_part(m.nodes[m.tets[:, :4]].mean(1))
                inside = [bool((np.hypot(*(y[m.body == b][:, :2] - POST).T) < 2.0).all()) for b in (0, 1)]
                assert sorted(inside) == [False, True], inside
                n["material"] = c["material"] = ["steel" if q else "7075-T6" for q in inside]
            p = REPO / f"scratch/dp/{c['name']}.inp"
            ccx.write_inp(p, m, n)
            break
        except fe.FEError as e:
            print(c["name"], str(e)[:250], flush=True)
            if f == 1.2:
                raise
    g = L.groups(*L.read(p))
    e = float(np.hypot(*g["hook cable"]["Mxy_error_Nmm"]))
    print(time.strftime("%H:%M:%S"), c["name"], "nodes", len(m.nodes), "balls", len(balls), "hook moment error", round(e), "N mm", flush=True)
    assert e < B.MAX_M * lc["Ts_N"] / 1404 or level == "scr", "hook load tilted"
    est = 19.3 * (len(m.nodes) / 447e3) ** (4 / 3)
    print(f"  memory estimate {est:.1f} GB", flush=True)
    if len(m.nodes) > MAX_NODES:
        raise SystemExit(f"{c['name']}: {len(m.nodes)} nodes, over the {MAX_NODES} cap: not solved")
    n_nodes = len(m.nodes)
    del m
    wait_for_memory(3.0)
    r = fe.checkpoint_solve(CKPT, c["name"], c, where="local", timeout_s=7200, quiet=True)
    # the cache key holds a STEP's path, not its content: a changed export under an old name brought back the old shape's result (12-23)
    assert r["n_nodes"] == n_nodes, f"cached result of another shape: {r['n_nodes']} nodes, this mesh {n_nodes}; give the export a new name"
    sig = SY if tag != "shot" else FAT
    pk = core_peaks(r) if core else R.peaks(r, 24, 0.8)
    for q in pk:
        q["u"] = round(q["vm_MPa"] / sig, 3)
    eq = R.C.check_equilibrium(r, tf, lc, c["loads"], fix_mode="frictionless_pin")
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if ep:
        f = r.fields()
        X, pe = R.B_to_part(f["nodes"]), f["peeq"]
        out = {}
        for name, m in (("whole cam", ~R.strip(X)), ("floor flat |z| 2.1 (sliver mesh)", R.strip(X))):
            j = np.nonzero(m)[0][int(np.argmax(pe[m]))]
            out[name] = dict(peeq_pct=round(100 * float(pe[j]), 4), at_part=[round(float(v), 3) for v in X[j]])
        res[f"{s}_{tag}_ep"] = dict(key=r["key"], n_nodes=r["n_nodes"], Tp_N=lc["Tp_N"], Ts_N=lc["Ts_N"], peeq=out, label="simulated, elastic-plastic, one density")
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(out, flush=True)
        return
    res[f"{s}_{tag}_{want}"] = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r.get("mem_GB"), Tp_N=lc["Tp_N"], Ts_N=lc["Ts_N"], limit_MPa=sig,
                                    hook_moment_error_Nmm=round(e, 1), peaks=pk, equilibrium=eq, label="simulated, linear")
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(time.strftime("%H:%M:%S"), f"[{s} {tag} {level}]", " | ".join(f"{q['u']} {q['at_part']}" for q in pk), flush=True)


def core_peaks(r, n=24, d=0.8):
    """R.peaks on the aluminium only (every node of the steel core, its skin included, left out; steel's own maximum printed)."""
    f = r.fields()
    X = R.B_to_part(f["nodes"])
    steel = np.hypot(X[:, 0] - POST[0], X[:, 1] - POST[1]) < 2.01
    print("  steel max", round(float(f["vm"][steel].max()), 1), "MPa at", X[steel][f["vm"][steel].argmax()].round(2), flush=True)
    vm, out = np.where(steel | R.strip(X), 0.0, f["vm"]), []
    for _ in range(n):
        j = int(vm.argmax())
        out.append(dict(vm_MPa=round(float(vm[j]), 1), at_part=[round(float(v), 3) for v in X[j]]))
        vm[np.linalg.norm(X - X[j], axis=1) < d] = 0
    return out


if __name__ == "__main__":
    for s in sys.argv[3:]:
        solve(sys.argv[1], sys.argv[2], s)
