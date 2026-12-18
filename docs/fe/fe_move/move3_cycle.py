"""FE-MOVE3: the outer plate's stress over the whole cycle from the stations (moving_outplate_v2, the 12-12 STEP), every timeline sample.

Per sample (p2_pick, 250 gr, EA 300, n 241, the twin's default timeline; forces from the sample, nothing re-solved):
  front pin  0.5 N1 on the front slot's lower wall at rear pin x + 20 (station path 0, share 0.5 = one side's whole normal)
  rear pin   0.5 |N2| on the rear slot's lower (N2 > 0, path 1) or upper wall (N2 < 0, path 2) at rear pin x
  pivot      half the lever-pivot reaction, force ON the plate = C u + H (midarm on the lever + hand), from the sample's
             midarm force (value, direction), carriage_lever_angle_deg and carriage_hand_N; joint J on the midarm line at
             the lever angle, hand normal to the grip radius (FE-COCK's grip-angle offset), sign against C's moment
  latched    when the nut holds the string: trigger, sear and nut pin forces of TRIG-HW's latched statics at that string
             force (docs/trigger_hw/trig_hw.py pin_forces), 0.5 of each per outer plate (bound, like the slot share)
u = von Mises / 276 MPa (6061-T6). Writes docs/fe/fe_move/move3.json "cycle" and "rear_stop".

    python docs/fe/fe_move/move3_cycle.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "docs" / "trigger_hw"))

import move3 as M3  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools.fe.case import settings  # noqa: E402

OUT = HERE / "move3.json"
P = np.array(M3.PIVOT)
CP0 = np.array([-144.1332, -4.5493])     # FE-COCK: lever joint and grip at stow (frame B x, z)
G0 = np.array([-13.3514, -4.186])
A_G = math.atan2(*(G0 - P)[::-1]) - math.atan2(*(CP0 - P)[::-1])


def load_stations():
    cdir = settings()["cache"] / "moving_outplate_v3"   # the 12-17 STEP (LIMB-TWIN 12-18); v2 the 12-12 STEP (decision 14)
    meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    z = np.load(cdir / "stations.npz")
    paths = [z[f"path_{i}"].astype(np.float64) for i in range(len(meta["paths"]))]
    return meta, paths, z["surf_nodes"], z["s_ref"].astype(np.float64)


def interp(Pk: np.ndarray, q: float) -> np.ndarray:
    n = Pk.shape[2]
    q = min(max(q, 0.0), n - 1)
    a = min(int(q), n - 2)
    f = q - a
    return (1 - f) * Pk[:, :, a] + f * Pk[:, :, a + 1]


def q_of(pd: dict, p: float) -> float | None:
    q = (p - pd["p0_mm"]) / pd["step_mm"]
    if q < -0.5 or q > pd["n"] - 0.5:
        return None
    return q


def pivot_force(s: dict) -> tuple[np.ndarray, dict] | None:
    """Force ON both outer plates together from the lever pivot (x, z), from the sample's own solved forces."""
    sc = s.get("scalars") or {}
    f = {x["id"]: x for x in s.get("forces") or []}
    if "carriage_C_N" not in sc or "midarm_on_carriage" not in f:
        return None
    m = f["midarm_on_carriage"]
    C = float(m["value_N"])
    Q = np.array([m["point_B"][0], m["point_B"][2]])
    u = -np.array([m["direction_B"][0], m["direction_B"][2]])       # u = (Q - J)/|Q - J|
    a = math.radians(float(sc["carriage_lever_angle_deg"]["value"]))
    best = None
    for sg in (1.0, -1.0):                                          # lever_deg is |atan2|: both signs, keep J behind Q
        e = np.array([math.cos(a), sg * math.sin(a)])
        den = u[0] * e[1] - u[1] * e[0]
        if abs(den) < 1e-12:
            continue
        t = ((Q - P)[0] * e[1] - (Q - P)[1] * e[0]) / den
        J = Q - t * u
        if t > 0 and float((J - P) @ e) > 0 and (best is None or t < best[0]):
            best = (t, J)
    if best is None:
        return None
    t_mid, J = best
    Cv = C * u                                                      # midarm on the lever at J
    ag = math.atan2(*(J - P)[::-1]) + A_G
    rg = np.array([math.cos(ag), math.sin(ag)])
    h_perp = np.array([-rg[1], rg[0]])
    mC = float((J - P)[0] * Cv[1] - (J - P)[1] * Cv[0])
    hand = float(sc["carriage_hand_N"]["value"])
    H = -math.copysign(hand, mC) * h_perp
    F = Cv + H                                                      # on the plates = -(pivot on the lever)
    return F, dict(J=J.round(3).tolist(), midarm_len_mm=round(t_mid, 3), C_N=round(C, 3), hand_N=round(hand, 3))


