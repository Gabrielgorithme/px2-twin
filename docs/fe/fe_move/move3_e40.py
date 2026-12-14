"""FE-MOVE3: the outer plate's cycle at limb E 37 GPa (design case, Gabriel 12-14 via the coordinator) and E 40 GPa
(the earlier design case, kept for the record; audit 12-14).

The twin's default timeline (move3_cycle.py, study._default_timeline: p2_pick, 250 gr, EA 300, n 241) is solved at the
nominal limb E 35 GPa. The design case for this plate is E 40 (FE-COCK `E_SCALE = 40/35`, rear_stop_E40, MID-BR N1 at
E40). Basis for the E40 timeline, the same as FE-COCK's: at a fixed pose the limb deflection is set by the geometry, so
the string force is proportional to the limb modulus, and every carriage, lever and latch force of a sample is linear in
the string force (slot normals N1 N2, midarm C, hand, string on the nut; trig_hw.pin_forces is linear in F_string). Each
sample's forces are scaled by 40/35, the poses kept, and the whole cycle is re-run through the stations (every sample
re-scanned, so the worst sample is found again rather than assumed).

Two shares of the slot-pin normal per outer plate: the bound kept for margins (the whole side, 0.5 N1, FE-COCK's
convention) and the derived stiffness share (outer 0.567 of its side, move3_share.py, CalculiX dae49182 / fd8b5f05). The
derived share scales only the slot-pin part; the lever pivot and the latched pins stay as in move3_cycle.py.
Writes move3.json "cycle_E37" and "cycle_E40" (rows hold every case).

    python docs/fe/fe_move/move3_e40.py
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import move3_cycle as CY  # noqa: E402

M3, MV = CY.M3, CY.MV
E_SCALE = 40.0 / 35.0
E37_SCALE = 37.0 / 35.0
SHARE_DERIVED = 0.567          # outer plate's part of its side's slot-pin normal (handoff, stiffness share)
MU0_FACTOR = 1.021             # sensitivity_s94: mu 0 vs mu 0.2 at the slot end (move3_sens.py)
CCX_PEAK_E35 = 263.0           # CalculiX c2f3396323157938, sample 94, converged +2.0 %


def scaled(s: dict, k: float, pins: bool = True) -> dict:
    s = copy.deepcopy(s)
    sc = s.get("scalars") or {}
    for name in ("carriage_N1_N", "carriage_N2_N"):
        if name in sc:
            sc[name]["value"] = float(sc[name]["value"]) * (k if pins else 0.0)
    if "carriage_hand_N" in sc:
        sc["carriage_hand_N"]["value"] = float(sc["carriage_hand_N"]["value"]) * k
    for f in s.get("forces") or []:
        if f["id"] in ("midarm_on_carriage", "string_on_nut"):
            f["value_N"] = float(f["value_N"]) * k
    return s


def run():
    from tools import fe
    meta, paths, surf_nodes, _ = CY.load_stations()
    X = fe.load(meta["mesh_fe_key"]).fields()["nodes"][surf_nodes].astype(np.float64)
    samps = M3.timeline()
    rows = []
    for i, s in enumerate(samps):
        S35, info = CY.field(meta, paths, s)
        if not info:
            continue
        S40, _ = CY.field(meta, paths, scaled(s, E_SCALE))
        Srest, _ = CY.field(meta, paths, scaled(s, E_SCALE, pins=False))
        Sder = Srest + SHARE_DERIVED * (S40 - Srest)
        S37, _ = CY.field(meta, paths, scaled(s, E37_SCALE))
        Srest37, _ = CY.field(meta, paths, scaled(s, E37_SCALE, pins=False))
        Sder37 = Srest37 + SHARE_DERIVED * (S37 - Srest37)
        r = dict(i=i, t_s=s.get("t_s"), phase=f"{s.get('phase')}/{s.get('segment')}",
                 xR=info.get("xR"), N1_E35=info.get("N1"))
        for tag, S in (("E35", S35), ("E37", S37), ("E37_derived_share", Sder37), ("E40", S40), ("E40_derived_share", Sder)):
            u = MV.vm6(S) / M3.ALLOWABLE
            j = int(np.argmax(u))
            r[tag] = dict(u=round(float(u[j]), 4), MPa=round(float(u[j]) * M3.ALLOWABLE, 1), at=X[j].round(2).tolist())
        rows.append(r)
    pk = {t: max(rows, key=lambda r_: r_[t]["u"]) for t in ("E35", "E37", "E37_derived_share", "E40", "E40_derived_share")}
    ccx40 = CCX_PEAK_E35 * E_SCALE
    out = json.loads(CY.OUT.read_text(encoding="utf-8"))
    ccx37 = CCX_PEAK_E35 * E37_SCALE
    out["cycle_E37"] = dict(
        label="simulated (stations x the sample's loads scaled 37/35 to limb E 37 GPa, FE-COCK's basis); report only",
        part="SliderBody_OutPlateV2 and its mirror, 6061-T6 (allowable 276 MPa)", e_scale=E37_SCALE,
        share_derived=SHARE_DERIVED, peak_E37_bound=pk["E37"], peak_E37_derived_share=pk["E37_derived_share"],
        ccx_peak_E37_MPa=round(ccx37, 1), ccx_peak_E37_u=round(ccx37 / M3.ALLOWABLE, 4),
        ccx_peak_E37_mu0_u=round(ccx37 * MU0_FACTOR / M3.ALLOWABLE, 4),
        exceeding_samples_E37_bound=[r_["i"] for r_ in rows if r_["E37"]["u"] > 1.0],
        exceeding_samples_E37_derived=[r_["i"] for r_ in rows if r_["E37_derived_share"]["u"] > 1.0],
        rows_see="cycle_E40.rows (E37 columns)")
    out["cycle_E40"] = dict(
        label="simulated (stations x the sample's loads scaled 40/35 to limb E 40 GPa, FE-COCK's basis); report only",
        basis="string force proportional to limb E at a fixed pose; carriage, lever and latch statics linear in it",
        e_scale=E_SCALE, share_derived=SHARE_DERIVED, n_samples=len(rows),
        peak_E35=pk["E35"], peak_E40_bound=pk["E40"], peak_E40_derived_share=pk["E40_derived_share"],
        ccx_peak_E40_MPa=round(ccx40, 1), ccx_peak_E40_u=round(ccx40 / M3.ALLOWABLE, 4),
        ccx_peak_E40_mu0_u=round(ccx40 * MU0_FACTOR / M3.ALLOWABLE, 4),
        exceeding_samples_E40_bound=[r_["i"] for r_ in rows if r_["E40"]["u"] > 1.0],
        exceeding_samples_E40_derived=[r_["i"] for r_ in rows if r_["E40_derived_share"]["u"] > 1.0],
        rows=rows)
    CY.OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for t in pk:
        print(t, json.dumps(pk[t]), flush=True)
    print("ccx E40", round(ccx40, 1), "u", round(ccx40 / M3.ALLOWABLE, 4), "mu0 u",
          round(ccx40 * MU0_FACTOR / M3.ALLOWABLE, 4), flush=True)
    print("ccx E37", round(ccx37, 1), "u", round(ccx37 / M3.ALLOWABLE, 4), "mu0 u",
          round(ccx37 * MU0_FACTOR / M3.ALLOWABLE, 4), out["cycle_E37"]["exceeding_samples_E37_bound"], flush=True)
    print("exceeding bound", out["cycle_E40"]["exceeding_samples_E40_bound"], flush=True)
    print("exceeding derived", out["cycle_E40"]["exceeding_samples_E40_derived"], flush=True)


if __name__ == "__main__":
    run()
