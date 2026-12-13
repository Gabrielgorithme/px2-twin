"""FE-1212 session 8 (coordinator 12-12 22:30): the cam's corner region (raised floor, floor/lobe R0.3, R4.5 window
corner) converged on a SUBMODEL driven by a finished full-model solve, instead of the full model's pass 2 (6.4 GB).

Geometry: the trial STEP (frame B, cam1212_geom) intersected with a frame-B box, minus the cylinder d_H1 < R_H1CUT
about the H1 post (the post's cable-side cord bearing acts on d_H1 7.22 +- 0.78, z_part -3.6..-0.6, toward this
region, so it stays outside). Every cut face (the box planes, the cylinder) takes, node by node, the displacement of
the global solve (fe.fix_field, C3D10 shape functions). No cord load, pin or z support lies inside the box (checked
in `check_no_loads`); the only body force left out is the cam's D'Alembert spin load (3749 N.mm over the whole cam,
< 0.1 % of the cord loads on this little volume: negligible).

Mesh: run_cam1212's fields (fillet skins, the trial's h 0.06 tubes) plus balls r R_BALL at the spots read on the
global solve, at h HP (density A, = the full model's pass-2 size) and HP/2 (density B). Convergence by
fe.check_convergence between A and B at each spot. Cut checks: the stress on the cut faces against the global field
there, and a larger box (BOX_OUT) at density B: its peaks against the base box's.

  PX2_CAM_STEP=... PX2_CAM_TRIAL=... python docs/fe/fe1212/cam_sub.py <global_key> <out tag>
"""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from docs.fe.fe1212 import run_cam1212 as R  # noqa: E402
from tools import fe  # noqa: E402

HERE = Path(__file__).resolve().parent
ZB0 = float(R.Z_B0)
Z_LO, Z_HI = ZB0 - 5.0, ZB0 + 6.0  # beyond the cam's faces: only the side planes and the cylinder cut
BOX = [[-67.5, 66.0, Z_LO], [-61.5, 74.0, Z_HI]]       # frame B, around the floor/lobe line (-63.5, 71.8)..(-65.8, 67.3)
BOX_OUT = [[-68.5, 65.0, Z_LO], [-60.5, 75.0, Z_HI]]   # every side plane 1 mm further out
if os.environ.get("PX2_SUB_BOX"):  # session 15: "x0,y0,x1,y1" frame B; density B in the 6 x 8 mm box needs > 9 GB
    _bx = [float(v) for v in os.environ["PX2_SUB_BOX"].split(",")]
    BOX = [[_bx[0], _bx[1], Z_LO], [_bx[2], _bx[3], Z_HI]]
    BOX_OUT = [[_bx[0] - 1.0, _bx[1] - 1.0, Z_LO], [_bx[2] + 1.0, _bx[3] + 1.0, Z_HI]]
R_H1CUT = float(os.environ.get("PX2_SUB_RH1", "8.1"))
# session 21: PX2_SUB_ZSTEP (part z) stops the H1 cylinder cut at that height: above it the submodel keeps the solid
# inside r_h1 and the cut is the plane z = ZSTEP (inside r_h1). The edge-211 spot (part z ~0) lies 0.09-0.16 mm off
# the r 8.1 cylinder; the cable load (item 12) sits at part z <= -0.62, so a step at -0.62 keeps it out.
Z_STEP = (ZB0 + float(os.environ["PX2_SUB_ZSTEP"])) if os.environ.get("PX2_SUB_ZSTEP") else None


def d_h1_cut(X: np.ndarray, r_h1: float = R_H1CUT, z_step: float | None = None) -> np.ndarray:
    """Distance (mm) from frame-B points to the H1 cut: the cylinder r_h1, or with z_step the cylinder below z_step
    and the plane z_step inside r_h1 (points in the kept solid only)."""
    z_step = Z_STEP if z_step is None else z_step
    rr = np.hypot(X[:, 0] - R.H1_C_B[0], X[:, 1] - R.H1_C_B[1]) - r_h1
    if z_step is None:
        return np.abs(rr)
    dz = X[:, 2] - z_step
    return np.where(dz <= 0, np.abs(rr), np.where(rr <= 0, np.abs(dz), np.hypot(rr, dz)))
