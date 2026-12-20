"""SEAR-MARGIN: the hardened-steel backer candidate (stock HSS flat 2.0 x 4.0 x 14.8, hss_geom.py) in FE-PLATES-1219's
3D contact model (copy of docs/fe/plates1219/backer.py, branch run2/FE-PLATES-1219 commit 55704412): CalculiX through
tools/fe on Winder, contact, nothing scaled, the same block forces F along the lug-face normal over the bar's block-side
face where StopBlock98A sits (y -5.5 .. +2.6), cut faces of the two MidPlateV2 chunks held, one bar node held in y.
Contacts: bar back face + its +U end on the slot's back and end walls (frictionless), as FE-PLATES (seated across the
fit). F as FE-PLATES (SEAR-CAD flatface_s18 blocks real_b2.5; the rubber here is 0.05 mm thicker along the load, so the
stiff-end F is if anything a little lower: kept, conservative).
Allowables for the hardened steel bar (assumed, the project's ISO 8734 hardened-dowel values): 1300 MPa static (the
600 N shot, one load), 743 MPa sigma_max fatigue at R 0 (the 408 N shot, Goodman Se 520 / Rm 1300). Plates 7075-T6:
460 / 369.8 as FE-PLATES.

    python docs/sear_margin/fe/hss_fe.py [slot ...]   -> docs/sear_margin/fe/hss_fe.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import hss_geom as G  # noqa: E402
from tools import fe  # noqa: E402

CKPT = HERE / "hss_fe_ckpt.json"
OUT = HERE / "hss_fe.json"
REL = lambda p: str(p.relative_to(REPO)).replace("\\", "/")  # noqa: E731
F_N = {"gent111": {"408": 645.2, "600": 850.0}, "secant200": {"408": 866.1, "600": 1140.9}}
LIMIT_BAR = {"408": 743.0, "600": 1300.0}
LIMIT_PLATE = {"408": 369.8, "600": 460.0}
FE_PLATES_7075 = {"secant200_600": 688.5}            # today's BackerBar7075, same model (FE-PLATES-1219, simulated)
SEAT_N = (G.N_BACK + G.N_END) / np.linalg.norm(G.N_BACK + G.N_END)
_lo = np.array(G.MESH_BOUNDS_LO) if hasattr(G, "MESH_BOUNDS_LO") else None


def _xz_box(poly, pad):
    a = np.asarray(poly)
    return a[:, 0].min() - pad, a[:, 0].max() + pad, a[:, 1].min() - pad, a[:, 1].max() + pad


def case(model: str, shot: str, peak: str = "bar") -> dict:
    F = F_N[model][shot]
    geom = {"stl": REL(G.BAR_STL), "part": "BackerHSS_2x4", "mesh_set": "px2_2026-12-20",
            "also": [{"stl": REL(G.CHUNK_STL["plus"])}, {"stl": REL(G.CHUNK_STL["minus"])}]}
    x0, x1, z0, z1 = _xz_box(G.bar_rect(), 0.05)
    load_faces = {"box": [[x0, -5.5, z0], [x1, 2.6, z1]], "normal": G.N_FRONT.tolist(), "body": 0}
    sx0, sx1, sz0, sz1 = _xz_box(G.slot_poly().exterior.coords, 0.1)
    contacts = []
    for b, (y0, y1) in ((1, (5.45, 7.45)), (2, (-7.45, -5.45))):
        slave = {"box": [[x0, y0, z0], [x1, y1, z1]], "normal": SEAT_N.tolist(), "body": 0}
        master = {"box": [[sx0, y0 - 0.1, sz0], [sx1, y1 + 0.1, sz1]], "normal": (-SEAT_N).tolist(), "body": b}
        contacts.append(fe.contact(slave, master, mu=0.0))
    CB = [[-215.0, -8.0, 6.0], [-193.0, 8.0, 20.0]]
    cuts = []
    for b in (1, 2):
        cuts += [dict(fe.plane("x", CB[0][0]), body=b), dict(fe.plane("x", CB[1][0]), body=b),
                 dict(fe.plane("z", CB[0][2]), body=b), dict(fe.plane("z", CB[1][2]), body=b)]
    cx, cz = G.xz(G.U0 + G.H / 2, G.P_BACK + G.T / 2)
    sx, sz = G.xz(G.U0 + G.H / 2, G.P_BACK)
    c = dict(
        name=f"searmargin_hss2x4_{model}_{shot}" + ("" if peak == "bar" else f"_{peak}"),
        geometry=geom,
        material=["steel", "7075-T6", "7075-T6"],
        allowable=LIMIT_BAR[shot],
        h=1.0,
        h_peak=0.06,
        refine=[dict(at=[cx, y, cz], r=3.0, h=0.25) for y in (-6.0, -3.0, 0.0, 3.0, 6.0)]
        + [dict(at=[cx, s * 5.5, cz], r=2.6, h=0.2) for s in (1, -1)],
        fix=[fe.fix(cuts)],
        loads=[fe.force(load_faces, (F * np.asarray(G.LOAD_DIR)).tolist())],
        contacts=contacts,
        peak_in={"box": [[x0, -5.45, z0], [x1, 5.45, z1]], "body": 0} if peak == "bar"
        else {"box": [[sx0, 5.45, sz0], [sx1, 7.5, sz1]]} if peak == "slot_plus"
        else {"box": [[sx0, -7.5, sz0], [sx1, -5.45, sz1]]},
    )
    c["fix"].append(fe.stabilize([sx, 0.0, sz], "y", body=0))
    return c


SLOTS = {"secant200_600": ("secant200", "600", "bar"), "secant200_408": ("secant200", "408", "bar"),
         "gent111_600": ("gent111", "600", "bar"), "gent111_408": ("gent111", "408", "bar")}


def body_peaks(res) -> dict:
    f = res.fields()
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    tets, tb = np.asarray(f["tets"]), np.asarray(f["body"])
    body = np.full(len(X), -1)
    body[tets.ravel()] = np.repeat(tb, tets.shape[1])
    out = {}
    for b, nm in ((0, "bar"), (1, "plate_plus"), (2, "plate_minus")):
        i = np.nonzero(body == b)[0]
        j = i[int(np.argmax(vm[i]))]
        out[nm] = dict(vm_MPa=round(float(vm[j]), 1), at_B=np.round(X[j], 3).tolist())
    # bar mid-span peak away from the slot zones (|y| <= 4.5) and the bar max principal there
    i = np.nonzero((body == 0) & (np.abs(X[:, 1]) <= 4.5))[0]
    j = i[int(np.argmax(vm[i]))]
    out["bar_midspan_abs_y_le_4.5"] = dict(vm_MPa=round(float(vm[j]), 1), at_B=np.round(X[j], 3).tolist())
    return out


def main(slots=None, where: str = "winder") -> dict:
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"cases": {}}
    out["_source"] = "FE-PLATES-1219 backer.py / backer_geom.py at commit 55704412 (branch run2/FE-PLATES-1219), adapted"
    for slot in (slots or list(SLOTS)):
        model, shot, peak = SLOTS[slot]
        c = case(model, shot, peak)
        print(f"{slot}: {c['name']} key {fe.case_key(c)} cached {fe.is_cached(c)}", flush=True)
        r = fe.checkpoint_solve(CKPT, slot, c, where=where, quiet=True, timeout_s=7000.0)
        res = dict(name=c["name"], key=r["key"], F_N=F_N[model][shot], limit_bar_MPa=LIMIT_BAR[shot],
                   limit_plate_MPa=LIMIT_PLATE[shot], n_nodes=r.get("n_nodes"),
                   peak_vm_MPa=round(float(r["peak_vm"]), 2), peak_at_B=[round(float(v), 3) for v in r["peak_at"]],
                   u_bar=round(float(r["peak_vm"]) / LIMIT_BAR[shot], 4), converged=r.get("converged"),
                   change_pct=r.get("change_pct"), convergence=r.get("convergence"), peaks_by_pass=r.get("peaks_by_pass"),
                   unmasked_peak=r.get("unmasked_peak"), reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings"),
                   body_peaks=body_peaks(fe.load(r["key"])))
        out["cases"][slot] = res
        print(f"  -> {r['key']} peak {r['peak_vm']:.1f} MPa at {np.round(r['peak_at'], 3).tolist()} u {res['u_bar']:.3f} "
              f"{r.get('convergence')} bodies {res['body_peaks']}", flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
