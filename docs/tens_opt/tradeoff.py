"""TENS-OPT: joins the static map (map.json) and the after-shot map (dryfire_map.json): per anchor, the bolt energies,
the hard limits at E 40, the dry-fire capability of every cam/anchor part (AS-SIZE's limits and log-linear EA
method), the Tensioner ear root stress (AS-SIZE's formula with the knob moved); then the best anchor under each
margin policy, interpolated on the map grid (cubic) and listed for a direct re-solve.

    python docs/tens_opt/tradeoff.py   -> docs/tens_opt/tradeoff.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
G = 0.06479891e-3  # kg per grain
E40 = 40.0 / 35.0
TODAY = (-188.187, 27.677)
# AS-SIZE limits (docs/handoffs/AS-SIZE.md section 2; stress per N from its EA 300 row, simulated FE / hand, assumed
# model): load that brings the part to yield (7075-T6 503 MPa unless stated)
LIMITS = {
    "cam primary post root (Tp)": ("Tp", 503.0 / 478.0 * 858.4),
    "cam lug and pillar (Tp)": ("Tp", 503.0 / 369.0 * 858.4),
    "cam primary groove (Tp)": ("Tp", 503.0 / 237.0 * 858.4),
    "cam H1 boss root (Ts)": ("Ts", 503.0 / 445.0 * 1657.2),
    "cam H1 lobe at boss root (Ts)": ("Ts", 503.0 / 325.0 * 1657.2),
    "CableKnob countersink, 6061 (Ts)": ("Ts", 276.0 / 85.0 * 1657.2),
    "M6 10.9 shear, clamped (Ts)": ("Ts", 0.577 * 940.0 / 124.0 * 1657.2),
    "Tensioner slot-end bearing, 6061 (Ts)": ("Ts", 276.0 / 81.0 * 1657.2),
    "cam bore / axle pin dowel (axle)": ("axle", 1e9),
}
# AS-SIZE ear root model (hand_checks.py cableknob_rows (f)): root x -197, y 17.6..32.8, t 5.1, cable 4.55 above
EAR = dict(t=5.1, h=20.0 - (12.9 + 18.0) / 2, root_x=-197.0, root_y=(17.6, 32.8))


def ear_root_per_N(knob, th_deg, b=None, t=None, root_y=None):
    """AS-SIZE's ear-root von Mises per N of cable (hand, assumed): same formula, knob moved; the root section can be
    grown (b, t) and moved (root_y) for a redesigned ear."""
    root_y = root_y or EAR["root_y"]
    b = b or (root_y[1] - root_y[0])
    t = t or EAR["t"]
    yc = 0.5 * (root_y[0] + root_y[1])
    dx, dy, h = knob[0] - EAR["root_x"], knob[1] - yc, EAR["h"]
    th = math.radians(th_deg)
    fx, fy = math.cos(th), math.sin(th)
    s_axial = fx / (b * t)
    s_inplane = abs(fy * dx - fx * dy) / (t * b ** 2 / 6)
    s_oop = h * fx / (b * t ** 2 / 6)
    tau_tors = h * fy / (0.267 * b * t ** 2)
    tau_sh = 1.5 * fy / (b * t)
    c = math.sqrt((s_axial + s_inplane + s_oop) ** 2 + 3 * (0.75 * tau_tors) ** 2)
    c_mid = math.sqrt((s_axial + s_oop) ** 2 + 3 * (tau_tors + tau_sh) ** 2)
    return max(c, c_mid)


def ea_at(loads: dict, limit: float):
    """Largest dry-fire EA (kN) with load <= limit, log-linear between the band points 75 / 300 / 1200 (AS-SIZE)."""
    pts = sorted(loads.items())
    if limit >= pts[-1][1]:
        return 1200.0
    if limit < pts[0][1]:
        return pts[0][0]
    for (e0, l0), (e1, l1) in zip(pts, pts[1:]):
        if l0 <= limit <= l1:
            return e0 * (e1 / e0) ** ((limit - l0) / (l1 - l0))
    return None


def rows():
    M = {tuple(r["anchor"]): r for r in json.loads((HERE / "map.json").read_text(encoding="utf-8"))["rows"]}
    D = {tuple(c["anchor"]): c for c in json.loads((HERE / "dryfire_map.json").read_text(encoding="utf-8"))["cases"]}
    out = []
    for k, r in M.items():
        c = D[k]
        run = {(x["gr"], x["ea"]): x for x in c["runs"]}
        bolt = {gr: 0.5 * gr * G * run[(gr, 300.0)]["v"] ** 2 for gr in (154.0, 250.0, 400.0)}
        dry = {ea: run[(0.0, ea)]["peaks"] for ea in (75.0, 300.0, 1200.0)}
        caps = {name: ea_at({ea: dry[ea][key] for ea in dry}, lim) for name, (key, lim) in LIMITS.items()}
        th_brace = math.degrees(math.atan2(*reversed([-v for v in r["brace"]["cable_dir_cam_to_knob"]])))
        ear = ear_root_per_N(k, th_brace)
        ear_lim = 276.0 / ear  # 6061-T6 as drawn
        caps["Tensioner ear root, as drawn section, 6061 (Ts)"] = ea_at({ea: dry[ea]["Ts"] for ea in dry}, ear_lim)
        caps["Tensioner ear root, as drawn section, 7075 (Ts)"] = ea_at({ea: dry[ea]["Ts"] for ea in dry}, 503.0 / ear)
        out.append(dict(
            anchor=list(k), dLs=r["dLs"], Ls=r["Ls"], dU_J=r["dU_J"], latched_dU_J=r["latched_dU_J"],
            bolt_J=bolt, v154=run[(154.0, 300.0)]["v"],
            hand_E40=r["hand_N"] * E40, hooks_rear_stop_E40=r["hooks_rear_stop_N"] * E40, latched_nut_E35=r["latched_N"],
            peak_E40=r["peak_N"] * E40, Ts_rear_stop_E40=r["rear_stop"]["Ts"] * E40, Tp_rear_stop_E40=r["rear_stop"]["Tp"] * E40,
            brace_Tp_E30=r["brace_Tp"] * 30 / 35, rot=r["rot"], catch_margin_mm=r["catch_margin_mm"],
            shot154=run[(154.0, 300.0)]["peaks"], dry=dry, caps=caps,
            cap_system=min(caps.values()), cap_governing=min(caps, key=caps.get),
            ear_MPa_per_N=ear, ear_154_MPa=ear * run[(154.0, 300.0)]["peaks"]["Ts"], cable_brace_deg=th_brace,
            full=r["full"], rear_stop=r["rear_stop"], brace=r["brace"], post_to_axle_min=r["post_to_axle_min"],
            cab_s=r["cab_s"]))
    return out


def frontier(R, budgets=(105.6, 110.0, 112.5, 115.0, 117.5, 120.0), cap_min=318.0):
    """Best anchor per hand-force budget (E40) on the cubic-interpolated map (0.5 mm grid), with the dry-fire
    capability >= cap_min (cam and anchor parts; the Tensioner is redesigned with the knob, so its ear row is left
    out), hooks at the rear stop <= 600 N (E40), brace Tp >= 10 N (E30). Objectives: stored dU and the 250 gr bolt
    energy. The picks are then re-solved directly (anchor_study.py candidates)."""
    from scipy.interpolate import RectBivariateSpline

    xs = sorted({r["anchor"][0] for r in R})
    ys = sorted({r["anchor"][1] for r in R})

    def spline(f):
        z = np.zeros((len(xs), len(ys)))
        for r in R:
            z[xs.index(r["anchor"][0]), ys.index(r["anchor"][1])] = f(r)
        return RectBivariateSpline(xs, ys, z, kx=3, ky=3)

    X, Y = np.meshgrid(np.arange(xs[0], xs[-1] + 1e-9, 0.5), np.arange(ys[0], ys[-1] + 1e-9, 0.5), indexing="ij")
    ev = {k: spline(f).ev(X.ravel(), Y.ravel()).reshape(X.shape) for k, f in dict(
        dU=lambda r: r["dU_J"], b250=lambda r: r["bolt_J"][250.0], hand=lambda r: r["hand_E40"],
        RS=lambda r: r["hooks_rear_stop_E40"], bTp=lambda r: r["brace_Tp_E30"]).items()}
    names = [k for k in R[0]["caps"] if "Tensioner ear" not in k]
    cap = np.min([spline(lambda r, k=k: r["caps"][k]).ev(X.ravel(), Y.ravel()).reshape(X.shape) for k in names], axis=0)
    out = []
    for h in budgets:
        ok = (ev["hand"] <= h) & (cap >= cap_min) & (ev["RS"] <= 600.0) & (ev["bTp"] >= 10.0)
        for obj in ("dU", "b250"):
            v = np.where(ok, ev[obj], -1.0)
            i = np.unravel_index(int(np.argmax(v)), v.shape)
            out.append(dict(hand_budget_E40=h, objective=obj, anchor=[float(X[i]), float(Y[i])], dU=float(ev["dU"][i]),
                            b250=float(ev["b250"][i]), hand_E40=float(ev["hand"][i]), hooks_rs_E40=float(ev["RS"][i]),
                            cap=float(cap[i])))
    return out


def main():
    R = rows()
    t = [r for r in R if abs(r["anchor"][0] - TODAY[0]) < 1e-3 and abs(r["anchor"][1] - TODAY[1]) < 1e-3][0]
    print("today cap", round(t["cap_system"]), t["cap_governing"], "ear/N", round(t["ear_MPa_per_N"], 4),
          "ear154", round(t["ear_154_MPa"], 1), "th", round(t["cable_brace_deg"], 1))
    print("   x     y    dU   b154  b250  b400 hand40 RS40  cap  governing")
    for r in R:
        print("%7.1f %5.1f %6.3f %5.2f %5.2f %5.2f %6.1f %5.0f %5.0f %s | ear154 %.0f" % (
            *r["anchor"], r["dU_J"], *r["bolt_J"].values(), r["hand_E40"], r["hooks_rear_stop_E40"], r["cap_system"],
            r["cap_governing"], r["ear_154_MPa"]))
    F = frontier(R)
    for f in F:
        print("budget %.1f max %s: anchor (%.1f, %.1f) dU %.3f b250 %.3f hand %.1f RS %.0f cap %.0f" % (
            f["hand_budget_E40"], f["objective"], *f["anchor"], f["dU"], f["b250"], f["hand_E40"], f["hooks_rs_E40"],
            f["cap"]))
    (HERE / "tradeoff.json").write_text(json.dumps(dict(rows=R, frontier=F), indent=1) + "\n", encoding="utf-8",
                                        newline="\n")


if __name__ == "__main__":
    main()
