"""SEAR-7075C: 2D FE of one sear cheek in 7075-T6 under the 600 N latch load (CalculiX via tools/fe, Winder).

Why: SEAR-7075/7075B's failing 600 N rows (S9' upper cheek 486 MPa, S12 pivot bore 473.5 MPa, against the guaranteed
minimum Rp0.2 460) sit in the cheeks' latch load path, which no stop route touches. Their 3D FE was made on the CAD-D2
sear (roller axle in the centre plate's fork, torque handed over by the lock pin). SEAR-BUSH has since put the axle in
the cheeks, so the latch load now closes inside each cheek. This script solves the cheek as a plane-stress slab:
  - "d2"     : CAD-D2 cheek (docs/cad/CAD-D2 read-back), FE-TRIG loads (N_ns 1012.4, N_st 380.3), the cheek's share of
               the torque handed to the centre plate through the lock pin. Calibrates 2D against SEAR-7075's 3D peak.
  - "bush_m" : the same for the -y cheek, which carries design S's lobe step cut (weaker near S9).
  - "bush"   : today's +y cheek (SEAR-CHK's read-back of Sear.SLDPRT as SEAR-BUSH saved it), nose dowel and axle in the
               cheek, SEAR-BUSH's N_st 427.7 N at 600 N mu 0.30 (N_ns 1012.4, the friction share rebalanced).
  - "deep"   : today's cheek with the head grown outward by DEEP mm where the cheek band is free over the whole swing
               (routes that take the stop off the head: R3; see routes.py), same loads as "bush".
Each cheek carries half of each pin load (the nut loads the dowel between the cheeks; symmetric). Slab T_SLAB thick,
plane stress (Z held on one face). Loads: fe.bearing (cosine law) at the nose dowel, the axle (bush, deep) or the lock
pin (d2); pivot = rigid frictionless pin (radial hold) with one tangential stabilizer node off the bore (the loads are
moment-balanced, so it carries ~0). Linear elastic, so the result is material-independent for these force loads:
read against 7075-T6.
Two densities per case (h_spot 0.10 and 0.05 at every read spot) -> convergence per spot.

    python docs/sear_7075c/cheek_fe.py            -> docs/sear_7075c/cheek_fe.json
Labels: geometry measured (CAD read-backs), loads simulated (latch twin / FE-TRIG), stresses simulated (FE).
"""
import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from tools import fe  # noqa: E402

T_SLAB = 0.08
T_CHEEK = 1.75
PS = (-195.4327, 9.5901)
NOSE = (-192.1337, 15.1907)
LOCK = (-199.47338, 11.06079)
AXLE_D2 = (-201.86425, 0.65111)
AXLE_BUSH = (-201.8449, 0.6459)
N_NS_XZ = np.array([-0.0428, 0.9991])
T_NS_XZ = np.array([0.9991, 0.0428])
N_ST_XZ = np.array([0.9637, -0.2668])
N_NS_600 = 1012.4
N_ST_D2_600 = 380.3
N_ST_BUSH_600 = 427.7
DEEP = 1.0
CKPT = ROOT / "scratch" / "sear7075c_cheek_ckpt.json"
# read spots (frame B x, z) and radii: S9 = SEAR-7075's upper-cheek box; S12 = pivot bore; F3 = nose-dowel hole edge
SPOTS = {"S9_upper_cheek": dict(box=(-198.4, 12.2, -195.8, 14.5)),
         "S12_pivot_bore": dict(ring=(PS, 1.5, 0.45)),
         "F3_nose_hole": dict(ring=(NOSE, 1.5, 0.45)),
         "lug_axle_hole": dict(ring=(AXLE_BUSH, 1.0, 0.45)),
         "lock_hole": dict(ring=(LOCK, 0.75, 0.40))}


def _circle(c, r, n=128):
    from shapely.geometry import Point
    return Point(c).buffer(r, n)