def latched_forces(s: dict) -> dict | None:
    f = {x["id"]: x for x in s.get("forces") or []}
    if "string_on_nut" not in f:
        return None
    import trig_hw
    return trig_hw.pin_forces(float(f["string_on_nut"]["value_N"]))


def field(meta, paths, s: dict) -> tuple[np.ndarray, dict]:
    pdm = meta["paths"]
    S6 = np.zeros(paths[0].shape[:2])
    info = {}
    sc = s.get("scalars") or {}
    if "carriage_N1_N" in sc:
        xR = float(s["poses"]["carriage"]["origin_B"][0])
        n1, n2 = float(sc["carriage_N1_N"]["value"]), float(sc["carriage_N2_N"]["value"])
        if n1 > 0:
            q = q_of(pdm[0], xR + 20.0)
            if q is not None:
                S6 += n1 * interp(paths[0], q)
        k = 1 if n2 >= 0 else 2
        q = q_of(pdm[k], xR)
        if q is not None and n2 != 0:
            S6 += abs(n2) * interp(paths[k], q)
        info.update(xR=round(xR, 3), N1=round(n1, 3), N2=round(n2, 3))
        pf = pivot_force(s)
        if pf is not None:
            F, pinfo = pf
            Fh = 0.5 * F                                            # per outer plate
            mag = float(np.linalg.norm(Fh))
            th = math.degrees(math.atan2(Fh[1], Fh[0])) % 360.0
            S6 += mag * interp(paths[3], th / pdm[3]["step_deg"])
            info.update(pivot_N_per_plate=round(mag, 3), pivot_deg=round(th, 2), **pinfo)
    lf = latched_forces(s)
    if lf is not None:
        for j, name in enumerate(("trigger", "sear", "nut")):
            S6 += M3.SHARE * float(lf[f"{name}_N"]) * paths[4 + j][:, :, 0]
        info.update(latched={k: round(v * M3.SHARE, 2) for k, v in lf.items()})
    return S6, info


