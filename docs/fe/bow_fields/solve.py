"""BOW-FIELDS: the stress pictures that were still of shapes before 12-28, solved on today's. Each study keeps its own loads, holds and mesh rule; only the solid is new
(and 7075-T6, 460 MPa, where the old deck still said 6061 or 503: linear, held or force loaded, so the stress is the same).

  arm_L, arm_R    FE-COCK's outer lever arms (docs/fe/cocking/fe_cock.py solve_platearm): left at the rear stop, right at the hand's peak
  mid_L, mid_R    FE-COCK's middle arms on FE-1212's case (docs/fe/fe1212/run_fe1212.py midarm_case)
  outplate        FE-PLATES-1219's latched outer plate, now on the CAD's own solid instead of the twin's facets, held at the holes of 12-29
  spacer          ARMSPACER-FIELD's bar under the hand (docs/fe/handle/armspacer_1223.py), the pocket's corner balls at its new floor (2.2 deep)
  sear            FIELDS-TODAY's latched sear, two densities       trigger   TRIGGER-FIELD's model with both new halves, two densities
  cam LOAD        CAM-FLOW-CAD's model on the cam with Gabriel's dot: cable (dry fire, mid and fine), shot (mid and fine, after cable), latched (mid),
                  neck (mid and fine: string 2630 / cable 2170 N, the string post's own solve, linear). One load per process
    python -m docs.fe.bow_fields.solve arm_L arm_R mid_L ...      -> results.json    (Winder, cached by input hash)
Simulated (CalculiX C3D10, tools/fe); geometry from the CAD; loads simulated.
"""
import gc
import hashlib
import importlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from docs.fe.bow_fields import geom as G  # noqa: E402
from tools import fe  # noqa: E402

OUT, SY = HERE / "results.json", 460.0
COCK = ROOT / "docs/fe/cocking/fe_cock_results.json"


def sha(*files):
    return hashlib.sha256(b"".join((ROOT / f).read_bytes() for f in files)).hexdigest()[:16]


def py(fn, step, **args):
    return {"py": f"docs.fe.bow_fields.solve:{fn}", "cache_tag": "v1_" + sha(f"{G.STEPS}/{step}.step", G.READ), "args": args}


def geo(gmsh, part):
    G.solid(gmsh, part)


def loads():
    return json.loads(COCK.read_text(encoding="utf-8"))["loads"]


def arm(side):
    """solve_platearm._run and _stow_vecs, as they are."""
    L = loads()
    c, s, rg = (L["rear_stop_E40"], 1.0, 1.25) if side == "L" else (L["hand_peak_E40"], -1.0, 1.55)
    P, J, Gs = (np.array(L[k], float) for k in ("pivot_B", "J_stow_B", "G_stow_B"))
    Jc, uc = np.array(c.get("lever_joint_B", c.get("J")), float), np.array(c.get("u_coupler", c.get("u")), float)
    d = math.atan2(*(J - P)[::-1]) - math.atan2(*(Jc - P)[::-1])
    Cv = 0.5 * c["C_N"] * (np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]]) @ uc)
    r = (Gs - P) / L["Rg_mm"]
    H = -math.copysign(0.5 * c["hand_N"], (J - P)[0] * Cv[1] - (J - P)[1] * Cv[0]) * np.array([-r[1], r[0]])
    cyl = lambda x, z, q, tol=0.08: fe.cyl([x, 0, z], [0, 1, 0], q, tol=tol)  # noqa: E731
    half = [0.5 * float(H[0]), 0.0, 0.5 * float(H[1])]
    return dict(name=f"bowfields_arm_{side}", geometry=py("geo", "PlateArm", part="PlateArm" if side == "L" else "PlateArm_ M"), material="7075-T6", allowable=SY,
                h=4.0, curvature=3, h_peak=0.25, converge=True, second_order_linear=True,
                refine=[dict(at=[-133.5, s * 10.5, -3.5], r=10.0, h=0.8), dict(at=[-144.133, s * 11.0, -4.549], r=4.5, h=0.45), dict(at=[-229.887, s * 14.75, 6.0], r=4.5, h=0.45),
                        # curvature 8 ran the mesher out of memory on the new 0.3 rounds: 3 here, and these balls keep the hub and the grip's screw holes round
                        dict(at=[-229.887, s * 14.75, 6.0], r=7.0, h=1.0), dict(at=[-14.903, s * 9.5, -6.799], r=6.0, h=0.8), dict(at=[-8.701, s * 9.5, -6.756], r=6.0, h=0.8)],
                fix=[fe.fix(cyl(-229.887, 6.0, 1.525), "xyz"),
                     fe.fix({"plane": ["y", s * 4.5], "box": [[-28.0, s * 4.5 - 0.1, -12.0], [-3.0, s * 4.5 + 0.1, 0.0]], "tol": 0.08}, "y")],
                loads=[fe.bearing(cyl(-144.133, -4.549, 1.5), [float(Cv[0]), 0.0, float(Cv[1])]),
                       fe.force(cyl(-14.903, -6.799, rg, 0.12), half), fe.force(cyl(-8.701, -6.756, rg, 0.12), half)])


