"""HSS-FATIGUE: the 7075 MidPlateV2 slot edge where the HSS backer flat bears, with the real edge break (slot_geom.py),
converged by two densities at the contact edges, 600 N (secant 200 stiff block), then 408 N once at the fine density.

Model: SEAR-MARGIN's docs/sear_margin/fe/hss_fe.py case (FE-PLATES-1219 backer.py lineage) unchanged except
  - the two MidPlateV2 chunks carry the edge break (round R_EB on the inner-face slot edge and on the relief/wall edges);
  - converge=False and explicit refinement balls along the bearing edges of BOTH plates at h_edge (two densities,
    the same balls, h halved), so each plate side gets its own two-density check (tools/fe's auto passes refine only
    round one peak);
  - one fix per plate (cut planes), so each plate's reaction = the force the flat puts into that plate.
Contacts frictionless (as SEAR-MARGIN / SEAR-BACKER / FE-PLATES-1219). Bar: HSS flat as bought (steel E 210 GPa).

    python docs/hss_fatigue/slot_fe.py [slot ...]   -> docs/hss_fatigue/slot_fe.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))

import numpy as np  # noqa: E402

import hss_fe as HF  # noqa: E402
import hss_geom as G  # noqa: E402
from tools import fe  # noqa: E402

CKPT = HERE / "slot_fe_ckpt.json"
OUT = HERE / "slot_fe.json"
REL = lambda p: str(p.relative_to(REPO)).replace("\\", "/")  # noqa: E731
R_EB = 0.25
TAG = "eb250"
CHUNK = {"plus": HERE / "geom" / f"chunk_plus_{TAG}.stl", "minus": HERE / "geom" / f"chunk_minus_{TAG}.stl"}
CHUNK_TB = {k: HERE / "geom" / f"chunk_{k}_{TAG}tb.stl" for k in ("plus", "minus")}   # candidate fix (slot_geom tb)
LIMIT_PLATE = {"408": 369.8, "600": 460.0}   # 7075-T6: fatigue R 0 25 000 cycles / static Rp0.2 min (SEAR-7075B)
U0, H, T, FIT, RD = G.U0, G.H, G.T, G.FIT, G.R_DOG
PB = G.P_BACK


def edge_points():
    """(u, p) on the bearing edges: back wall flat u U0-FIT+RD .. U0+H-RD at p PB, end wall flat p PB+RD .. PB+T+FIT-RD
    at u U0+H; plus the two seat-relief junctions."""
    u_a, u_b = U0 - FIT + RD, U0 + H - RD
    back = [(u, PB) for u in np.linspace(u_a, u_b, 10)]
    p_a, p_b = PB + RD, PB + T + FIT - RD
    end = [(U0 + H, p) for p in np.linspace(p_a, p_b, 3)]
    return back, end, [(u_b, PB), (U0 + H, p_a)]


def edge_points_tb():
    """T-bone candidate (slot_geom.slot_poly_tbone): back wall flat u U0-FIT .. U0+H-2R at p PB, end wall flat over its
    full PB .. PB+T+FIT at u U0+H; the convex edge where the back wall meets the bearing-end relief, and the end-wall
    ends (relief tangent points)."""
    u_a, u_b = U0 - FIT, U0 + H - 2 * RD
    back = [(u, PB) for u in np.linspace(u_a, u_b, 10)]
    end = [(U0 + H, p) for p in np.linspace(PB, PB + T + FIT, 6)]
    return back, end, [(u_b, PB), (U0 + H, PB)]


def refine_balls(h_edge: float, variant: str = "dog") -> list:
    back, end, corners = edge_points() if variant == "dog" else edge_points_tb()
    balls = []
    for s in (1.0, -1.0):
        yf = 5.5 * s
        for (u, p) in back + end:
            x, z = G.xz(u, p)
            balls.append(dict(at=[x, yf, z], r=0.35, h=h_edge))
        for (u, p) in corners:          # the relief/wall vertical edges, through the plate thickness, and the corners
            x, z = G.xz(u, p)
            balls.append(dict(at=[x, yf, z], r=0.5, h=h_edge))
            for dy in (0.5, 1.0, 1.5):
                balls.append(dict(at=[x, yf + s * dy, z], r=0.35, h=2 * h_edge))
            balls.append(dict(at=[x, yf + s * 0.5, z], r=1.6, h=max(0.2, 4 * h_edge)))
    return balls


def case(shot: str, h_edge: float, variant: str = "dog") -> dict:
    c = HF.case("secant200", shot, "bar")
    vt = "" if variant == "dog" else variant
    ch = CHUNK if variant == "dog" else CHUNK_TB
    c["name"] = f"hssfat_slot_{TAG}{vt}_h{int(round(h_edge * 1000)):03d}_secant200_{shot}"
    c["geometry"] = dict(c["geometry"], also=[{"stl": REL(ch["plus"])}, {"stl": REL(ch["minus"])}])
    c["allowable"] = LIMIT_PLATE[shot]
    c["converge"] = False
    c.pop("h_peak", None)
    c["refine"] = [dict(r_, h=0.3) for r_ in c["refine"] if r_["h"] == 0.25] + \
                  [r_ for r_ in c["refine"] if r_["h"] != 0.25] + refine_balls(h_edge, variant)
    CB = [[-215.0, -8.0, 6.0], [-193.0, 8.0, 20.0]]
    fixes = []
    for b in (1, 2):
        fixes.append(fe.fix([dict(fe.plane("x", CB[0][0]), body=b), dict(fe.plane("x", CB[1][0]), body=b),
                             dict(fe.plane("z", CB[0][2]), body=b), dict(fe.plane("z", CB[1][2]), body=b)]))
    stab = [f for f in c["fix"] if f.get("stabilizer")]
    c["fix"] = fixes + stab
    sx0, sx1, sz0, sz1 = HF._xz_box(G.slot_poly().exterior.coords, 0.6)
    c["peak_in"] = {"box": [[sx0, -7.5, sz0], [sx1, -5.45, sz1]], "body": 2}
    return c


# Density pair 0.16 / 0.08 (continuation 1, Decision 8): h 0.04 meshes to ~1M nodes (8x the 0.08 ball volume count),
# over the session and Winder memory; 0.16 / 0.08 is the same halving with 0.08 already solved.
CASES = {"s600_h080": ("600", 0.08), "s600_h160": ("600", 0.16), "s408_h080": ("408", 0.08),
         "s600_h040": ("600", 0.04), "s408_h040": ("408", 0.04),
         "tb600_h080": ("600", 0.08, "tb"),   # candidate fix, T-bone reliefs (Decision 9), estimate
         "tb408_h080": ("408", 0.08, "tb")}   # SLOT-TBONE: the 408 N T-bone solve on the saved Sketch19 (Gabriel 12-20 ~17:50)


def side_post(res, shot: str) -> dict:
    """Per plate: peak vM and max principal near the slot (location), contact force and contact area per wall."""
    f = res.fields()
    X = np.asarray(f["nodes"])
    S = np.asarray(f["stress"], dtype=float)
    vm = np.asarray(f["vm"], dtype=float)
    tets = np.asarray(f["tets"])
    tb = np.asarray(f["body"])
    cp = np.asarray(f["cpress"], dtype=float) if "cpress" in f else None
    body = np.full(len(X), -1)
    body[tets.ravel()] = np.repeat(tb, tets.shape[1])
    sx0, sx1, sz0, sz1 = HF._xz_box(G.slot_poly().exterior.coords, 0.6)
    T6 = np.zeros((len(S), 3, 3))
    T6[:, 0, 0], T6[:, 1, 1], T6[:, 2, 2] = S[:, 0], S[:, 1], S[:, 2]
    T6[:, 0, 1] = T6[:, 1, 0] = S[:, 3]
    T6[:, 1, 2] = T6[:, 2, 1] = S[:, 4]
    T6[:, 0, 2] = T6[:, 2, 0] = S[:, 5]
    out = {}
    # boundary faces (corner nodes) of each plate for the contact area
    corner = tets[:, :4]
    faces = np.concatenate([corner[:, [0, 1, 2]], corner[:, [0, 1, 3]], corner[:, [0, 2, 3]], corner[:, [1, 2, 3]]])
    fbody = np.tile(tb, 4)
    key = np.sort(faces, axis=1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    bnd = cnt[inv.ravel()] == 1
    for b, nm in ((1, "plus"), (2, "minus")):
        i = np.nonzero((body == b) & (X[:, 0] >= sx0) & (X[:, 0] <= sx1) & (X[:, 2] >= sz0) & (X[:, 2] <= sz1))[0]
        j = i[int(np.argmax(vm[i]))]
        ev = np.linalg.eigvalsh(T6[i])
        s1 = ev[:, -1]
        k = i[int(np.argmax(s1))]
        s3 = ev[:, 0]
        m = i[int(np.argmin(s3))]
        uu = lambda x: (round(float(np.dot([x[0], x[2]], G.U)), 3), round(float(np.dot([x[0], x[2]], G.P)), 3))  # noqa: E731
        d = dict(vm_MPa=round(float(vm[j]), 1), vm_at_B=np.round(X[j], 3).tolist(), vm_at_uP=uu(X[j]),
                 max_principal_MPa=round(float(s1.max()), 1), max_principal_at_B=np.round(X[k], 3).tolist(),
                 min_principal_MPa=round(float(s3.min()), 1), min_principal_at_B=np.round(X[m], 3).tolist())
        if cp is not None:
            # CPRESS lives on the SLAVE surface only (the bar, body 0; NaN elsewhere): the bar faces in contact with
            # this plate are the bar boundary faces on this plate's side (plus: y > 0 <-> body 1, as the contact boxes).
            sgn = 1.0 if b == 1 else -1.0
            fb = faces[bnd & (fbody == 0)]
            fb = fb[sgn * X[fb, 1].mean(axis=1) > 4.0]
            pc = np.nan_to_num(cp[fb], nan=0.0)
            on = (pc > 0.5).all(axis=1)
            A = X[fb[:, 1]] - X[fb[:, 0]]
            B = X[fb[:, 2]] - X[fb[:, 0]]
            cr = np.cross(A, B)
            area = 0.5 * np.linalg.norm(cr, axis=1)
            nrm = cr / np.maximum(np.linalg.norm(cr, axis=1)[:, None], 1e-30)
            n2 = np.abs(nrm[:, [0, 2]] @ np.column_stack([G.U, G.P]))   # |n.U|, |n.P|
            wall = np.where(n2[:, 1] >= n2[:, 0], "back", "end")
            force = area * pc.mean(axis=1)
            d["contact"] = {}
            for w in ("back", "end", "all"):
                sel = on & ((wall == w) if w != "all" else True)
                Fw, Aw = float(force[sel].sum()), float(area[sel].sum())
                d["contact"][w] = dict(force_N=round(Fw, 1), area_mm2=round(Aw, 4),
                                       avg_bearing_MPa=round(Fw / Aw, 1) if Aw > 0 else None,
                                       peak_cpress_MPa=round(float(pc[sel].max()), 1) if np.any(sel) else None)
        out[nm] = d
    ra = res.get("reaction_audit") or {}
    out["reactions"] = res.get("reactions")
    out["reaction_audit_summary"] = {k: ra.get(k) for k in ("equilibrium_error_pct", "equilibrium_ok")}
    return out


def main(slots=None, where: str = "winder") -> dict:
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"cases": {}}
    out["_model"] = ("SEAR-MARGIN hss_fe.py secant200 case (FE-PLATES-1219 backer.py lineage), chunks with the edge "
                     f"break R {R_EB} mm (slot_geom.py), frictionless, converge=False with explicit edge balls")
    for slot in (slots or list(CASES)):
        shot, h, *v = CASES[slot]
        c = case(shot, h, *v)
        print(f"{slot}: {c['name']} key {fe.case_key(c)} cached {fe.is_cached(c)}", flush=True)
        r = fe.checkpoint_solve(CKPT, slot, c, where=where, quiet=True, timeout_s=7000.0)
        res = dict(name=c["name"], key=r["key"], shot_N=int(shot), F_block_N=HF.F_N["secant200"][shot], h_edge=h,
                   n_nodes=r.get("n_nodes"), solve_s=r.get("solve_s"), warnings=r.get("warnings"),
                   bar_peak_vm_MPa=None, sides=side_post(fe.load(r["key"]), shot))
        b = HF.body_peaks(fe.load(r["key"]))
        res["bar_peak_vm_MPa"] = b["bar"]["vm_MPa"]
        res["bar_peak_at_B"] = b["bar"]["at_B"]
        out["cases"][slot] = res
        print(f"  -> {r['key']} nodes {r.get('n_nodes')} {json.dumps(res['sides'], default=str)[:900]}", flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