def rear_stop(meta, paths, surf_nodes, s_ref, X, away) -> dict:
    """FE-COCK's E40 rear-stop load (pins at x -163.52 / -183.52, N1 478.3 / N2 -191.1 N at share 0.5 with mu 0.2, half
    the pivot reaction) through the stations, against (a) CalculiX on the station mesh with FE-COCK's uniform 3 mm flank
    patches (the station study itself, meta mesh_fe_key) and (b) FE-COCK's own STEP solve 33468b24 (its mesh, interpolated)."""
    from tools import fe
    from tools.fe.twin import interpolate
    rs = M3.fe_cock_loads()
    pdm = meta["paths"]
    S6 = rs["N1_N"] * interp(paths[0], q_of(pdm[0], -163.52)) + abs(rs["N2_N"]) * interp(paths[2], q_of(pdm[2], -183.52))
    Fh = -0.5 * np.array(rs["R_piv_vec_N"])
    th = math.degrees(math.atan2(Fh[1], Fh[0])) % 360.0
    S6 += float(np.linalg.norm(Fh)) * interp(paths[3], th / pdm[3]["step_deg"])
    vm_mv = MV.vm6(S6)
    vm_ref = MV.vm6(s_ref)                                  # in-house solve of the station study's own load
    r5 = fe.load(meta["mesh_fe_key"])
    vm_5 = r5.fields()["vm"][surf_nodes]
    rc = fe.load("33468b247a7614d1")
    fc = rc.fields()
    vm_c, _ = interpolate(fc["nodes"], fc["tets"], fc["vm"], X)
    def pk(v):
        j = int(np.nonzero(away)[0][int(np.argmax(v[away]))])
        return round(float(v[j]), 2), X[j].round(2).tolist()
    d_pins = np.minimum(np.hypot(X[:, 0] + 163.52, X[:, 2] - 14.9), np.hypot(X[:, 0] + 183.52, X[:, 2] - 9.1))
    d_piv = np.hypot(X[:, 0] - M3.PIVOT[0], X[:, 2] - M3.PIVOT[1])
    far = away & (d_pins > 6.5) & (d_piv > 4.5)
    out = dict(load="FE-COCK E40 rear stop", pivot_N_per_plate=round(float(np.linalg.norm(Fh)), 2), pivot_deg=round(th, 2))
    for name, v in (("moving_field", vm_mv), ("station_study_ccx", vm_5), ("inhouse_same_load", vm_ref),
                    ("fe_cock_33468b24_interpolated", vm_c)):
        p_, at = pk(v)
        out[name] = dict(peak_MPa=p_, at=at, u=round(p_ / M3.ALLOWABLE, 4))
    for name, v in (("station_study_ccx", vm_5), ("fe_cock_33468b24_interpolated", vm_c)):
        du = np.abs(vm_mv - v)[far] / M3.ALLOWABLE
        out[name]["moving_vs_this_peak_pct"] = round(100 * (out["moving_field"]["peak_MPa"] / out[name]["peak_MPa"] - 1), 2)
        out[name]["far_max_du"] = round(float(du.max()), 4)
        out[name]["far_worst_at"] = X[far][int(np.argmax(du))].round(2).tolist()
    out["far_zone"] = "more than 6.5 mm from both pin contacts, 4.5 mm from the pivot axis, 2.5 mm from the held holes"
    return out


def run():
    from tools import fe
    meta, paths, surf_nodes, s_ref = load_stations()
    r = fe.load(meta["mesh_fe_key"])
    X = r.fields()["nodes"][surf_nodes].astype(np.float64)
    d_hold = np.min([np.hypot(X[:, 0] - cx, X[:, 2] - cz) for (cx, cz), _, _ in M3.BODY_HOLES], axis=0)
    away = d_hold > 2.5
    samps = M3.timeline()
    rows = []
    for i, s in enumerate(samps):
        S6, info = field(meta, paths, s)
        if not info:
            continue
        u = MV.vm6(S6) / M3.ALLOWABLE
        j_all = int(np.argmax(u))
        j_away = int(np.nonzero(away)[0][int(np.argmax(u[away]))])
        rows.append(dict(i=i, t_s=s.get("t_s"), phase=f"{s.get('phase')}/{s.get('segment')}", **info,
                         u_max=round(float(u[j_all]), 4), at=X[j_all].round(2).tolist(),
                         u_max_away=round(float(u[j_away]), 4), at_away=X[j_away].round(2).tolist()))
    rstop = rear_stop(meta, paths, surf_nodes, s_ref, X, away)
    print("rear stop", json.dumps(rstop), flush=True)
    best = max(rows, key=lambda r_: r_["u_max"])
    best_away = max(rows, key=lambda r_: r_["u_max_away"])
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    out["cycle"] = dict(
        label="simulated (linear FE stations x the sample's solved loads; share 0.5 per outer plate, a bound)",
        station_cache=meta["station_cache"], mesh_fe_key=meta["mesh_fe_key"], n_samples=len(rows),
        peak=best, peak_away_from_held_holes=best_away, rows=rows)
    out["rear_stop"] = rstop
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print("peak", json.dumps(best), "\npeak away", json.dumps(best_away), flush=True)
    return out


if __name__ == "__main__":
    run()