def profile(variant):
    from shapely.geometry import Polygon, box
    if variant == "d2":
        import verify_contact as V
        P, _ = V.plates_B()
        g = Polygon(P["cheek"].exterior.coords) if hasattr(P["cheek"], "exterior") else P["cheek"]
        for c, r in ((PS, 1.5), (NOSE, 1.5), (LOCK, 0.75)):
            g = g.difference(_circle(c, r))
        return g
    which = "cheek_m" if variant == "bush_m" else "cheek_p"
    p = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"][which]
    g = Polygon(p["exterior"], p["holes"])
    if variant == "deep":
        g = deep_head(g)
    return g


def deep_head(g, d=DEEP):
    """Grow the head outward by d where the cheek band stays free (TRIG-STOPS2's cheek-band obstacles over the swing,
    without the sear-stop sleeve, which route R3 deletes), inside the head box; outside corners rounded R0.5."""
    from shapely.geometry import box
    import geom2 as G
    free = free_cheek_band()
    grow = g.buffer(d, 64, join_style=1).intersection(box(-200.6, 11.4, -188.0, 20.0)).difference(free)
    out = g.union(grow)
    out = out.buffer(-0.5, 32).buffer(0.5, 32).union(g)          # tool radius on new outside corners
    for c, r in ((PS, 1.5), (NOSE, 1.5), (LOCK, 0.75), (AXLE_BUSH, 1.0)):
        out = out.difference(_circle(c, r))
    return out


_FREE = None


def free_cheek_band():
    """Region the cheek may NOT enter (grown by the 0.2 running clearance): TRIG-STOPS2's obstacles for the cheek band
    swept over the sear's swing (-47..+3.5 deg), without design S's sleeve (route R3 has no upper stop)."""
    global _FREE
    if _FREE is None:
        import geom2 as G
        from shapely import affinity
        from shapely.ops import unary_union
        O = G.obstacles()
        O["nut_stop_F"] = _circle((-192.0, 22.4), 1.5, 64)
        E = unary_union(list(O.values()))
        reg = unary_union([affinity.rotate(E, -47.0 + 0.5 * k, origin=PS) for k in range(101)])
        _FREE = reg.buffer(G.CLEAR, 32)
    return _FREE


HOLES = {"d2": ((PS, 1.5), (NOSE, 1.5), (LOCK, 0.75)),
         "bush": ((PS, 1.5), (NOSE, 1.5), (LOCK, 0.75), (AXLE_BUSH, 1.0))}


def slab(gmsh, variant="bush"):
    """The cheek's outer profile (simplified to 5 um: no sub-0.1 mm facets, which made the 0.2 mm slab mesh explode)
    with its pin holes as true circles."""
    from shapely.geometry import Polygon
    g = Polygon(profile(variant).exterior.coords).simplify(0.005, preserve_topology=True)
    occ = gmsh.model.occ
    pts = [occ.addPoint(x, y, 0.0) for x, y in list(g.exterior.coords)[:-1]]
    lines = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    outer = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    disks = [(2, occ.addDisk(c[0], c[1], 0.0, r, r)) for c, r in HOLES["d2" if variant == "d2" else "bush"]]
    cut, _ = occ.cut([(2, outer)], disks)
    occ.extrude(cut, 0, 0, T_SLAB)
    occ.synchronize()


