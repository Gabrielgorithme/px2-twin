"""SEAR-STOP-RESOLVE: SEAR-CAD's stop-lug case ("secant stiff" 98A block, 408 N and 600 N shots) re-solved on today's
rounded sear (Components/Sear.SLDPRT SHA-256 adea466f..., R0.75 on the 28 layer steps, SEAR-EDGE).

Model and loads: SEAR-CAD session 20's (docs/sear_cad/flatface_fe_s17.py case/loads, law states of flatface_s18.json):
the loaded -y half, face force on 5.25 of the block's 8.1 mm, d'Alembert shares, remainder through the lock pin, pivot
bore a rigid radial pin, split face held in y. Differences from session 20:
  - geometry: the -Y body of the read-only STEP export, placed by FE-SEAR-1219's fitted map (docs/fe/sear_1219/geom.py,
    1 um). Session 20's read-back outline lies in this same pose (stop face 6.60 deg from z, foot and nose-arm corner at
    the same coordinates), and the half lies at y -5.25..0 (session 20 used y' = -y). The pivot boss (0.18 mm) is included;
  - hole centres: session 20 kept the hole centres of an older pose, turned 2.79 deg about the pivot from its own outline
    (nose dowel 0.31 mm, roller axle 0.54 mm off; its nose hole sat 1.22 mm from the centre layer's edge instead of
    1.50). Here the holes are the CAD's;
  - the O1.5 lock pin sits where the CAD has it, B(-198.085, 6.736), not at B(-199.473, 11.061) (the old hole, filled in
    the CAD). Its force follows from the same remaining torque;
  - holds written in the pin's own cylindrical axes. Session 20 held the split face in global "y"; its nodes on the bore
    edge carry the pin's *TRANSFORM, where dof 2 is tangential, so that edge was clamped round the pin (FIX1 took 92 N
    in plane) and the stabilizer acted radially. Here the split face is held axially and the stabilizer tangentially.
"control" = the same script on the CAD solid before the rounds (Sear_2026-12-20.step): it separates the effect of the
rounds from the model differences.
Stages (Winder, cached): A = h 0.2 balls on the spots; B = A + r 0.4 h 0.1 balls at A's peaks of u >= 0.6; C = the same
at h 0.05. Rounded 408 N: A, B, C (converged = B -> C under 5 %); rounded 600 N: B; control 408 N: A (one density).
    python -m docs.fe.sear_stop.stop    -> docs/fe/sear_stop/stop.json   (checkpoint scratch/fe_sear_stop_ckpt.json)
Labels: geometry measured (CAD STEP); loads simulated (Winkler law, estimate) and assumed (width split, inertia shares);
stresses simulated (CalculiX C3D10, tools/fe).
"""
import gc
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (str(ROOT), str(ROOT / "docs" / "sear_cad")):
    if p not in sys.path:
        sys.path.insert(0, p)
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.mesh import FACES  # noqa: E402
import flatface_fe_s17 as S17  # noqa: E402
from docs.fe.sear_1219 import geom as G0, latched as L19  # noqa: E402

STEPS = {"rounded": ("docs/fe/inputs/Sear_2026-12-21.step", "2c8d34051c30e74307dfa16e003f1c4b246f05e17bf33480a1a7c496a5f9658c"),
         "control": ("docs/fe/inputs/Sear_2026-12-20.step", "2bab70a7d77d961f4c03f30593c5de5eec36fe3a8d416ff228202f3f29003c3c")}
STAGES = {"rounded": ("B", "C"), "control": ()}
LIM = {"408": FATIGUE_7075_25K_MPA, "600": 460.0}
PS, NOSE, AXLE, LOCK = L19.PS, L19.NOSE, L19.AXLE, L19.LOCK        # the CAD's hole centres in this pose
S17.NOSE, S17.AXLE, S17.LOCK = NOSE, AXLE, LOCK                    # loads() reads them
CKPT = ROOT / "scratch" / "fe_sear_stop_ckpt.json"
OUT = HERE / "stop.json"
OLD_KEYS = {"408": "c4aeac22202afe5a", "600": "6181aa05c48e66c9", "600_fine": "b464a1eccd8ae697"}
# spot: (centre x, z, in-plane radius); foot, corner and junction are rb_field_s20.py's, the holes are the whole bores
SPOTS = {"face foot R1.5": (-196.2, 15.1, 1.0),
         "nose-arm corner": (-193.6, 18.8, 1.2),
         "nose-dowel bore": (NOSE[0], NOSE[1], 1.55),
         "outer junction": (-195.5, 19.5, 1.0),
         "pivot bore": (PS[0], PS[1], 1.6),
         "roller-axle bore": (AXLE[0], AXLE[1], 1.05),
         "axle-lug layer step": (-201.8, 4.6, 1.0),
         "lock-pin bore": (LOCK[0], LOCK[1], 0.8)}