def mid(side):
    from docs.fe.fe1212.run_fe1212 import INPUTS, midarm_case
    c = midarm_case(f"bowfields_mid_{side}", INPUTS / "PlateMidarmV2_1.step", 1.0 if side == "L" else -1.0, loads()["rear_stop_E40"]["C_N"])
    c.update(geometry=py("geo", "PlateMidarmV2", part="PlateMidarmV2" + ("" if side == "L" else "_M")), allowable=SY)
    return c


def outplate():
    O = importlib.import_module("docs.cad.CAD-RESYNC-BOW.outplate_solve")
    P = O.point()
    P._patch()
    P.plates1217.MESH_SET = "px2_2026-12-29"
    c = P.plates1217.outplate_case_1217()
    c.update(name="bowfields_outplate", material="7075-T6", allowable=SY,
             geometry={"py": "docs.cad.CAD-RESYNC-BOW.outplate_solve:plate", "cache_tag": "b1", "args": {"sha": hashlib.sha256(O.STEP.read_bytes() + O.REC.read_bytes()).hexdigest()[:16]}})
    return c


def spacer():
    from docs.fe.handle import armspacer_1223 as A
    c = A.case_1223(A.H.hand_force()["hand_peak_E40"]["H_xz"], body=True)
    c.update(name="bowfields_spacer", geometry={"part": "ArmSpacer#1", "mesh_set": "px2_2026-12-29"})
    for b in c["not_converged"]:
        b["at_B"][2] = -3.94                                      # pocket floor: top face -1.742 less 2.2
    return c


def one(name, c, timeout=3600):
    r = fe.solve(c, where="winder", timeout_s=timeout, quiet=True)
    ra = r.get("reaction_audit") or {}
    up = r.get("unmasked_peak") or {}
    return r, {"name": c["name"], "key": r["key"], "nodes": int(r["n_nodes"]), "peak_vm_MPa": round(float(r["peak_vm"]), 1), "at_B": np.round(r["peak_at"], 3).tolist(), "u": round(float(r["peak_vm"]) / c["allowable"], 3),
               "allowable_MPa": c["allowable"], "converged": r["converged"], "change_pct": r.get("change_pct"), "passes": [[round(float(p["vm"]), 1), int(p["nodes"])] for p in r.get("peaks_by_pass") or []],
               "unmasked": [up.get("vm"), up.get("at")], "equilibrium_ok": ra.get("equilibrium_ok"), "warnings": r.get("warnings") or []}


def sear():
    from docs.fe.fields_today import solve as T
    f = f"{G.STEPS}/Sear.step"
    T.STEPS["Sear"] = (f, hashlib.sha256((ROOT / f).read_bytes()).hexdigest())
    make = T.sear_case

    def case(stage, peaks=()):
        c = make(stage, peaks)
        c.update(name=f"bowfields_sear_{stage}", geometry=py("geo_sear", "Sear"))
        return c
    T.sear_case = case
    return T.run_sear()


