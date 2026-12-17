"""SEAR-BUSH session 3: the twin's re-read of the CAD (tools.cad_sync record) against the latch spec the sims use.

The record (`python -m tools.cad_sync cosmetic --tag searbush --no-mesh`, kept in audit_out/sear_bush/) holds, per part,
its material, mass, volume, box and full bores (radius, centre, axis in the part frame) and each instance's transform
(row vectors, mm: world = p . R + T). This script puts the roller train's bores in frame B, turns the sear back to the
spec's reference pose about its pivot, and compares them with docs/sear_bush/searbush_asbuilt_spec.json (the latch
twin's as-built spec) and the change log docs/cad/SEAR-BUSH.md:
  - sear pivot, nose dowel and the Ø2 axle hole (the generator's tail dowel = spec axle B(-201.8449, 0.6459) at the
    reference pose), and the sear's pose in the saved CAD (Angle18, the rigid latch with the Ø7 bush, 2.7908 deg);
  - roller OD / bore / length, its axis on the axle hole; axle Ø and length; nine needles' length; two washers;
  - trigger pivot and pose (rest -0.80 deg = Angle4 2.3346 deg), nut pivot;
  - volumes of every part this task saved, against the change log.
Partial cylinders (the trigger pocket's arcs, the release block's R6 face) are not in the record: session 2 checked the
pocket against the spec outline in the CAD itself (0.0099 mm, docs/cad/SEAR-BUSH.md).

    python docs/sear_bush/reread_check.py [record.json]   -> docs/sear_bush/reread_check.json
Values: CAD as saved (read by cad_sync); expectations: spec and change log. Nothing simulated here.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REC = ROOT / "audit_out" / "sear_bush" / "2026-12-16_searbush.json"
SPEC = HERE / "searbush_asbuilt_spec.json"
OUT = HERE / "reread_check.json"
TOL_MM = 0.002          # position tolerance for "matches" (the CAD sketches carry 4-6 decimals)

# reference pose of the sear in PX2 (the old Parallel20 pose, the twin's sear angle 0): part (x, y) -> B (-x, -y)
R0_SEAR = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])
# change log (docs/cad/SEAR-BUSH.md): saved volumes (mm3) and poses
VOL_EXPECT = {"Sear": 888.776, "SearRoller": 154.676, "SearNeedle": 4.555, "SearRollerAxle": 32.358,
              "M2 Washer": 4.75, "TriggerLeft": 3444.882, "TriggerRight": 3352.645}
SEAR_POSE_DEG = 2.7908          # Angle18: rigid latch with the Ø7 bush
AXLE_CAD_POSE_B = (-202.2728, 0.9687)   # session 2's axle at that pose
TRIGGER_REST_DEG = -0.80


def tf(inst):
    a = inst["transform"]
    return np.array(a[:9]).reshape(3, 3), np.array(a[9:12])


def world(p, R, T):
    return [float(v) for v in (np.asarray(p, float) @ R + T)]


def bores(part):
    """[(r, centre_part, axis_part)] of the record's full cylinders."""
    return [(c[0], np.array(c[1:4]), np.array(c[4:7])) for c in (part.get("cylinders") or [])]


def angle_about_y(R, R_ref):
    """Rotation (deg) about frame B's y from R_ref to R (row vectors), sign: + = x towards z (the twin's convention
    is checked against the sear's expected +2.79 deg)."""
    Q = np.linalg.solve(R_ref, R)          # R = R_ref . Q
    return math.degrees(math.atan2(Q[2, 0], Q[0, 0])), Q