def latch_loads(variant):
    """Per-cheek forces (N, full cheek) on the nose dowel hole and on the axle or lock-pin hole, moment-balanced about
    the pivot. Nose dowel: N_ns along N_NS + T_ns along T_NS (friction share solved by balance, as FE-TRIG)."""
    r_ns = np.subtract(NOSE, PS)
    if variant == "d2":
        ax, N_st = AXLE_D2, N_ST_D2_600
    else:
        ax, N_st = AXLE_BUSH, N_ST_BUSH_600
    r_st = np.subtract(ax, PS)
    F_st = -N_st * N_ST_XZ
    M_st = r_st[0] * F_st[1] - r_st[1] * F_st[0]
    m_n = r_ns[0] * N_NS_XZ[1] - r_ns[1] * N_NS_XZ[0]
    m_t = r_ns[0] * T_NS_XZ[1] - r_ns[1] * T_NS_XZ[0]
    T_ns = -(N_NS_600 * m_n + M_st) / m_t
    F_ns = N_NS_600 * N_NS_XZ + T_ns * T_NS_XZ
    out = {"F_ns_total_N": F_ns.tolist(), "T_ns_N": float(T_ns), "F_st_total_N": F_st.tolist(), "N_st_N": N_st}
    if variant == "d2":
        # the cheeks hand the torque of F_st on to the centre plate through the lock pin: per cheek, the lock pin
        # force balances half of F_ns's moment (tangential, as SEAR-CHK)
        M_half = 0.5 * (r_ns[0] * F_ns[1] - r_ns[1] * F_ns[0])
        rl = np.subtract(LOCK, PS)
        Rl = float(np.hypot(*rl))
        t_hat = np.array([-rl[1], rl[0]]) / Rl
        F_l = -M_half / Rl * t_hat
        out["cheek"] = {"nose": (0.5 * F_ns).tolist(), "lock": F_l.tolist()}
    else:
        out["cheek"] = {"nose": (0.5 * F_ns).tolist(), "axle": (0.5 * F_st).tolist()}
    return out


def case(variant, h_spot):
    L = latch_loads(variant)
    k = T_SLAB / T_CHEEK
    ld = [fe.bearing(fe.cyl([NOSE[0], NOSE[1], 0.0], [0, 0, 1], 1.5, tol=0.02), [*(np.array(L["cheek"]["nose"]) * k), 0.0])]
    if variant == "d2":
        ld.append(fe.bearing(fe.cyl([LOCK[0], LOCK[1], 0.0], [0, 0, 1], 0.75, tol=0.02),
                             [*(np.array(L["cheek"]["lock"]) * k), 0.0]))
        ax = AXLE_D2
    else:
        ld.append(fe.bearing(fe.cyl([AXLE_BUSH[0], AXLE_BUSH[1], 0.0], [0, 0, 1], 1.0, tol=0.02),
                             [*(np.array(L["cheek"]["axle"]) * k), 0.0]))
        ax = AXLE_BUSH
    fix = [fe.fix(fe.cyl([PS[0], PS[1], 0.0], [0, 0, 1], 1.5, tol=0.02), "x", cyl=[[PS[0], PS[1], 0.0], [0, 0, 1]]),
           fe.stabilize([PS[0] - 2.6, PS[1] - 0.6, T_SLAB / 2], "x", label="tangential stabilizer"),
           fe.fix(fe.plane("z", 0.0), "z")]
    refine = [dict(at=[-197.1, 13.35, T_SLAB / 2], r=1.2, h=h_spot), dict(at=[PS[0], PS[1], T_SLAB / 2], r=1.9, h=h_spot),
              dict(at=[NOSE[0], NOSE[1], T_SLAB / 2], r=1.9, h=h_spot)]
    if variant != "d2":
        refine.append(dict(at=[ax[0], ax[1], T_SLAB / 2], r=1.3, h=h_spot))
    else:
        refine.append(dict(at=[LOCK[0], LOCK[1], T_SLAB / 2], r=1.1, h=h_spot))
    return dict(name=f"s7075c_cheek_{variant}_h{int(round(h_spot * 1000)):03d}",
                geometry={"py": "docs.sear_7075c.cheek_fe:slab", "args": {"variant": variant}, "cache_tag": "s7075c_v3"},
                material={"E": 71700.0, "nu": 0.33, "Sy": 460.0}, h=0.30, refine=refine, fix=fix, loads=ld,
                peak_in={"box": [[-198.4, 12.2, -1], [-195.8, 14.5, 1]]}, allowable=460.0)