def geo(gmsh, which="rounded"):
    occ = gmsh.model.occ
    vols = [d for d in occ.importShapes(str(ROOT / STEPS[which][0])) if d[0] == 3]
    c, s, T = math.cos(math.radians(G0.FIT_DEG)), math.sin(math.radians(G0.FIT_DEG)), G0.FIT_T
    occ.affineTransform(vols, [-c, -s, 0.0, T[0], 0.0, 0.0, -1.0, 5.25, s, -c, 0.0, T[2]])
    occ.synchronize()
    occ.remove([v for v in vols if gmsh.model.getBoundingBox(*v)[4] > 1.0], recursive=True)   # the +Y half
    occ.synchronize()


def pick():
    J = json.loads((ROOT / "docs" / "sear_cad" / "flatface_s18.json").read_text())
    return J["pick"], J["blocks"][J["pick"]["variant"]]["stiff_secant"]


def case(ld, stage, which, peaks=()):
    dz, st = pick()
    L = S17.loads(dz, st[ld])
    p1, p2, n, _ = S17.face_frame(dz)

    def cy(c, r, y0, y1):
        return {**fe.cyl([c[0], 0.0, c[1]], [0, 1, 0], r, tol=0.03),
                "box": [[c[0] - r - 0.5, y0, c[1] - r - 0.5], [c[0] + r + 0.5, y1, c[1] + r + 0.5]]}
    b = lambda F: [float(F[0]), 0.0, float(F[1])]
    lo, hi, mid = np.minimum(p1, p2) - 0.12, np.maximum(p1, p2) + 0.12, 0.5 * (p1 + p2)
    face = {"box": [[lo[0], -5.26, lo[1]], [hi[0], 0.01, hi[1]]], "normal": [float(n[0]), 0.0, float(n[1])], "tol": 0.1}
    refine = [dict(at=[float(mid[0]), -2.6, float(mid[1])], r=3.5, h=0.3),
              dict(at=[float(p1[0]), -2.6, float(p1[1])], r=1.5, h=0.15),
              dict(at=[-192.84, -3.6, 18.38], r=1.0, h=0.2), dict(at=[-193.25, -3.3, 14.45], r=1.0, h=0.2),
              dict(at=[-201.8, -3.4, 4.6], r=1.0, h=0.2), dict(at=[-201.28, -4.3, 0.97], r=1.0, h=0.2),
              dict(at=[-195.8, -0.3, 8.14], r=0.8, h=0.2)]
    if stage != "A":
        refine += [dict(at=p, r=0.4, h={"B": 0.1, "C": 0.05}[stage]) for p in peaks]
    return L, dict(
        name=f"sear_stop_{which}_{ld}_{stage}",
        geometry={"py": "docs.fe.sear_stop.stop:geo", "args": {"which": which}, "cache_tag": "searstop2_" + STEPS[which][1][:16]},
        material={"name": "7075_T6", "E": S17.T.E_AL, "nu": S17.T.NU_AL, "Sy": 460.0},
        h=0.8, curvature=24,   # 24 per turn: the straight-sided bore faces stay inside the selectors' 0.03 mm (checked in bore_share)
        refine=refine,
        fix=[fe.fix(cy(PS, 1.5, -5.5, 0.01), "x", cyl=[[PS[0], 0.0, PS[1]], [0, 1, 0]], label="pivot pin (radial)"),
             fe.fix(fe.plane("y", 0.0), "z", cyl=[[PS[0], 0.0, PS[1]], [0, 1, 0]], label="split face (axial)"),
             {**fe.stabilize([PS[0], -2.6, PS[1] + 1.5], "y", label="tangential stabilizer"),
              "cyl": [[PS[0], 0.0, PS[1]], [0, 1, 0]]}],
        loads=[fe.force(face, b(L["F_face_half"])),
               fe.rot_inertia([PS[0], 0.0, PS[1]], [0, 1, 0], -L["T_own"]),
               fe.bearing(cy(AXLE, 1.0, -5.3, -3.45), b(L["F_axle"])),
               fe.bearing(cy(NOSE, 1.5, -5.3, -3.45), b(L["F_nose"])),
               fe.bearing(cy(LOCK, 0.75, -5.3, 0.01), b(L["F_lock"]))],
        allowable=460.0, converge=False,
        second_order_linear=1, high_order_optimize=0)   # straight-sided, as SEAR-EDGE (sliver edges in the CAD)


def bore_share(X, tets):
    """Share of each bore's area that the case's hole selectors (tol 0.03 mm, all six nodes) really pick."""
    a = tets[:, FACES].reshape(-1, 6)
    _, i, n = np.unique(np.sort(a[:, :3], axis=1), axis=0, return_index=True, return_counts=True)
    bf = a[i[n == 1]]
    P = X[bf[:, :3]]
    A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    out = {}
    for k, (c, r, lo, hi) in {"pivot": (PS, 1.5, -5.5, 0.01), "nose": (NOSE, 1.5, -5.3, -3.45),
                              "axle": (AXLE, 1.0, -5.3, -3.45), "lock": (LOCK, 0.75, -5.3, 0.01)}.items():
        d = np.abs(np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) - r)
        full = (d[bf[:, :3]] < 0.002).all(1) & ((X[bf][:, :, 1] >= lo) & (X[bf][:, :, 1] <= hi)).all(1)
        out[k] = round(float(A[full & (d[bf] < 0.03).all(1)].sum() / A[full].sum()), 4)
    return out