def geo_sear(gmsh):
    from docs.fe.sear_edge import latched as S
    S.STEP = ROOT / G.STEPS / "Sear.step"
    S.geo(gmsh)


def geo_trigger(gmsh):
    from docs.fe.trig_field import solve as T
    T.STEPS.update({k: f"{G.STEPS}/{k}.step" for k in ("TriggerLeft", "TriggerRight")})
    T.geo(gmsh)


def trigger():
    from docs.fe.trig_field import solve as T
    out = {}
    for h in ((0.14, 0.28), (0.07, 0.20)):
        c = T.case(*h)
        c.update(name=f"bowfields_trigger_h{round(1000 * h[0])}",
                 geometry={"py": "docs.fe.bow_fields.solve:geo_trigger", "cache_tag": "v1_" + sha(*(f"{G.STEPS}/{k}.step" for k in ("TriggerLeft", "TriggerRight")), T.STEPS["TriggerReleaseBlock"])})
        r = fe.solve(c, where="winder", timeout_s=3600, quiet=True)
        out[c["name"]] = T.read(r, c)
        print(json.dumps(out[c["name"]]), flush=True)
    return out


def cam(load):
    """F.fe keeps its rows in HERE/fe.json; the first mesh's balls sit on the peaks of the cam before the dot (cf1)."""
    from docs.cam_feet import run as F
    F.HERE, tag, step = HERE, "dot", f"{G.STEPS}/LeftCam.step"
    F.step_of = lambda t: step
    for d in ("cf", "dp"):
        (ROOT / "scratch" / d).mkdir(parents=True, exist_ok=True)
    f = HERE / "fe.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    was = json.loads((ROOT / "docs/cad/CAM-FLOW-CAD/fe.json").read_text(encoding="utf-8"))
    d["dot_cable_scr"] = dict(was["cf1_cable_mid"], label="the cam before the dot: only places the balls")
    if load == "neck":
        d["dot_neck_scr"] = dict(was["cf1_neck_mid"], label="the cam before the dot: only places the balls")
    if load == "latched":
        A = importlib.import_module("docs.cad.CAD-RESYNC-LAST.run_cam_latched")
        F.LOADS.pop("latched", None)
        F.run_fe.load_case = A.load
        d["dot_latched_scr"] = d["dot_cable_scr"]
    f.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for level in ("mid",) if load == "latched" else ("mid", "fine"):
        F.fe(level, load, [tag])
    d = json.loads(f.read_text(encoding="utf-8"))
    for k in d:                                                        # which export, of which saved LeftCam: test_build.py ties the cam's factor to the CAD by it
        if k.startswith(f"dot_{load}_") and not k.endswith("scr"):
            d[k]["step_sha256"] = hashlib.sha256((ROOT / step).read_bytes()).hexdigest()
    f.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    return {k: dict(v, peaks=v["peaks"][:6]) for k, v in d.items() if k.startswith(f"dot_{load}_") and not k.endswith("scr")}


CASES = {"arm_L": lambda: arm("L"), "arm_R": lambda: arm("R"), "mid_L": lambda: mid("L"), "mid_R": lambda: mid("R"), "outplate": outplate, "spacer": spacer}


def save(k, v):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated; geometry from the CAD of 12-29"}
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "cam":
        save(f"cam_{sys.argv[2]}", cam(sys.argv[2]))
        sys.exit()
    for k in sys.argv[1:]:
        t = time.time()
        try:
            if k in CASES:
                r, row = one(k, CASES[k]())
                save(k, row)
                print(k, json.dumps(row), flush=True)
                del r
            else:
                save(k, {"sear": sear, "trigger": trigger}[k]())
        except Exception as e:  # one refused mesh must not stop the batch; the log names it
            print("FAILED", k, type(e).__name__, str(e)[:600], flush=True)
        print(f"-- {k} {time.time() - t:.0f} s", flush=True)
        gc.collect()