def spots(r):
    f = r.fields()
    X, vm, St = np.asarray(f["nodes"]), np.asarray(f["vm"]), np.asarray(f["stress"])
    M = np.zeros((len(St), 3, 3))
    for a, (i_, j_) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
        M[:, i_, j_] = M[:, j_, i_] = St[:, a]
    ev = np.linalg.eigvalsh(M)
    out = {}
    for name, s in SPOTS.items():
        if "box" in s:
            x0, z0, x1, z1 = s["box"]
            m = (X[:, 0] >= x0) & (X[:, 0] <= x1) & (X[:, 1] >= z0) & (X[:, 1] <= z1)
        else:
            (cx, cz), R, w = s["ring"]
            d = np.hypot(X[:, 0] - cx, X[:, 1] - cz)
            m = (d >= R - 0.01) & (d <= R + w)
        if not m.any():
            continue
        i = int(np.argmax(np.where(m, vm, -1)))
        it = int(np.argmax(np.where(m, ev[:, 2], -1e9)))
        out[name] = {"vm_MPa": round(float(vm[i]), 1), "at": [round(float(v), 3) for v in X[i]],
                     "principals_at_vm_peak_MPa": [round(float(ev[i, 2]), 1), round(float(ev[i, 0]), 1)],
                     "max_principal_MPa": round(float(ev[it, 2]), 1), "max_principal_at": [round(float(v), 3) for v in X[it]]}
    U = np.asarray(f["disp"], float)

    def rim_mean(c, R):
        d = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
        m = np.abs(d - R) < 0.03
        return U[m, :2].mean(axis=0)
    un = rim_mean(NOSE, 1.5)
    ua = rim_mean(AXLE_BUSH, 1.0) if np.any(np.abs(np.hypot(X[:, 0] - AXLE_BUSH[0], X[:, 1] - AXLE_BUSH[1]) - 1.0) < 0.03) else rim_mean(LOCK, 0.75)
    up = rim_mean(PS, 1.5)
    out["disp_um"] = {"nose_minus_pivot": [round(1000 * float(v), 2) for v in (un - up)],
                      "nose_minus_axle_or_lock": [round(1000 * float(v), 2) for v in (un - ua)],
                      "nose_minus_axle_or_lock_mag": round(1000 * float(np.hypot(*(un - ua))), 2)}
    out["body_max_vm_MPa"] = round(float(vm.max()), 1)
    out["body_max_at"] = [round(float(v), 3) for v in X[int(np.argmax(vm))]]
    del f, X, vm, St, M, ev
    gc.collect()
    return out


def main():
    where = "local" if "--local" in sys.argv else "winder"
    ck = json.loads(CKPT.read_text()) if CKPT.exists() else {}
    out = {"_labels": "geometry measured (CAD read-backs); loads simulated (FE-TRIG / SEAR-BUSH latch twin); stresses "
                      "simulated (CalculiX 2D plane-stress slab, tools/fe)", "slab_mm": T_SLAB, "deep_mm": DEEP,
           "loads_600N_mu030": {v: latch_loads(v) for v in ("d2", "bush")}, "runs": {}}
    for variant in ("d2", "bush", "bush_m", "deep"):
        for h in (0.10, 0.05):
            c = case(variant, h)
            if c["name"] in ck:
                out["runs"][c["name"]] = ck[c["name"]]
                print(c["name"], "cached", flush=True)
                continue
            r = fe.solve(c, where=where)
            res = {"key": r["key"], "peak_vm_MPa": r.peak_vm, "peak_at": r.peak_at, "reaction_audit": r.reaction_audit,
                   "warnings": r.warnings, "spots": spots(r), "area_mm2": round(profile(variant).area, 3)}
            ck[c["name"]] = res
            CKPT.parent.mkdir(exist_ok=True)
            CKPT.write_text(json.dumps(ck, indent=1, default=str), encoding="utf-8", newline="\n")
            out["runs"][c["name"]] = res
            print(c["name"], json.dumps(res["spots"], default=str)[:400], flush=True)
            del r
            gc.collect()
    conv = {}
    for variant in ("d2", "bush", "bush_m", "deep"):
        a, b = out["runs"][f"s7075c_cheek_{variant}_h100"]["spots"], out["runs"][f"s7075c_cheek_{variant}_h050"]["spots"]
        conv[variant] = {k: round(100.0 * (b[k]["vm_MPa"] - a[k]["vm_MPa"]) / a[k]["vm_MPa"], 2)
                         for k in a if isinstance(a[k], dict) and "vm_MPa" in a[k] and k in b}
    out["convergence_pct_h100_to_h050"] = conv
    (HERE / "cheek_fe.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