EXTRA_KEEP_MM = 0.5  # session 21: extra-ball readings skip nodes this close to a cut face
SUB_SPOTS = ("floor_lobe_R02", "corner1_new", "r22_corner1")


def build_cam_sub(gmsh, step: str, box: list, r_h1: float = R_H1CUT, z_step: float | None = None) -> None:
    from docs.fe.fe1212.cam1212_geom import build_leftcam1212_B
    occ = gmsh.model.occ
    build_leftcam1212_B(gmsh, step=step)
    vols = gmsh.model.getEntities(3)
    (x0, y0, z0), (x1, y1, z1) = box
    b = occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)
    h1 = R.H1_C_B
    zt = (z_step if z_step is not None else z1)
    c = occ.addCylinder(float(h1[0]), float(h1[1]), z0, 0.0, 0.0, zt - z0, r_h1)
    cut, _ = occ.cut([(3, b)], [(3, c)])
    out, _ = occ.intersect(vols, cut)
    occ.synchronize()
    # keep the corner piece only: the box also catches a 0.12 mm3 chip of the hub's cable-side face (z_part -3.9),
    # not connected to it inside the box
    keep = max(out, key=lambda d: occ.getMass(*d))
    occ.remove([d for d in out if d != keep], recursive=True)
    occ.synchronize()


_PLANES: dict = {}


def _planes_cut(box: list, r_h1: float) -> set:
    """Session 11: the box planes the trimmed solid really reaches (the H1 cylinder can take a whole side, e.g.
    y 66 on trial 9: a selector on a missing plane makes fe stop with 'matches no face')."""
    k = (json.dumps(box), r_h1)
    if k not in _PLANES:
        import gmsh
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            build_cam_sub(gmsh, R.CAM_STEP, box, r_h1, Z_STEP)
            found = set()
            for _, tag in gmsh.model.getEntities(2):
                bb = gmsh.model.getBoundingBox(2, tag)
                for i, a in enumerate("xy"):
                    if bb[3 + i] - bb[i] < 1e-4:
                        found.add((a, round(bb[i], 6)))
                if gmsh.model.getType(2, tag) == "Cylinder":  # session 21: the H1 cut face, if the solid reaches it
                    lo_, hi_ = gmsh.model.getParametrizationBounds(2, tag)
                    q = gmsh.model.getValue(2, tag, [(lo_[0] + hi_[0]) / 2, (lo_[1] + hi_[1]) / 2])
                    if abs(np.hypot(q[0] - R.H1_C_B[0], q[1] - R.H1_C_B[1]) - r_h1) < 1e-3:
                        found.add(("cyl", r_h1))
            (x0, y0, _), (x1, y1, _) = box
            _PLANES[k] = {(a, v) for a, v in (("x", x0), ("x", x1), ("y", y0), ("y", y1))
                          if any(fa == a and abs(fv - v) < 1e-3 for fa, fv in found)} | (found & {("cyl", r_h1)})
        finally:
            gmsh.finalize()
        print("cut planes reached:", sorted(_PLANES[k], key=str), flush=True)
    return _PLANES[k]


def cut_faces(box: list, r_h1: float = R_H1CUT) -> list[dict]:
    (x0, y0, z0), (x1, y1, z1) = box
    lo, hi = [x0 - 0.1, y0 - 0.1, z0 - 0.1], [x1 + 0.1, y1 + 0.1, z1 + 0.1]
    planes = [(a, v) for a, v in (("x", x0), ("x", x1), ("y", y0), ("y", y1)) if (a, v) in _planes_cut(box, r_h1)]
    sel = [{"plane": [a, v], "tol": 0.02, "box": [lo, hi]} for a, v in planes]
    if Z_STEP is None:
        sel.append({"cyl": [R.H1_C_B.tolist(), [0.0, 0.0, 1.0], r_h1], "tol": 0.02, "box": [lo, hi]})
    else:
        if ("cyl", r_h1) in _planes_cut(box, r_h1):  # session 21: below the step the box may hold no solid at r_h1
            sel.append({"cyl": [R.H1_C_B.tolist(), [0.0, 0.0, 1.0], r_h1], "tol": 0.02,
                        "box": [lo, [hi[0], hi[1], Z_STEP + 0.005]]})
        sel.append({"plane": ["z", Z_STEP], "tol": 0.005, "box": [lo, hi]})
    return sel