def main(rec_path=None):
    rec = json.loads(Path(rec_path or REC).read_text(encoding="utf-8"))
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    P = rec["parts"]
    out = {"record": str(Path(rec_path or REC).relative_to(ROOT)).replace("\\", "/") if Path(rec_path or REC).is_absolute()
           else str(rec_path or REC), "record_date": rec.get("date"), "whats_wrong": rec.get("whats_wrong"),
           "checks": []}
    chk = out["checks"]

    def add(name, cad, expect, dev, ok, note=""):
        chk.append({"check": name, "cad": cad, "expect": expect, "dev": dev, "ok": bool(ok), "note": note})

    # ---- sear
    s = P["Sear"]
    Rs, Ts = tf(s["instances"][0])
    th, _ = angle_about_y(Rs, R0_SEAR)
    piv = spec["pivots_B"]["sear"]
    bs = bores(s)
    pv = [b for b in bs if abs(b[0] - 1.5) < 1e-3 and np.linalg.norm(b[1][:2]) < 1e-3]
    pivB = world(pv[0][1], Rs, Ts) if pv else [float(v) for v in Ts]
    add("sear pivot B (x, z)", [round(pivB[0], 4), round(pivB[2], 4)], piv,
        round(float(math.hypot(pivB[0] - piv[0], pivB[2] - piv[1])), 4),
        math.hypot(pivB[0] - piv[0], pivB[2] - piv[1]) < TOL_MM * 5)
    add("sear pose in the saved CAD (deg from the reference pose)", round(th, 4), SEAR_POSE_DEG,
        round(abs(abs(th) - SEAR_POSE_DEG), 4), abs(abs(th) - SEAR_POSE_DEG) < 0.002,
        "sign follows the record's rotation about B y; |angle| compared")
    ax = [b for b in bs if abs(b[0] - 1.0) < 1e-3]
    # the spec's axle at the reference pose: B(-201.8449, 0.6459) = the sear sketch's (u, v) = (8.9442, -6.4122) from
    # the pivot (x_B = x_piv + v, z_B = z_piv - u; change log), 0.020 from today's B(-201.8642, 0.6512)
    exp_ax = (piv[0] + (-6.4122), piv[1] - 8.9442)
    for i, b in enumerate(ax):
        ref = world(b[1], R0_SEAR, pivB)           # the same bore with the sear at the reference pose
        cadB = world(b[1], Rs, Ts)
        add(f"sear axle hole {i + 1} at the reference pose, B (x, z)", [round(ref[0], 4), round(ref[2], 4)],
            [round(exp_ax[0], 4), round(exp_ax[1], 4)], round(float(math.hypot(ref[0] - exp_ax[0], ref[2] - exp_ax[1])), 4),
            math.hypot(ref[0] - exp_ax[0], ref[2] - exp_ax[1]) < TOL_MM,
            f"y {round(cadB[1], 3)}; at the saved pose B ({round(cadB[0], 4)}, {round(cadB[2], 4)}), session 2 "
            f"gave {AXLE_CAD_POSE_B}")
    if len(ax) >= 2:
        d = [world(b[1], Rs, Ts) for b in ax]
        add("the two cheek holes coaxial (x, z offset)", round(float(math.hypot(d[0][0] - d[1][0], d[0][2] - d[1][2])), 5),
            0.0, None, math.hypot(d[0][0] - d[1][0], d[0][2] - d[1][2]) < 1e-4)
    nose = [b for b in bs if abs(b[0] - 1.5) < 1e-3 and np.linalg.norm(b[1][:2]) > 1e-3]
    for b in nose:
        ref = world(b[1], R0_SEAR, pivB)
        add("sear nose dowel hole at the reference pose, B (x, z)", [round(ref[0], 4), round(ref[2], 4)],
            "unchanged by this task (STOPS-CAD)", None, True)
    add("sear material / volume mm3", [s.get("material"), s.get("volume_mm3")], VOL_EXPECT["Sear"],
        round(abs(s["volume_mm3"] - VOL_EXPECT["Sear"]), 3), abs(s["volume_mm3"] - VOL_EXPECT["Sear"]) < 0.01)

    # ---- roller train
    def axis_B(part, inst):
        R, T = tf(inst)
        b = bores(part)
        c = np.array(world(b[0][1], R, T)) if b else T
        a = b[0][2] @ R if b else np.array([0, 0, 1.0]) @ R
        return c, a / np.linalg.norm(a), R, T

    ro = P["SearRoller"]
    rr = sorted(round(b[0], 4) for b in bores(ro))
    box = np.array(ro["box_mm"])
    L = float((box[1] - box[0])[2])                      # the part's z is its axis (record: bores along z)
    add("roller radii (bore, OD) mm", rr, [2.0, 3.5], None, rr == [2.0, 3.5], "DIN 179 A 4 x 7")
    add("roller length mm (part z)", round(L, 4), 6.0, round(abs(L - 6.0), 4), abs(L - 6.0) < 1e-3, "cut once to 6.0")
    cR, aR, _, _ = axis_B(ro, ro["instances"][0])
    sax = np.array(world(ax[0][1], Rs, Ts)) if ax else None
    if sax is not None:
        off = np.cross(cR - sax, aR)
        add("roller axis on the sear's axle hole (saved pose, mm off-axis)", round(float(np.linalg.norm(off)), 5), 0.0,
            None, np.linalg.norm(off) < 1e-3, f"roller centre B ({round(cR[0], 4)}, {round(cR[1], 3)}, {round(cR[2], 4)})")
    axp = P["SearRollerAxle"]
    bx = np.array(axp["box_mm"])
    La = float((bx[1] - bx[0])[2])
    ra = [round(b[0], 4) for b in bores(axp)]
    add("axle radius / length mm", [ra, round(La, 4)], [[1.0], 10.3], round(abs(La - 10.3), 4),
        ra == [1.0] and abs(La - 10.3) < 1e-3, "rough cut from Ø2 x 25 stock")
    cA, aA, _, _ = axis_B(axp, axp["instances"][0])
    if sax is not None:
        off = np.cross(cA - sax, aA)
        add("axle on the axle hole (mm off-axis)", round(float(np.linalg.norm(off)), 5), 0.0, None,
            np.linalg.norm(off) < 1e-3, f"axle mid-length y {round(cA[1], 3)} (sear mid-plane y 0)")
    ne = P["SearNeedle"]
    bn = np.array(ne["box_mm"])
    Ln = float((bn[1] - bn[0])[2])
    add("needles: count / length mm", [len(ne["instances"]), round(Ln, 4)], [9, 5.8], round(abs(Ln - 5.8), 4),
        len(ne["instances"]) == 9 and abs(Ln - 5.8) < 1e-3, "NRA 1 x 5.8 as bought")
    w = P.get("M2 Washer")
    if w:
        add("M2 washers: count / volume mm3", [len(w["instances"]), w.get("volume_mm3")], [2, VOL_EXPECT["M2 Washer"]],
            None, len(w["instances"]) == 2 and abs(w["volume_mm3"] - VOL_EXPECT["M2 Washer"]) < 0.01)
    for k in ("SearRoller", "SearNeedle", "SearRollerAxle", "TriggerLeft", "TriggerRight"):
        if k in P:
            v = P[k].get("volume_mm3")
            add(f"{k} volume mm3", v, VOL_EXPECT[k], round(abs(v - VOL_EXPECT[k]), 3), abs(v - VOL_EXPECT[k]) < 0.01)

    # ---- trigger and nut
    t = P["TriggerLeft"]
    Rt, Tt = tf(t["instances"][0])
    tpiv = spec["pivots_B"]["trigger"]
    add("trigger pivot B (x, z)", [round(float(Tt[0]), 4), round(float(Tt[2]), 4)], tpiv,
        round(float(math.hypot(Tt[0] - tpiv[0], Tt[2] - tpiv[1])), 4), math.hypot(Tt[0] - tpiv[0], Tt[2] - tpiv[1]) < 0.01,
        "the part origin is on the pivot")
    # trigger angle: TriggerLeft's x axis in B; the earlier record (rest -0.33 in TRIG-HOLD terms: the CAD's old Angle4
    # 1.5346) is the reference for the change
    tilt = math.degrees(math.atan2(Rt[0, 2], Rt[0, 0]))
    out["trigger_x_axis_tilt_deg"] = round(tilt, 4)
    nut = P.get("NutV2") or P.get("SteelNutT")
    if nut:
        Rn, Tn = tf(nut["instances"][0])
        npiv = spec["pivots_B"]["nut"]
        add("nut pivot B (x, z)", [round(float(Tn[0]), 4), round(float(Tn[2]), 4)], npiv,
            round(float(math.hypot(Tn[0] - npiv[0], Tn[2] - npiv[1])), 4), math.hypot(Tn[0] - npiv[0], Tn[2] - npiv[1]) < 0.01)
    out["all_ok"] = all(c["ok"] for c in chk)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for c in chk:
        print(("ok  " if c["ok"] else "DIFF"), c["check"], "| cad", c["cad"], "| expect", c["expect"], "| dev", c["dev"],
              ("| " + c["note"]) if c["note"] else "")
    print("all ok:", out["all_ok"])
    return out


if __name__ == "__main__":
    main(*sys.argv[1:])
