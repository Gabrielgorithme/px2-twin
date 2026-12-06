"""MID-BR: what loads MidPlateV2's front bridge, and how hard, with and without the 66.1 mm2 stow groove.

    python docs/carriage/MID-BR/bridge_study.py --h0 0.35
    python docs/carriage/MID-BR/bridge_study.py --h0 0.2
    python docs/carriage/MID-BR/bridge_study.py --summary     # -> bridge_study_metrics.json (peak memory printed)

Model (labels in the JSON):
- Plate: the whole SliderBody_MidPlateV2 (CAD mesh px2_2026-12-04), plane stress, LST, thickness field from five
  |y| layers (3.5-4.4-5.3-6.2-6.85-7.5): the plate is 4.0 thick in front of x_B -188 and only its outer part goes
  further back. Groove: CAD-CARW's stow sweep + 0.3 (geom.py) removed from the three inner layers (|y| 3.5-6.2) and
  its outer-layer sliver from the two outer ones. 6061-T6 E 68.9 GPa, nu 0.33 (stresses do not depend on E).
- Supports: the rear holes (lever pivot (-229.9, 6.0), (-215.9, 6.0), trigger pins (-195.4, 9.6), (-186.0, 16.0))
  held (assumed: the rear block is screwed and pinned to the body stack). Front block: two bounds, its two screw
  holes free ("front free": OutPlateV2 deforms with MidPlateV2) or held ("front held": a rigid neighbour).
- Loads from the twin's carriage statics (carriage_statics._solve_point, build p2_pick, string force = hook force of
  CAR-W's draw_legs_kink.json at kink 5.05, x 40/35 for E 40; simulated). The carriage takes N1 (front pin) and N2
  (rear pin) normal to the slots with mu 0.2 friction; the plate takes the opposite force on the flank in contact,
  spread over the slider flat (3.0 mm). MidPlateV2's share s of one side: bound s = 1.0 (everything on MidPlateV2);
  CAR-W's lever rule 0.41 and the no-roll stiffness share 0.67 are reported beside it.
- Cases: L1 the cocking stroke (and let-down, friction reversed), L2 the top strip pushed up by the front pin (the
  case CAR-W used; it only arises if N1 < 0), L3 a vertical load on the front block (handling), per newton.
- Reported: peak nodal von Mises and largest principal stress in the bridge window x_B -26..8, z_B 6..23.6
  (2D membrane). bridge_fe3d.py adds the groove's out-of-plane bending.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Point, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "CAR-W"))

import fe2d  # noqa: E402
import geom  # noqa: E402
import car_w_study as S  # noqa: E402
from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402
from px2_twin.sims.carriage_statics.sim import _solve_point  # noqa: E402
from px2_twin.twin.build import build_design, load_definition  # noqa: E402

OUT = HERE / "bridge_study_metrics.json"
E, NU = 68900.0, 0.33
LAYERS = [(3.5, 4.4), (4.4, 5.3), (5.3, 6.2), (6.2, 6.85), (6.85, 7.5)]
INNER = 3                                  # the first three layers are |y| 3.5-6.2 (groove band)
# bridge zone: bridge_zone() (band round the slot arc + grooved front end of the top strip)
REAR_HOLES = [(-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0)]
FRONT_HOLES = [(10.28, 18.0), (9.5, 0.97)]
FLAT = 3.0                                 # slider flat length on the flank (plates_sliders.slider_flat_mm)
Z_FLANK = {"front_low": 14.9, "front_up": 19.1, "rear_low": 2.9, "rear_up": 9.1}
SHARES = {"lever rule (CAR-W)": (11.5 - 9.05) / (11.5 - 5.5), "no roll, slider stiffness ~ contact length": 4.0 / 6.0,
          "bound: all on MidPlateV2": 1.0}


def size_fn(h0):
    def f(xy):
        xy = np.atleast_2d(xy)
        d = (np.maximum(np.maximum(-26.0 - xy[:, 0], xy[:, 0] - 8.0), 0.0)
             + np.maximum(np.maximum(6.0 - xy[:, 1], xy[:, 1] - 23.6), 0.0))
        return np.minimum(h0 + 0.2 * d, 2.5)
    return f


def build(geo, groove, h0):
    secs = [S.xz_section(geo["SliderBody_MidPlateV2#1"], 0.5 * (a + b)) for a, b in LAYERS]
    dom = unary_union(secs).buffer(0)
    if hasattr(dom, "geoms"):
        dom = max(dom.geoms, key=lambda g: g.area)
    P2, T2 = fe.mesh2d(dom, size_fn(h0))
    nodes, tris = fe2d.lst_mesh(P2, T2)
    cen = nodes[tris[:, :3]].mean(1)
    layers = []
    for k, ((a, b), sec) in enumerate(zip(LAYERS, secs)):
        g = sec
        if groove is not None:
            g = g.difference(groove["inner"] if k < INNER else groove["outer"])
        layers.append((g, b - a))
    t = fe2d.thickness_field(cen, layers)
    t = np.maximum(t, 1e-3 * 4.0)          # elements outside every layer (tessellation slivers): near-void
    return dom, nodes, tris, t


def hole_nodes(nodes, centres, r_max=1.8):
    out = []
    for cx, cz in centres:
        d = np.hypot(nodes[:, 0] - cx, nodes[:, 1] - cz)
        r = d[d < r_max].max() if np.any(d < r_max) else None
        if r is None:
            raise RuntimeError(f"no hole at {cx, cz}")
        out.append(np.where((d < r_max) & (d > r - 0.08))[0])
    return np.unique(np.concatenate(out))


def flank_load(nodes, tris, x0, z, F):
    def m(a, b):   # flank edges overlapping the slider flat (edges are up to 2.5 long far from the bridge)
        # the lower front flank drops from z 14.9 forward of x -29.9 (closer-stub branch): take the edge there
        return ((np.abs(a[:, 1] - z) < 0.7) & (np.abs(b[:, 1] - z) < 0.7)
                & (np.maximum(a[:, 0], b[:, 0]) > x0 - FLAT / 2)
                & (np.minimum(a[:, 0], b[:, 0]) < x0 + FLAT / 2))
    f, _ = fe2d.edge_load(nodes, tris, m, F)
    return f


def peak(nodes, s, mask):
    vm, p1 = fe2d.vm2(s), fe2d.p1_2(s)
    k = np.argmax(np.where(mask, vm, -1))
    k1 = np.argmax(np.where(mask, p1, -1e9))
    return dict(vm_MPa=float(vm[k]), at_vm=[round(float(v), 2) for v in nodes[k]],
                p1_MPa=float(p1[k1]), at_p1=[round(float(v), 2) for v in nodes[k1]])


_LOADS_CACHE: dict = {}


def stroke_loads(mu_sign=1.0):
    if mu_sign in _LOADS_CACHE:
        return _LOADS_CACHE[mu_sign]
    _LOADS_CACHE[mu_sign] = _stroke_loads(mu_sign)
    return _LOADS_CACHE[mu_sign]


def _stroke_loads(mu_sign=1.0):
    """(front pin x, F_front (x, z) on ONE side's plates, rear pin x, F_rear, flank names) over the stroke, E 40."""
    d = build_design(load_definition("p2_pick"))
    if mu_sign != 1.0:
        d = d.model_copy(update={"plates_sliders": d.plates_sliders.model_copy(update={"mu": d.plates_sliders.mu * mu_sign})})
    cg = d.carriage
    runs = json.loads((ROOT / "docs" / "carriage" / "CAR-W" / "draw_legs_kink.json").read_text(encoding="utf-8"))["runs"]
    rows = runs["5.05"]["rows"]
    idx = sorted(set(list(range(0, len(rows), max(1, len(rows) // 16))) + [len(rows) - 1]))
    out = []
    mu = d.plates_sliders.mu
    for i in idx:
        r = rows[i]
        F = r["hook_N"] * 40.0 / 35.0
        xR = r["string_x_B"] - cg.hx
        sol = _solve_point(d, xR, F)
        N1, N2 = sol["N1"], sol["N2"]
        s1, s2 = math.copysign(1, N1), math.copysign(1, N2)
        # force on the plates (both sides) = - force on the carriage; per side / 2
        f1 = -np.array([mu * s1 * N1, N1]) / 2.0
        f2 = -np.array([mu * s2 * N2, N2]) / 2.0
        out.append(dict(string_x_B=r["string_x_B"], F_N=F, N1_N=N1, N2_N=N2, xF=xR + cg.dx, xR=xR,
                        f_front=f1, f_rear=f2,
                        flank_front="front_low" if N1 > 0 else "front_up",
                        flank_rear="rear_low" if N2 > 0 else "rear_up"))
    return out


def bridge_zone():
    """MidPlateV2's bridge band (R 18.9-27 about the arc centre, 0-70 deg from vertical) and the grooved front end of
    the top strip (x -26..-15, z 18.9-23.6). The rear slot's front end (R3.1 at x -16.7) is reported apart."""
    cxa, cza = geom.ARC_C
    ang = np.radians(np.linspace(0.0, 70.0, 71))
    outer = [(cxa + 27.0 * math.sin(a), cza + 27.0 * math.cos(a)) for a in ang]
    inner = [(cxa + 18.9 * math.sin(a), cza + 18.9 * math.cos(a)) for a in ang[::-1]]
    from shapely.geometry import Polygon
    return unary_union([Polygon(outer + inner), box(-26.0, 18.9, -15.0, 23.6)]).intersection(box(-30, 5, 9.5, 23.6))


def build_out(geo, h0):
    sec = S.xz_section(geo["SliderBody_OutPlateV2#1"], 11.5).buffer(0)
    if hasattr(sec, "geoms"):
        sec = max(sec.geoms, key=lambda g: g.area)
    # drop the tessellated R0.4 pin hole at (-218.0, 9.5) (far from the front; triangle fails on it)
    from shapely.geometry import Polygon
    sec = Polygon(sec.exterior, [i for i in sec.interiors if Polygon(i).area > 1.0]).simplify(0.005)
    # OutPlateV2 only supplies the coupling stiffness: 0.6 mm at its front whatever the Mid level (memory)
    P2, T2 = fe.mesh2d(sec, size_fn(0.6))
    nodes, tris = fe2d.lst_mesh(P2, T2)
    return sec, nodes, tris, np.full(len(tris), 2.0)


def ring_weights(nodes, centre, r_max=1.8):
    d = np.hypot(nodes[:, 0] - centre[0], nodes[:, 1] - centre[1])
    r = d[d < r_max].max()
    idx = np.where((d < r_max) & (d > r - 0.08))[0]
    return idx, np.full(len(idx), 1.0 / len(idx))


def tie_matrix(nodes_a, nodes_b, off_b, n_dof, k=1.0e7):
    """Penalty tie: mean displacement of each front-hole ring on plate a = that on plate b (FrontSpacer + M3x25)."""
    rows, cols, vals = [], [], []
    r = 0
    for c in FRONT_HOLES:
        ia, wa = ring_weights(nodes_a, c)
        ib, wb = ring_weights(nodes_b, c)
        for comp in (0, 1):
            rows += [r] * (len(ia) + len(ib))
            cols += list(2 * ia + comp) + list(2 * (ib + off_b) + comp)
            vals += list(wa) + list(-wb)
            r += 1
    import scipy.sparse as sp
    C = sp.csr_matrix((vals, (rows, cols)), shape=(r, n_dof))
    return k * (C.T @ C)


def run(h0, geo, groove_polys):
    import scipy.sparse as sp
    zone = bridge_zone()
    slot_end = Point(-16.73, 6.0).buffer(3.6)
    res = {}
    so, no, to, tout = build_out(geo, h0)
    Ko = fe2d.assemble(no, to, tout, E, NU)
    for gname, groove in (("as drawn", None), ("groove 66.1", groove_polys)):
        dom, nodes, tris, t = build(geo, groove, h0)
        Km = fe2d.assemble(nodes, tris, t, E, NU)
        nm = len(nodes)
        tn = np.zeros(nm)
        np.maximum.at(tn, tris.ravel(), np.repeat(t, 6))
        solid = tn > 0.5
        in_zone = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1]) & solid
        in_end = shapely.contains_xy(slot_end, nodes[:, 0], nodes[:, 1]) & solid
        out_zone = shapely.contains_xy(zone, no[:, 0], no[:, 1])
        rh_m, fh_m = hole_nodes(nodes, REAR_HOLES), hole_nodes(nodes, FRONT_HOLES)
        rh_o = hole_nodes(no, REAR_HOLES) + nm
        ndof = 2 * (nm + len(no))
        Kc = sp.block_diag([Km, Ko]).tocsr()
        supports = {
            "Mid alone, front free (bound)": (Km, np.concatenate([2 * rh_m, 2 * rh_m + 1]), False),
            "Mid + OutPlateV2 tied at the front screws": (Kc + tie_matrix(nodes, no, nm, ndof),
                                                          np.concatenate([2 * rh_m, 2 * rh_m + 1, 2 * rh_o, 2 * rh_o + 1]), True),
            "Mid alone, front held (bound)": (Km, np.concatenate([2 * np.r_[rh_m, fh_m], 2 * np.r_[rh_m, fh_m] + 1]), False),
        }
        for sname, (K, fixed, coupled) in supports.items():
            import gc
            gc.collect()
            sol = fe2d.Solver(K, fixed)
            n_all = K.shape[0]
            key = f"{gname} | {sname}"
            r = {"n_nodes": int(n_all // 2)}

            def evaluate(u):
                sm = fe2d.stresses(nodes, tris, u[:2 * nm], E, NU)
                out = {"bridge": peak(nodes, sm, in_zone), "rear_slot_end": peak(nodes, sm, in_end)}
                if coupled:
                    out["out_front"] = peak(no, fe2d.stresses(no, to, u[2 * nm:], E, NU), out_zone)
                return out

            def pin_force(xF, xR, f_front, f_rear, flank_f, flank_r, share):
                f = np.zeros(n_all)
                f[:2 * nm] += share * (flank_load(nodes, tris, xF, Z_FLANK[flank_f], f_front)
                                       + flank_load(nodes, tris, xR, Z_FLANK[flank_r], f_rear))
                if coupled:
                    f[2 * nm:] += (1 - share) * (flank_load(no, to, xF, Z_FLANK[flank_f], f_front)
                                                 + flank_load(no, to, xR, Z_FLANK[flank_r], f_rear))
                return f

            shares = SHARES if coupled else {"bound: all on MidPlateV2": 1.0}
            for lname, mus in (("L1 cocking", 1.0), ("L1 let-down (friction reversed)", -1.0)):
                loads = stroke_loads(mus)
                per_share = {}
                for shn, sh in shares.items():
                    rows = []
                    for p in loads:
                        ev = evaluate(sol.solve(pin_force(p["xF"], p["xR"], p["f_front"], p["f_rear"],
                                                          p["flank_front"], p["flank_rear"], sh)))
                        rows.append(dict(string_x_B=round(p["string_x_B"], 2), F_E40_N=round(p["F_N"], 1),
                                         N1_N=round(p["N1_N"], 1), N2_N=round(p["N2_N"], 1),
                                         flank_front=p["flank_front"], flank_rear=p["flank_rear"],
                                         bridge_vm=round(ev["bridge"]["vm_MPa"], 2), bridge_p1=round(ev["bridge"]["p1_MPa"], 2),
                                         bridge_at=ev["bridge"]["at_vm"], slot_end_vm=round(ev["rear_slot_end"]["vm_MPa"], 2),
                                         out_front_vm=round(ev["out_front"]["vm_MPa"], 2) if coupled else None))
                    w = max(rows, key=lambda q: q["bridge_vm"])
                    per_share[shn] = dict(share=round(sh, 3), worst=w, rows=rows)
                r[lname] = dict(by_share=per_share,
                                any_front_pin_on_top_strip=any(p["flank_front"] == "front_up" for p in loads))
            # L2: top strip pushed up by the front pin, 1 N on the side (MidPlateV2 share 1 bound)
            l2 = {}
            for xF in (-22.34, -40.0, -80.0, -133.34):
                f = np.zeros(n_all)
                f[:2 * nm] = flank_load(nodes, tris, xF, Z_FLANK["front_up"], [0.0, 1.0])
                ev = evaluate(sol.solve(f))
                l2[str(xF)] = dict(vm_per_N=round(ev["bridge"]["vm_MPa"], 3), p1_per_N=round(ev["bridge"]["p1_MPa"], 3),
                                   at=ev["bridge"]["at_vm"])
            r["L2 strip up, per N on MidPlateV2"] = l2
            if sname != "Mid alone, front held (bound)":
                f = np.zeros(n_all)
                f[:2 * nm], _ = fe2d.edge_load(nodes, tris, lambda a, b: (np.hypot(a[:, 0] - 9.5, a[:, 1] - 0.97) < 1.75)
                                               & (np.hypot(b[:, 0] - 9.5, b[:, 1] - 0.97) < 1.75), [0.0, -1.0])
                ev = evaluate(sol.solve(f))
                r["L3 front block 1 N down (on MidPlateV2's lower screw)"] = dict(vm_per_N=round(ev["bridge"]["vm_MPa"], 3),
                                                                                  at=ev["bridge"]["at_vm"])
            sol.free()
            del sol
            r["dofs"] = int(K.shape[0])
            r["memory_after_case"] = fe2d.peak_memory_GB()
            res[key] = r
            wk = r["L1 cocking"]["by_share"]["bound: all on MidPlateV2"]["worst"]
            print(h0, key, "L1 share1 bridge", wk["bridge_vm"], wk["bridge_at"], "L2@-22", l2["-22.34"]["vm_per_N"], flush=True)
    return res


def main(argv=None):
    """One mesh level per process (memory): --h0 0.35 then --h0 0.2, then --summary merges them."""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--h0", type=float)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    if not a.summary:
        t0 = time.time()
        geo, plate, cx = geom.load_all()
        g = geom.groove_polys(geo, plate, cx)
        lvl = run(a.h0, geo, g)
        part = HERE / f"bridge_study_h{a.h0}.json"
        part.write_text(json.dumps({"h0": a.h0, "results": lvl, "runtime_s": round(time.time() - t0, 1),
                                    "memory": fe2d.peak_memory_GB()}, indent=1, default=float),
                        encoding="utf-8", newline=chr(10))
        print("peak memory", fe2d.peak_memory_GB(), flush=True)
        return
    levels = {}
    mem = {}
    for h in ("0.35", "0.2"):
        j = json.loads((HERE / f"bridge_study_h{h}.json").read_text(encoding="utf-8"))
        levels[h], mem[h] = j["results"], j["memory"]
    out = {"task": "MID-BR", "doc": __doc__.split(chr(10) * 2)[1], "shares": {k: round(v, 3) for k, v in SHARES.items()},
           "peak_memory_by_level": mem, "levels": levels}
    a_, b_ = levels["0.35"], levels["0.2"]
    out["convergence_h0_0.35_vs_0.2"] = {
        k: {"L1 cocking bridge vm, share 1": [a_[k]["L1 cocking"]["by_share"]["bound: all on MidPlateV2"]["worst"]["bridge_vm"],
                                              b_[k]["L1 cocking"]["by_share"]["bound: all on MidPlateV2"]["worst"]["bridge_vm"]],
            "L2 at -22.34 vm/N": [a_[k]["L2 strip up, per N on MidPlateV2"]["-22.34"]["vm_per_N"],
                                  b_[k]["L2 strip up, per N on MidPlateV2"]["-22.34"]["vm_per_N"]]} for k in b_}
    out["labels"] = {"stress": "simulated (plane-stress LST, membrane only)", "loads": "simulated (twin carriage statics, "
                     "E 40 scaled, assumed) with assumed share and supports", "geometry": "CAD mesh + CAD-CARW groove"}
    OUT.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline=chr(10))
    print(json.dumps(out["convergence_h0_0.35_vs_0.2"], indent=1))


if __name__ == "__main__":
    main()