def check_no_loads(box: list, r_h1: float = R_H1CUT) -> list[str]:
    """Every load and support selector of the full model, sampled on a 0.1 mm grid of the submodel region: any grid
    point a selector would take (its cylinder band, ball and z box all hold) is listed. Empty = nothing inside."""
    lc = R.load_case("E35")
    loads, _ = R.cam_loads.build_loads_list(lc, mode="full_wrapped")
    fixes = R.cam_loads.build_fix_list(mode="frictionless_pin")
    (x0, y0, z0), (x1, y1, z1) = box
    g = np.mgrid[x0:x1:0.1, y0:y1:0.1, ZB0 - 4.5:ZB0 + 4.5:0.1].reshape(3, -1).T
    keep = np.hypot(g[:, 0] - R.H1_C_B[0], g[:, 1] - R.H1_C_B[1]) >= r_h1
    if Z_STEP is not None:
        keep |= g[:, 2] > Z_STEP
    g = g[keep]
    hits = []

    def takes(s: dict) -> np.ndarray:
        m = np.ones(len(g), bool)
        tol = float(s.get("tol", 1e-3))
        if "cyl" in s:
            p, a, r = s["cyl"]
            d = np.hypot(g[:, 0] - p[0], g[:, 1] - p[1])
            m &= np.abs(d - r) <= tol
        if "ball" in s:
            cx, cy, cz, rb = s["ball"]
            m &= np.linalg.norm(g - [cx, cy, cz], axis=1) <= rb
        if "box" in s:
            lo, hi = np.array(s["box"][0]), np.array(s["box"][1])
            m &= np.all((g >= lo) & (g <= hi), axis=1)
        if "plane" in s:
            ax, v = s["plane"]
            m &= np.abs(g[:, "xyz".index(ax)] - v) <= tol
        return m

    for i, item in enumerate(loads + fixes):
        on = item.get("on")
        if on is None:
            continue
        for s in (on if isinstance(on, list) else [on]):
            n = int(takes(s).sum())
            if n:
                hits.append(f"item {i} ({'fix' if i >= len(loads) else 'load'}): {n} grid points")
    return hits


def surface_tubes(h: float, slope: float = 1.30, half: float = 0.05) -> list[str]:
    """h within `half` of the two governing surfaces along their whole length (run_cam1212's trial tubes follow the
    round's centre line with r 0.18, which misses an R0.3 round's surface by 0.12 mm): the floor/lobe round's surface
    (distance RF from its centre line) and the R4.5 corner fill's top edge (circle R at z TOP)."""
    xp, yp = R.C._part_xy_exprs()
    n, p = R.TRIAL_N25, R.TRIAL_P25
    s25 = f"({n[0]:.8f}*({xp}-({p[0]:.6f}))+({n[1]:.8f})*({yp}-({p[1]:.6f})))"
    d2 = (f"Sqrt(({s25}-{R.TRIAL_RF:g})^2+(z-({ZB0 + R.TRIAL_TOP + R.TRIAL_RF:.6f}))^2"
          f"+{R._sector(xp, yp, -3.2, -0.6, 12.5, 17.8)})")
    (cx, cy), rr = R.TRIAL[:2], R.TRIAL[2]
    cb = R.part_to_B([cx, cy, 0.0])
    d1 = (f"Sqrt((Sqrt((x-({cb[0]:.6f}))^2+(y-({cb[1]:.6f}))^2)-{rr:.4f})^2+(z-({ZB0 + R.TRIAL_TOP:.6f}))^2"
          f"+{R._sector(xp, yp, -1.5, 4.0, 11.0, 18.0)})")
    return [f"{h:.4f}+{slope:.3f}*Max(0,Abs({d2}-{R.TRIAL_RF:g})-{half:.3f})",
            f"{h:.4f}+{slope:.3f}*Max(0,{d1}-{half:.3f})"]


