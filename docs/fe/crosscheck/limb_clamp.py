"""FE-CCX cross-check 2: AS-SIZE-FE's LimbClamp (in-house 3D TET10, rigid spring pin) re-run with CalculiX and a real pin.

    python docs/fe/crosscheck/limb_clamp.py [winder|local] [contact|rigid]
        # -> limb_clamp_results.json (contact) | limb_clamp_rigidpin_results.json (rigid, like for like)
    python docs/fe/crosscheck/limb_clamp.py winder contact df934c7a4909dbdc   # post-process the cached solve only
                                       (this file's edits change the py geometry's fingerprint, not the geometry)

Same STEP (inputs/LimbClamp.step = OneDrive/PX2/STEP/LimbClamp.step, part frame of docs/as_size_fe/clamp_fe.py), same
fused LimbClampSpacer box, same loads (STR-08 tip resultant at brace, 154 gr E40: clamp 1985 N; exit force on the
tension wall's exit, far-end force, end-wall push N, split by force and moment balance about the pin: clamp_fe.split),
same two point holds (u_z at (19.5, -7.5, -17), u_x at (10, 0, 22.58)). The difference: the 6 mm axle is a steel
cylinder (z -17..-9.1, ends held) in frictionless surface-to-surface contact with the half-bore, so the contact arc
and the pressure at the pin's end edge come out of the solve instead of springs on a chosen arc.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
OUT = HERE / "limb_clamp_results.json"
STEP = HERE / "inputs" / "LimbClamp.step"
PIN = (10.0, -7.743, 3.025)
Z_PIN = (-17.0, -9.1)
Z_LIMB = (-12.45, 14.5)
CLAMP_N = 1985.0                      # 154 gr E40 (c), docs/as_size_fe/report.json loads
REF = {  # AS-SIZE-FE L2 (docs/as_size_fe/report.json), brace | uniform at 1985 N, MPa
    "half-bore blind-end corner (tension-wall region)": 347.5, "tension wall as a plate": 176.8, "tab and wall root": 258.0,
    "pin end edge (rigid pin, excluded there)": 399.61 * CLAMP_N / 1000}


def geo(gmsh, pin=True):
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    occ.fuse(part, [(3, sp_)])
    if pin:
        occ.addCylinder(PIN[0], PIN[1], Z_PIN[0], 0, 0, Z_PIN[1] - Z_PIN[0], PIN[2])
    occ.synchronize()


def geo_nopin(gmsh):
    geo(gmsh, pin=False)


def case_rigid(h_wall=0.6) -> dict:
    """Like for like with AS-SIZE-FE L2: no pin body; the half-bore's loaded arc (0..135 deg from +x) over the pin's
    length (z -17..-9.1) held radially only (*TRANSFORM, cylindrical): a rigid frictionless two-way pin, as its springs."""
    from tools import fe
    c = case(h_wall)
    arc = {**fe.cyl([PIN[0], PIN[1], 0], [0, 0, 1], PIN[2], tol=0.03),
           "box": [[PIN[0] - 0.7072 * PIN[2] - 0.01, PIN[1] - 0.01, -17.01], [20, 0, -9.1]]}
    c.update(name="xc_limbclamp_rigidpin", geometry={"py": "docs.fe.crosscheck.limb_clamp:geo_nopin"},
             material="7075-T6", contacts=[], allowable=503.0,
             fix=[fe.fix(arc, "x", cyl=[[PIN[0], PIN[1], 0.0], [0, 0, 1]]),
                  fe.fix(fe.ball([19.5, -7.5, -17.0], 0.8), "z"), fe.fix(fe.ball([10.0, 0.0, 22.58], 0.8), "x")])
    c.pop("first_inc", None)
    return c


def split():
    """clamp_fe.split('brace'): per N of clamp load (R_exit, R_far, N)."""
    V, N, F = 83.237, 78.834, 114.644
    v, n = 0.5 * V / F, 0.5 * N / F
    xe, xf = 19.0 - PIN[0], 3.75 - PIN[0]
    Re = (-xf * v + (-PIN[1]) * n) / (xe - xf)
    return Re, v - Re, n


def case(h_wall=0.6) -> dict:
    from tools import fe
    Re, Rf, n = split()
    F = CLAMP_N
    zl, zh = Z_LIMB
    exit_ = {"box": [[17.5, -3.3, zl], [20.5, -2.5, zh]], "normal": [0, 1, 0], "body": 0}
    far_t = {"box": [[3.0, -2.57, zl], [4.5, -2.53, zh]], "normal": [0, 1, 0], "body": 0}
    floor = {"box": [[2.98, -2.56, -30.0], [3.02, 2.56, 14.0]], "normal": [1, 0, 0], "body": 0}
    bore = {**fe.cyl([PIN[0], PIN[1], 0], [0, 0, 1], PIN[2], tol=0.03), "box": [[0, -20, -17.01], [20, 0, -8.9]], "body": 0}
    pin_s = {**fe.cyl([PIN[0], PIN[1], 0], [0, 0, 1], PIN[2], tol=0.03), "body": 1}
    return dict(
        name="xc_limbclamp_brace", geometry={"py": "docs.fe.crosscheck.limb_clamp:geo"}, material=["7075-T6", "steel"],
        h=1.0, fields=[f"Min(1.0, {h_wall} + 0.3*Max(0, y + 2.3))", f"Min(1.0, {h_wall} + 0.3*Max(0, Sqrt((x-10)^2+(y+7.743)^2) - 3.8))"],
        refine=[dict(at=[12.9, -6.96, -9.15], r=1.0, h=0.25)], h_peak=0.1, curvature=0,
        fix=[fe.fix({"plane": ["z", Z_PIN[0]], "body": 1}), fe.fix({"plane": ["z", Z_PIN[1]], "body": 1}),
             fe.fix({"ball": [19.5, -7.5, -17.0, 0.8], "body": 0}, "z"), fe.fix({"ball": [10.0, 0.0, 22.58, 0.8], "body": 0}, "x")],
        loads=[fe.force(exit_, [0, -Re * F, 0]), fe.force(far_t, [0, -Rf * F, 0]), fe.force(floor, [-n * F, 0, 0])],
        # one increment (frictionless, linear elastic: the path does not matter); penalty 5 x E (penetration ~1 um at
        # 300 MPa); with 20 x E and 4 increments ccx chattered (4 <-> 115 000 contact elements per iteration)
        contacts=[fe.contact(bore, pin_s, mu=0.0, k=5 * 71700.0)], first_inc=1.0,
        peak_in={"box": [[4.0, -5.6, -9.0], [20.0, -2.5, 14.8]]}, allowable=[503.0, 1300.0], clamp_skip=0.0)


REGIONS = {
    "half-bore blind-end corner (tension-wall region)": lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 0] > 4.0) & (X[:, 2] > -9.0) & (X[:, 2] < 14.8),
    "tension wall as a plate": lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 0] > 4.0) & (X[:, 2] > -7.0) & (X[:, 2] < 14.8),
    "tab and wall root": lambda X: (X[:, 2] <= -9.0) & (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) > 3.6),
    "pin end edge (rigid pin, excluded there)": lambda X: (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) <= 3.6) & (X[:, 2] < -8.9),
}


def run(where="winder", which="contact", key=None):
    from tools import fe
    rigid = which == "rigid"
    r = fe.load(key) if key else fe.solve(case_rigid() if rigid else case(), where=where)
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    disp = np.linalg.norm(f["disp"][nb == 0], axis=1)
    reg = {}
    for k, fn in REGIONS.items():
        m = fn(X) & (nb == 0)
        i = int(np.argmax(np.where(m, vm, -1)))
        reg[k] = dict(ccx_MPa=round(float(vm[i]), 1), at=[round(float(v), 2) for v in X[i]], in_house_MPa=round(REF[k], 1),
                      diff_pct=round(100 * (float(vm[i]) / REF[k] - 1), 1), margin_ccx=round(503.0 / float(vm[i]), 2),
                      margin_in_house=round(503.0 / REF[k], 2))
    cp = f.get("cpress")
    arc = None
    if cp is not None:
        on = np.isfinite(cp) & (cp > 1.0) & (nb == 0)
        if on.any():
            ang = np.degrees(np.arctan2(X[on, 1] - PIN[1], X[on, 0] - PIN[0]))
            arc = [round(float(ang.min()), 1), round(float(ang.max()), 1)]
    out = dict(what=__doc__.split("\n\n")[1], load=f"brace, 154 gr E40 (c): clamp {CLAMP_N} N", key=r["key"],
               n_nodes=r["n_nodes"], convergence=r["convergence"], peaks_by_pass=r["peaks_by_pass"], regions=reg,
               peak_contact_MPa=r.get("peak_cpress"), contact_arc_deg=arc, max_penetration_mm=r.get("max_penetration"),
               max_disp_clamp_mm=round(float(disp.max()), 4), reactions=r["reactions"], solve_s=round(r["solve_s"], 1), mem_GB=round(r["mem_GB"], 2),
               labels={"stress": "simulated (CalculiX C3D10, contact)", "loads": "simulated (STR-08 tip resultant, E40 (c))"})
    out["model"] = ("rigid frictionless two-way pin on the loaded arc (as AS-SIZE-FE's springs)" if rigid else
                    "steel pin, frictionless one-way surface-to-surface contact")
    (HERE / "limb_clamp_rigidpin_results.json" if rigid else OUT).write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(reg, indent=1), "\ncontact arc", arc, "peak p", r.get("peak_cpress"))


if __name__ == "__main__":
    a = sys.argv[1:] + [None] * 3
    run(a[0] or "winder", a[1] or "contact", a[2])
