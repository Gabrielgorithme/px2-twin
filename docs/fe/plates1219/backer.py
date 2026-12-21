"""FE-PLATES-1219: BackerBar7075 (2.5 mm 7075-T6 bar behind the Flexfill 98A stop block, SEAR-CAD session 21) in 3D,
CalculiX through tools/fe, under SEAR-CAD's stop cases, with the slot edges of the two MidPlateV2 it bears in.

Model (geometry: backer_geom.py, mesh set px2_2026-12-20):
  body 0  the bar, seated on the two slot walls away from the block (the 0.05 mm fit taken up, as under load)
  body 1  SliderBody_MidPlateV2#1 cut round its slot (y 5.5 .. 7.5: the plate is 2.0 mm thick there), cut faces held
  body 2  MirrorSliderBody_MidPlateV2#1, the same at y -7.5 .. -5.5
  contact the bar's two seat faces on each slot's two seat walls, frictionless (no end restraint from friction: the bar
          is free to tilt in the fit and bear on the slot's inner edge, the conservative support)
  load    the stop block's force F along the lug face normal (radius at 130 deg from the sear pivot), spread uniformly
          over the bar's block-side faces where the block sits (y -5.5 .. +2.6: SEAR-ASM placed it against the -y plate)
  y       one bar node held in y (stabilizer; nothing else carries the bar along its axis)
F from SEAR-CAD (docs/sear_cad/flatface_s18.json blocks real_b2.5, the drawn block): Gent stiff 111 MPa 645.2 / 850.0 N,
secant stiff 200 MPa 866.1 / 1140.9 N at the 408 / 600 N shots; limits 338 / 460 MPa (SEAR-CAD, 7075-T6).
Contact is nonlinear: every force is its own solve (never scaled).

    python docs/fe/plates1219/backer.py [slot ...]   -> docs/fe/plates1219/backer.json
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

import backer_geom as BG  # noqa: E402
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA, SY_7075_MPA  # noqa: E402
from tools import fe  # noqa: E402

CKPT = HERE / "backer_ckpt.json"
OUT = HERE / "backer.json"
REL = lambda p: str(p.relative_to(REPO)).replace("\\", "/")  # noqa: E731
F_N = {"gent111": {"408": 645.2, "600": 850.0}, "secant200": {"408": 866.1, "600": 1140.9}}
LIMIT = {"408": FATIGUE_7075_25K_MPA, "600": SY_7075_MPA}
HAND = {"gent111": {"408": 218.9, "600": 288.3}, "secant200": {"408": 293.8, "600": 387.0}}  # SEAR-CAD Part C (hand)
N_BLOCK = [0.62, 0.0, 0.78]          # cone (60 deg) holding the bar's three block-side facets, not its 2.5 mm ends
T = BG.SEAT_T
SLOT = dict(x=(-207.4 + T[0], -201.1 + T[0]), z=(10.4 + T[1], 14.6 + T[1]))
BAR_SPAN_BOX = {"box": [[-207.2, -5.45, 10.6], [-201.3, 5.45, 14.3]]}
SLOT_EDGE_BOX = {"box": [[-207.4, -7.5, 10.4], [-201.1, 7.5, 14.6]]}   # bar ends + slot walls (peak_in of the slot case)


def case(model: str, shot: str, peak: str = "bar") -> dict:
    F = F_N[model][shot]
    geom = {"stl": REL(BG.BAR_STL), "part": "BackerBar7075#1", "mesh_set": BG.MESH_SET,
            "also": [{"stl": REL(BG.CHUNK_STL["plus"])}, {"stl": REL(BG.CHUNK_STL["minus"])}]}
    load_faces = {"box": [[-205.4, -5.5, 12.0], [-201.2, 2.6, 14.5]], "normal": N_BLOCK, "body": 0}
    contacts = []
    for b, (y0, y1) in ((1, (5.45, 7.45)), (2, (-7.45, -5.45))):
        slave = {"box": [[SLOT["x"][0], y0, SLOT["z"][0]], [SLOT["x"][1], y1, SLOT["z"][1]]],
                 "normal": [-v for v in N_BLOCK], "body": 0}
        master = {"box": [[SLOT["x"][0], y0 - 0.1, SLOT["z"][0]], [SLOT["x"][1], y1 + 0.1, SLOT["z"][1]]],
                  "normal": N_BLOCK, "body": b}
        contacts.append(fe.contact(slave, master, mu=0.0))
    cuts = []
    for b in (1, 2):
        cuts += [dict(fe.plane("x", BG.CHUNK_BOX[0][0]), body=b), dict(fe.plane("x", BG.CHUNK_BOX[1][0]), body=b),
                 dict(fe.plane("z", BG.CHUNK_BOX[0][2]), body=b), dict(fe.plane("z", BG.CHUNK_BOX[1][2]), body=b)]
    seat_mid = [-204.98 + T[0], 0.0, 11.206 + T[1]]
    c = dict(
        name=f"backer7075_{model}_{shot}" + ("" if peak == "bar" else f"_{peak}"),
        geometry=geom,
        material=["7075-T6", "7075-T6", "7075-T6"],
        allowable=LIMIT[shot],
        h=1.0,
        h_peak=0.06,
        refine=[dict(at=[-204.2, y, 12.5], r=3.0, h=0.3) for y in (-6.0, -3.0, 0.0, 3.0, 6.0)]
        + [dict(at=[-204.2, s * 5.5, 12.5], r=2.6, h=0.2) for s in (1, -1)],
        fix=[fe.fix(cuts)],
        loads=[fe.force(load_faces, (F * np.asarray(BG.LOAD_DIR)).tolist())],
        contacts=contacts,
        peak_in=BAR_SPAN_BOX if peak == "bar" else SLOT_EDGE_BOX,
    )
    c["fix"].append(fe.stabilize(seat_mid, "y", body=0))
    return c


SLOTS = {"secant200_600": ("secant200", "600", "bar"), "secant200_408": ("secant200", "408", "bar"),
         "gent111_600": ("gent111", "600", "bar"), "gent111_408": ("gent111", "408", "bar"),
         "secant200_600_slot": ("secant200", "600", "slot")}


def body_peaks(r) -> dict:
    """Highest von Mises per body (nodes), and the bar's at mid span / at its slot zones."""
    f = r.fields() if hasattr(r, "fields") else fe.load(r["key"]).fields()
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    tets, tb = np.asarray(f["tets"]), np.asarray(f["body"])
    body = np.full(len(X), -1)
    body[tets.ravel()] = np.repeat(tb, tets.shape[1])
    out = {}
    if True:
        for b, nm in ((0, "bar"), (1, "plate_plus"), (2, "plate_minus")):
            i = np.nonzero(body == b)[0]
            j = i[int(np.argmax(vm[i]))]
            out[nm] = dict(vm_MPa=round(float(vm[j]), 1), at_B=np.round(X[j], 3).tolist())
    return out