def make_sub(name: str, gkey: str, box: list, balls: list[dict]) -> dict:
    return dict(
        name=name,
        geometry={"py": "docs.fe.fe1212.cam_sub:build_cam_sub", "args": dict(step=R.CAM_STEP, box=box, **(
            {} if R_H1CUT == 8.1 else {"r_h1": R_H1CUT}), **({} if Z_STEP is None else {"z_step": Z_STEP}))},
        # r_h1 / z_step only off-default: the old cache keys hold
        material="7075-T6", h=0.6, h_peak=None, curvature=0, second_order_linear=1, high_order_optimize=0,
        # session 15: PX2_SUB_TUBES_A=1 keeps density A's tubes for B (B halves h in the balls only): halving the
        # tubes along the whole round took B past 9 GB even in a 3 x 3.9 mm box
        refine=balls, fields=R.mesh_fields() + surface_tubes(
            2 * (R.HP if os.environ.get("PX2_SUB_TUBES_A") else balls[0]["h"])),
        fix=[fe.fix_field(cut_faces(box), gkey, label="submodel cut faces (global pass 1)")],
        loads=[], peak_in=[{"ball": [*b["at"], 0.6]} for b in balls], converge=False, tol_pct=5.0, first_inc=0.25,
        mesh_threads=1,
    )


def spots(r, box: list, keep_mm: float = 0.8) -> dict:
    """run_cam1212's spot masks on the submodel, nodes within keep_mm of a cut face left out."""
    f = r.fields()
    X = f["nodes"]
    (x0, y0, _), (x1, y1, _) = box
    dcut = np.minimum.reduce([X[:, 0] - x0, x1 - X[:, 0], X[:, 1] - y0, y1 - X[:, 1], d_h1_cut(X)])
    Xp = R.B_to_part(X)
    out = {}
    for k, m in R.spot_masks(Xp).items():
        idx = np.nonzero(m & (dcut > keep_mm))[0]
        if not len(idx):
            continue
        j = int(idx[np.argmax(f["vm"][idx])])
        out[k] = dict(vm_MPa=round(float(f["vm"][j]), 2), at_B=[round(float(v), 4) for v in X[j]],
                      at_part=[round(float(v), 3) for v in Xp[j]], n_nodes=int(len(idx)),
                      d_cut_mm=round(float(dcut[j]), 3))
    del f
    gc.collect()
    return out


def cut_stress(r, g, box: list) -> dict:
    """vM on the submodel's cut-face nodes (within 0.02 mm of a cut) against the global's nearest node there."""
    from scipy.spatial import cKDTree
    f = r.fields()
    X = f["nodes"]
    (x0, y0, _), (x1, y1, _) = box
    dcut = np.minimum.reduce([np.abs(X[:, 0] - x0), np.abs(x1 - X[:, 0]), np.abs(X[:, 1] - y0), np.abs(y1 - X[:, 1]),
                              d_h1_cut(X)])
    idx = np.nonzero(dcut < 0.02)[0]
    fg = g.fields()
    _, jg = cKDTree(fg["nodes"]).query(X[idx])
    vs, vg = f["vm"][idx], fg["vm"][jg]
    hi = vg > 50.0
    rel = (vs[hi] - vg[hi]) / vg[hi]
    out = dict(n_nodes=int(len(idx)), n_above_50MPa=int(hi.sum()), max_sub_MPa=round(float(vs.max()), 1),
               max_global_MPa=round(float(vg.max()), 1), median_rel_diff_pct=round(100 * float(np.median(rel)), 2),
               p90_abs_rel_diff_pct=round(100 * float(np.percentile(np.abs(rel), 90)), 2))
    del f, fg
    gc.collect()
    return out