STAB = (PS[0], -2.6, PS[1] + 1.5)


def post(r, mask=False):
    """mask: leave out 0.8 mm round the single stabilizer node, whose 25 N point load reads 258 MPa at h 0.2 and
    4947 MPa at h 0.1 (an artefact of the support, not of the sear)."""
    f = r.fields()
    X, vm = np.asarray(f["nodes"], float), np.asarray(f["vm"], float)
    if mask:
        vm = np.where(np.linalg.norm(X - np.asarray(STAB), axis=1) < 0.8, 0.0, vm)
    share = bore_share(X, np.asarray(f["tets"]))
    rec = lambda i: {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}
    out = {"key": r["key"], "n_nodes": int(len(X)), "warnings": r.warnings, "reaction_audit": r.reaction_audit,
           "bore_share_selected": share, "spots": {}}
    for k, (x, z, rad) in SPOTS.items():
        m = np.hypot(X[:, 0] - x, X[:, 2] - z) < rad
        out["spots"][k] = rec(int(np.argmax(np.where(m, vm, -1.0))))
    peaks = []
    for i in np.argsort(-vm)[:40000]:
        if all(np.linalg.norm(X[i] - X[j]) > 1.0 for j in peaks):
            peaks.append(int(i))
        if len(peaks) == 8:
            break
    out["local_peaks"] = [rec(i) for i in peaks]
    del f, X, vm
    gc.collect()
    return out


def run(ld, stage, which, peaks=()):
    L, c = case(ld, stage, which, peaks)
    tag = f"{which}_{ld}_{stage}"
    r = fe.checkpoint_solve(CKPT, tag, c, where="winder", post_fn=post, timeout_s=3600.0)
    p = r.get("checkpoint_post") or post(r)
    p["unbalanced_torque_share"] = round(p["reaction_audit"]["per_fix"]["FIX2"]["mag_N"] * 1.5 / abs(L["T_half"]), 4)
    assert p["unbalanced_torque_share"] < 0.01, f"{tag}: loads not balanced"   # of the stop torque; 0.8 % is the law's
    # force arm (7.86 mm) against the centroid of the meshed face
    assert min(p["bore_share_selected"].values()) > 0.99, f"{tag}: a hole is only partly held or loaded {p['bore_share_selected']}"
    print(tag, p["key"], p["n_nodes"], json.dumps({k: v["vm_MPa"] for k, v in p["spots"].items()}),
          json.dumps(p["local_peaks"][:4]), flush=True)
    return {"loads": L, **p}


def main():
    for f, sha in STEPS.values():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == sha, f
    runs = {}
    for which in ("rounded", "control"):
        a = runs[f"{which}_408_A"] = run("408", "A", which)
        at = [s["at_B"] for s in a["spots"].values() if s["vm_MPa"] >= 0.6 * LIM["408"]]   # lock "Precision"
        for stage in STAGES[which]:
            runs[f"{which}_408_{stage}"] = run("408", stage, which, at)
        if which == "rounded":
            runs["rounded_600_B"] = run("600", "B", which, at)
    runs = {t: {"loads": v["loads"], **post(fe.load(v["key"]), mask=True)} for t, v in runs.items()}   # final read
    tables = {}
    for w in STEPS:
        tables[w] = {}
        for k in SPOTS:
            v = {q: runs[f"{w}_408_{q}"]["spots"][k]["vm_MPa"] for q in ("A", *STAGES[w])}
            tables[w][k] = {**v, "B_to_C_pct": round(100 * (v["C"] / v["B"] - 1), 2)} if "C" in v else v
    use = {"408": "rounded_408_C", "600": "rounded_600_B"}
    new = {ld: {k: {**runs[t]["spots"][k], "u": round(runs[t]["spots"][k]["vm_MPa"] / LIM[ld], 3)} for k in SPOTS}
           for ld, t in use.items()}
    # governing spot at the finest density for all four law states (linear model, same direction: scaled by block force)
    J = json.loads((ROOT / "docs" / "sear_cad" / "flatface_s18.json").read_text())
    blk, top = J["blocks"][J["pick"]["variant"]], max(v["vm_MPa"] for v in new["408"].values())
    gov = {f"{e}_{ld}": round(top * blk[e][ld]["F_N"] / blk["stiff_secant"]["408"]["F_N"], 1)
           for e in ("stiff_gent", "stiff_secant", "nominal_secant") for ld in LIM}
    OUT.write_text(json.dumps({"governing_vm_MPa_scaled_by_block_force": gov, "_labels": " ".join(__doc__.split("Labels: ")[1].split()), "steps": STEPS, "limits_MPa": LIM,
                               "old_keys_sear_cad_s20": OLD_KEYS, "new": new, "convergence_408": tables, "runs": runs},
                              indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