def main(slots=None, where: str = "winder") -> dict:
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"cases": {}}
    for slot in (slots or list(SLOTS)):
        model, shot, peak = SLOTS[slot]
        c = case(model, shot, peak)
        print(f"{slot}: {c['name']} key {fe.case_key(c)} cached {fe.is_cached(c)}", flush=True)
        r = fe.checkpoint_solve(CKPT, slot, c, where=where, quiet=True, timeout_s=7000.0)
        res = dict(name=c["name"], key=r["key"], F_N=F_N[model][shot], limit_MPa=LIMIT[shot],
                   hand_MPa=HAND[model][shot], n_nodes=r.get("n_nodes"),
                   peak_vm_MPa=round(float(r["peak_vm"]), 2), peak_at_B=[round(float(v), 3) for v in r["peak_at"]],
                   u=round(float(r["peak_vm"]) / LIMIT[shot], 4), converged=r.get("converged"),
                   change_pct=r.get("change_pct"), convergence=r.get("convergence"), peaks_by_pass=r.get("peaks_by_pass"),
                   unmasked_peak=r.get("unmasked_peak"), linear=r.get("linear"), reaction_audit=r.get("reaction_audit"),
                   contact=r.get("contact"), warnings=r.get("warnings"), body_peaks=body_peaks(fe.load(r["key"])))
        out["cases"][slot] = res
        print(f"  -> {r['key']} peak {r['peak_vm']:.1f} MPa at {np.round(r['peak_at'], 3).tolist()} "
              f"u {res['u']:.3f} (hand {HAND[model][shot]}) {r.get('convergence')}", flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)


# ----------------------------------------------------------------- the plate field's stop case (backer bearing in its slot)
def plate_stop_case(F_plate: float) -> dict:
    """SliderBody_MidPlateV2#1 on the registered field's own model (move2.station_case: MID-BR's pick supports, tied to
    OutPlateV2 at the front screws, rear pin holes held; mesh set px2_2026-12-20) loaded only by the backer bar bearing
    on its slot's two seat walls: F_plate along the lug-face normal, spread over the seat walls (linear: scales with F).
    Its own fine zone on the slot (h 0.15) and the peak read on MidPlateV2 (body 0)."""
    sys.path.insert(0, str(REPO / "docs" / "fe" / "fe_move"))
    sys.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))
    import move2
    move2.MESH_SET = BG.MESH_SET
    c = move2.station_case()
    seat = {"box": [[-207.4, 5.45, 10.4], [-201.1, 7.55, 14.6]], "normal": N_BLOCK, "body": 0}
    c["name"] = "midplateV2_1220_backer_slot_stop"
    c["refine"] = list(c["refine"]) + [dict(at=[-204.2, 6.5, 12.5], r=3.5, h=0.15)]
    c["loads"] = [fe.force(seat, (F_plate * np.asarray(BG.LOAD_DIR)).tolist())]
    c["h_peak"] = 0.06
    c["peak_in"] = {"box": [[-266.0, 3.4, -11.0], [14.1, 7.6, 25.5]], "body": 0}
    return c