def main() -> None:
    gkey, tag = sys.argv[1], sys.argv[2]
    out_p = HERE / f"cam_sub_{tag}.json"
    hits = check_no_loads(BOX_OUT)
    print("loads/supports inside the outer box:", hits or "none", flush=True)
    if hits:
        raise SystemExit("a load or support lies inside the submodel box")
    g = fe.load(gkey)
    sg = spots(g, BOX)
    print("global spots:", {k: v["vm_MPa"] for k, v in sg.items()}, flush=True)
    centres = [sg[k]["at_B"] for k in SUB_SPOTS if k in sg]
    # session 15: extra ball centres in part mm ("x,y,z;x,y,z"), e.g. the floor-end step corner, which the spot masks
    # read under corner1_new and the global pass-1 mesh scatters (trial 13 316.6, trial 14 346.9 on the same shape)
    extra = [[float(v) for v in t.split(",")] for t in os.environ.get("PX2_SUB_EXTRA", "").split(";") if t.strip()]
    extra_B = [[float(v) for v in R.part_to_B(np.array([e], dtype=float))[0]] for e in extra]
    centres += extra_B
    res = dict(task="FE-1212", global_key=gkey, step=R.CAM_STEP, trial=os.environ.get("PX2_CAM_TRIAL"), box=BOX,
               box_out=BOX_OUT, r_h1_cut=R_H1CUT, loads_inside=hits, global_spots=sg, label="simulated")
    runs = {}
    want = os.environ.get("PX2_SUB_DENS", "A,B,B_out").split(",")  # session 11: A alone as a screen when memory is short
    for dens, h, box in (("A", R.HP, BOX), ("B", R.HP / 2, BOX), ("B_out", R.HP / 2, BOX_OUT)):
        if dens not in want:
            continue
        balls = [dict(at=c, r=R.R_BALL, h=h) for c in centres]
        r = fe.solve(make_sub(f"fe1212_camsub_{tag}_{dens}", gkey, box, balls), where=R.WHERE, timeout_s=R.TIMEOUT)
        runs[dens] = r
        res[dens] = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r["mem_GB"], h_ball=h, spots=spots(r, box))
        if extra:
            ff = r.fields()
            res[dens]["extra_spots"] = []
            # session 21: the nodes on or near a cut face carry the imposed global displacement and read high (the
            # trial 17 edge-211 "456 -> 1001 MPa" sat on the H1 cut, d_cut 0.000): leave them out, as spots() does
            Xe = ff["nodes"]
            dcut_e = np.minimum.reduce([Xe[:, 0] - box[0][0], box[1][0] - Xe[:, 0], Xe[:, 1] - box[0][1],
                                        box[1][1] - Xe[:, 1], d_h1_cut(Xe)])
            for e, eb in zip(extra, extra_B):
                d = np.linalg.norm(ff["nodes"] - np.array(eb), axis=1)
                idx = np.nonzero((d < 0.3) & (dcut_e > EXTRA_KEEP_MM))[0]
                j = int(idx[np.argmax(ff["vm"][idx])]) if len(idx) else None
                res[dens]["extra_spots"].append(dict(
                    centre_part=e, n_nodes=int(len(idx)), keep_mm=EXTRA_KEEP_MM,
                    d_cut_mm=round(float(dcut_e[j]), 3) if j is not None else None,
                    vm_MPa=round(float(ff["vm"][j]), 2) if j is not None else None,
                    at_B=[round(float(v), 4) for v in ff["nodes"][j]] if j is not None else None,
                    at_part=[round(float(v), 3) for v in R.B_to_part(ff["nodes"][j:j + 1])[0]] if j is not None else None))
            print(f"[{dens}] extra spots:", [(x["centre_part"], x["vm_MPa"], x["at_part"]) for x in res[dens]["extra_spots"]],
                  flush=True)
            del ff
            gc.collect()
        print(f"[{dens}] {r['key']} nodes {r['n_nodes']} mem {r['mem_GB']:.2f} GB: "
              + ", ".join(f"{k} {v['vm_MPa']}" for k, v in res[dens]["spots"].items()), flush=True)
        out_p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    res["cut_stress_A"] = cut_stress(runs["A"], g, BOX)
    if "B" not in runs:
        out_p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("cut stress A:", res["cut_stress_A"], flush=True)
        return
    conv = {}
    for k, v in res["B"]["spots"].items():
        try:
            cc = fe.check_convergence(runs["A"], runs["B"], at=v["at_B"], radius_mm=max(R.R_BALL, 0.5), spot_radius_mm=0.1)
            conv[k] = dict(converged=cc["converged"], change_pct=round(cc["change_pct"], 3),
                           vm_A=round(cc["vm_coarse_MPa"], 2), vm_B=round(cc["vm_fine_MPa"], 2))
        except fe.FEError as e:
            conv[k] = dict(converged=False, error=str(e)[:300])
        vo = res.get("B_out", {}).get("spots", {}).get(k, {}).get("vm_MPa")  # session 15: B_out optional
        conv[k]["B_out_MPa"] = vo
        conv[k]["cut_move_pct"] = round(100 * (vo - v["vm_MPa"]) / v["vm_MPa"], 2) if vo else None
        conv[k]["margin_on_503"] = round(R.SY / v["vm_MPa"], 4)
    res["convergence"] = conv
    out_p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("cut stress A:", res["cut_stress_A"], flush=True)
    print(json.dumps(conv), flush=True)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    main()
