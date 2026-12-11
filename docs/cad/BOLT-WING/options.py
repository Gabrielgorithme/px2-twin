"""BOLT-WING: vane options on the BAL-08 bolts: mass, CoM, launch speed (twin energy model), static stability.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/BOLT-WING/options.py

Frame: bolt-local xi along the axis from the tang's rear face (forward +), mm, g. Writes options.txt / options.json.

Provenance
- Bolts: bolts_v1.json (BAL-08, assumed), mass and CoM from px2_twin.sims.bolt.design.Bolt.
- Vane geometry, materials, densities, glue: assumed (this study's design values; densities handbook class values).
- Launch speed: simulated, the twin's own shot_energy rows of build p2_sized (EA and zeta of that run),
  interpolated (PCHIP in log mass) between its bolt rows; cross-check: launch() on the rebuilt path (dv direct).
- Stability: assumed hand calculation, Barrowman's method (J. Barrowman, "The practical calculation of the aerodynamic
  characteristics of slender finned vehicles", 1967; NAR TIR-33): nose cone C_Na 2 at 2/3 of its length, fins with the
  Barrowman fin term and the body interference factor 1 + r/(s + r); fins at angle phi count cos^2(phi) in the yaw
  plane and sin^2(phi) in the pitch plane. Pessimistic case adds slender-body crossflow lift (Galejs, K 1.5) at
  alpha 5 deg, acting at the planform centroid. Criterion assumed: margin >= 2 calibres and >= 10 % of the length
  (slender-body rocketry rule of thumb).
- String: simulated (draw_force of the same build): the string centreline leaving the nock wrap (centre 1.25 ahead of
  the rear face, radius 1.25 + 1.5) for each cam tangent point of the stroke, brace to full draw.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from scipy.interpolate import PchipInterpolator

from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.twin.build import _v, build_design, cam_mass_overrides, load_definition, run_build
from px2_twin.sims.bolt.design import GRAIN_G, bolts_from, load_designs
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import ShotPath, launch
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass

HERE = Path(__file__).resolve().parent
BUILD = "p2_sized"  # the twin's default build (px2_twin/twin/defaults.py)
XI_V = 29.0  # vane trailing edge from the tang rear face: x_B -152.635, 2.17 ahead of the BoltHoldArm front (-154.80)
R = 2.5
GLUE_G = 0.02  # CA per vane, assumed


@dataclass
class Option:
    key: str
    label: str
    phis: tuple  # vane angles from straight up, deg
    c_r: float  # root chord
    c_t: float  # tip chord (trailing edges in line, leading edge swept)
    s: float  # height above the shaft surface
    t: float  # mean thickness
    rho: float  # g/cm3
    base_g: float  # saddle / base strip per bolt (all vanes)
    make: str

    def vane_area(self):
        return 0.5 * (self.c_r + self.c_t) * self.s

    def mass_g(self):
        return len(self.phis) * (self.vane_area() * self.t * self.rho * 1e-3 + GLUE_G) + self.base_g

    def xi_centroid(self):
        # trapezoid with the trailing edge straight (xi_v) : centroid of the area from the trailing edge
        cr, ct, h = self.c_r, self.c_t, self.s
        # area split: rectangle ct x h and triangle (cr - ct) x h at the root, behind the leading edge
        a1, x1 = ct * h, ct / 2
        a2, x2 = 0.5 * (cr - ct) * h, ct + (cr - ct) / 3
        return XI_V + (a1 * x1 + a2 * x2) / (a1 + a2)


def saddle_g(L, t=0.6, rho=1.24):
    """printed half-shell over phi -90..+90 on the shaft: inner R 2.55, thickness t, length L."""
    ri, ro = 2.55, 2.55 + t
    return 0.5 * math.pi * (ro ** 2 - ri ** 2) * L * rho * 1e-3


OPTIONS = [
    Option("A", "Trident, printed: 3 vanes at 0 / +60 / -60 deg on a printed half-shell (PLA, PX2 Materials card 1.24)",
           (0, 60, -60), 36.0, 12.0, 8.0, 0.8, 1.24, saddle_g(36.0),
           "FDM print on its back (vanes up), 0.4 nozzle, 2 perimeters; slide-fit on the shaft, CA glue"),
    Option("B", "Trident, bought: 3 cut-down 1.5 in. moulded vanes at 0 / +60 / -60 deg, glued in a printed jig",
           (0, 60, -60), 38.0, 12.0, 8.0, 0.6, 1.20, 0.0,
           "buy 1.5 in. low-profile vanes, trim height to 8 with scissors on a printed template, CA in a printed 3-slot jig"),
    Option("C", "V pair, film: 2 PET film vanes at +45 / -45 deg on a folded 3 mm base tab", (45, -45),
           45.0, 18.0, 10.0, 0.25, 1.39, 2 * 45.0 * 3.0 * 0.25 * 1.39e-3,
           "cut 0.25 PET film (overhead-sheet class) on a printed template, fold a 3 mm tab, CA in a printed 2-slot jig"),
]
REJECTED = ("D", "Classic 3 at 120 deg with a cock vane down (180 / +60 / -60)")


def barrowman(b, opt: Option | None, alpha_body_deg: float | None):
    """CP and CG from the tip (mm), and the margin, for the weaker of the two planes."""
    L, d, Ln = b.length, b.od, b.lc
    out = {}
    # CG with vanes (xi from rear -> from tip)
    m_b, xi_b = b.mass_g(), b.com_from_rear()
    if opt:
        m_v, xi_v = opt.mass_g(), opt.xi_centroid()
    else:
        m_v, xi_v = 0.0, 0.0
    cg_tip = L - (m_b * xi_b + m_v * xi_v) / (m_b + m_v)
    terms = [(2.0, (2.0 / 3.0) * Ln)]  # nose cone
    if opt:
        cr, ct, s = opt.c_r, opt.c_t, opt.s
        xt = cr - ct  # tip leading edge aft of the root leading edge (trailing edges in line)
        lm = math.hypot(s, xt + ct / 2 - cr / 2)
        k = 1 + R / (s + R)
        units = {"yaw": sum(math.cos(math.radians(p)) ** 2 for p in opt.phis),
                 "pitch": sum(math.sin(math.radians(p)) ** 2 for p in opt.phis)}
        u = min(units.values())
        cna_f = k * 8.0 * u * (s / d) ** 2 / (1 + math.sqrt(1 + (2 * lm / (cr + ct)) ** 2))
        x_le = L - (XI_V + cr)
        xf = x_le + xt * (cr + 2 * ct) / (3 * (cr + ct)) + (cr + ct - cr * ct / (cr + ct)) / 6
        terms.append((cna_f, xf))
        out.update(units=units, cna_fins=cna_f, xf_tip=xf)
    if alpha_body_deg:
        a_plan = d * (L - Ln)
        cna_b = 1.5 * a_plan / (math.pi * d * d / 4) * math.radians(alpha_body_deg)
        terms.append((cna_b, Ln + (L - Ln) / 2))
        out["cna_body"] = cna_b
    cna = sum(t[0] for t in terms)
    cp = sum(t[0] * t[1] for t in terms) / cna
    out.update(cg_tip=cg_tip, cp_tip=cp, margin_mm=cp - cg_tip, margin_cal=(cp - cg_tip) / d,
               margin_pct_L=100 * (cp - cg_tip) / L, foc_pct=100 * ((L - cg_tip) - L / 2) / L)
    return out


def string_reach(df, x_l):
    """Largest xi (from the rear face) the string centreline reaches at |y| <= y_q, over the stroke, and its z."""
    rows = []
    for p in df.points:
        xs = p.string_x_B  # string centre at the nock
        xr = xs + 1.5  # rear face
        T = np.array(p.primary_tangent_xy, float) - np.array([xr, 0.0])  # tangent point, bolt-local (xi, y)
        c = np.array([1.25, 0.0])
        rho = 2.75
        v = T - c
        dd = np.linalg.norm(v)
        ang = math.atan2(v[1], v[0]) - math.acos(rho / dd) * (1 if v[1] < 0 else -1)
        tp = c + rho * np.array([math.cos(ang), math.sin(ang)])
        # make sure the tangent point is on the side of T
        if tp[1] * T[1] < 0:
            ang = math.atan2(v[1], v[0]) + math.acos(rho / dd) * (1 if v[1] < 0 else -1)
            tp = c + rho * np.array([math.cos(ang), math.sin(ang)])
        rows.append((xs, tp, T))
    out = {}
    for yq in (3.0, 6.0, 10.0, 12.5):
        best = -1e9
        for xs, tp, T in rows:
            yy = abs(T[1])
            if yq <= abs(tp[1]):
                xi = 1.25 + math.sqrt(max(2.75 ** 2 - yq ** 2, 0))
            else:
                xi = tp[0] + (yq - abs(tp[1])) * (T[0] - tp[0]) / (yy - abs(tp[1]))
            best = max(best, xi)
        out[yq] = best
    ang = [math.degrees(math.atan2(T[0] - tp[0], abs(T[1]) - abs(tp[1]))) for _, tp, T in rows]
    return out, (min(ang), max(ang)), (min(r[0] for r in rows), max(r[0] for r in rows))


def string_vane_gap(df, o: Option, z_string=-0.11, r_cord=1.5):
    """Smallest 3D gap (mm) between a vane's surface and the string over the stroke. String centreline: the nock wrap
    then the straight line to the cam tangent point, at z_string (bolt-local; BAL-08: 0.11-0.57 below the axis, the
    high end taken). Vane: its mid-plane sampled, the half thickness and the cord radius taken off."""
    pts = []
    for ph in o.phis:
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        for r in np.linspace(R, R + o.s, 12):
            frac = (r - R) / o.s
            chord = o.c_r + (o.c_t - o.c_r) * frac
            for xi in np.linspace(XI_V, XI_V + chord, 15):
                pts.append((xi, r * sn, r * c))
    P = np.array(pts)
    best = np.inf
    for p in df.points:
        xr = p.string_x_B + 1.5
        T = np.array(p.primary_tangent_xy, float) - np.array([xr, 0.0])
        for side in (1, -1):
            Ts = np.array([T[0], side * abs(T[1])])
            c0 = np.array([1.25, 0.0])
            seg = np.array([c0 + np.array([-2.75 * math.cos(a), side * 2.75 * math.sin(a)]) for a in np.linspace(0, math.pi / 2, 10)]
                           + [c0 + (Ts - c0) * t for t in np.linspace(0, 1, 400)])
            S = np.c_[seg, np.full(len(seg), z_string)]
            d = np.sqrt(((P[:, None, :] - S[None, :, :]) ** 2).sum(-1)).min()
            best = min(best, d)
    return best - r_cord - o.t / 2


def main():
    global XI_V
    defn = load_definition(BUILD)
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    tw = run_build(BUILD)
    se = tw.sims["shot_energy"]
    df = DrawForceOutput.model_validate(tw.sims["draw_force"])
    mm = load_mass_model(design, cad, overrides=cam_mass_overrides(defn, design, cad))
    vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    path = ShotPath(df, vm)
    x_l, src = se["latched_string_x_B"], se["latched_source"]
    s_l = se["s_release_mm"]
    fld = ElasticFields(path)
    tw_m = np.array([r["bolt_g"] for r in se["rows"]])
    tw_v = np.array([r["v_mps"] for r in se["rows"]])
    v_twin = PchipInterpolator(np.log(tw_m), tw_v)

    def speed(m):
        """the twin's own rows (p2_sized shot_energy), PCHIP in log mass; and the direct launch() on the rebuilt path"""
        return float(v_twin(math.log(m))), launch(path, m, s_l, se["ea_N"], se["zeta"], fields=fld)

    bolts = bolts_from(load_designs())
    reach, ang, xs_rng = string_reach(df, x_l)

    L = [f"BOLT-WING options, twin build {BUILD}; latched x {x_l:.3f} ({src}); E_shot {path.energy_above_brace(s_l):.3f} J; "
         f"EA {se['ea_N'] / 1e3:.0f} kN, zeta {se['zeta']}. Vane trailing edge xi {XI_V} (x_B {-181.635 + XI_V:.3f}).", ""]
    L.append("## String reach at the vane station (simulated, draw_force string path, brace to full draw)")
    L.append(f"  string centre x at the nock over the stroke {xs_rng[0]:.2f} .. {xs_rng[1]:.2f}; string half leaves the nock "
             f"swept {ang[0]:.1f} .. {ang[1]:.1f} deg forward of the y axis")
    for yq, xi in reach.items():
        L.append(f"  |y| {yq:5.1f}: string centreline reaches xi {xi:7.2f} at most -> gap to the vane trailing edge "
                 f"{XI_V - xi - 1.5:6.2f} (cord radius 1.5 taken off)")
    L.append("")
    L.append("## Options (vane geometry and mass assumed)")
    res = {"build": BUILD, "x_latched": x_l, "string_reach": reach, "string_angle_deg": ang, "options": {}}
    for o in OPTIONS:
        L.append(f"  {o.key}: {o.label}")
        L.append(f"     vanes {len(o.phis)} at {o.phis} deg, root chord {o.c_r}, tip chord {o.c_t}, height {o.s}, "
                 f"thickness {o.t}, rho {o.rho}; area {o.vane_area():.0f} mm2 each; base {o.base_g:.3f} g; "
                 f"total {o.mass_g():.3f} g ({o.mass_g() / GRAIN_G:.1f} gr); tip radius {R + o.s:.1f}; xi {XI_V}..{XI_V + o.c_r}")
        L.append(f"     make: {o.make}")
        g = string_vane_gap(df, o)
        L.append(f"     smallest gap vane surface to string over the stroke (simulated path, string centre 0.11 below the axis): {g:.2f}")
    L.append("")
    L.append("## Per bolt: mass, launch speed (simulated), stability (assumed Barrowman)")
    hdr = ("  bolt  option  mass g   gr     v m/s   dv m/s  dv %  dv direct  KE J | CG from tip  CP from tip  margin cal  % L  "
           "FOC %  | with body lift a 5 deg: margin cal  % L")
    L.append(hdr)
    for b in bolts:
        vb, db = speed(b.mass_g())
        for o in [None, *OPTIONS]:
            m = b.mass_g() + (o.mass_g() if o else 0.0)
            v, d = speed(m)
            dvd = d["v_mps"] - db["v_mps"]
            st = barrowman(b, o, None)
            st5 = barrowman(b, o, 5.0)
            key = o.key if o else "-"
            L.append(f"  {b.id}  {key:6s} {m:7.3f} {m / GRAIN_G:6.1f}  {v:7.2f} {v - vb:7.2f} {100 * (v / vb - 1):6.2f} "
                     f"{dvd:7.2f} {0.5 * m * 1e-3 * v * v:7.3f} | "
                     f"{st['cg_tip']:10.1f} {st['cp_tip']:11.1f} {st['margin_cal']:10.2f} {st['margin_pct_L']:5.1f} {st['foc_pct']:6.2f} | "
                     f"{st5['margin_cal']:10.2f} {st5['margin_pct_L']:5.1f}")
            res["options"].setdefault(key, {})[b.id] = {"mass_g": m, "v_mps": v, "dv_mps": v - vb, "dv_direct_mps": dvd,
                                                         "method": d["method"], "stab": st, "stab_body5": st5}
    L.append("")
    L.append("## Complete bolt held at its target mass: rod shortened by the vane mass (length_for_mass), option A")
    from dataclasses import replace as _rep
    from px2_twin.sims.bolt.design import length_for_mass
    for b in bolts:
        L2 = length_for_mass(b, b.mass_g() - OPTIONS[0].mass_g())
        b2 = _rep(b, length=L2)
        st, st5 = barrowman(b2, OPTIONS[0], None), barrowman(b2, OPTIONS[0], 5.0)
        m = b2.mass_g() + OPTIONS[0].mass_g()
        L.append(f"  {b.id}: length {b.length:.1f} -> {L2:.1f} ({L2 - b.length:+.1f}), complete {m:.3f} g ({m / GRAIN_G:.1f} gr), "
                 f"v {speed(m)[0]:.2f} m/s (the twin's row), margin {st['margin_cal']:.2f} cal / {st['margin_pct_L']:.1f} % L, "
                 f"with body lift {st5['margin_cal']:.2f} cal / {st5['margin_pct_L']:.1f} % L")
        res.setdefault("target_mass", {})[b.id] = {"length_mm": L2, "mass_g": m, "stab": st, "stab_body5": st5}
    L.append("")
    L.append("## Sensitivity (B250, option A): one input at a time over its real spread")
    b = [x for x in bolts if x.id == "B250"][0]
    a0 = OPTIONS[0]
    ref = barrowman(b, a0, None)["margin_cal"]
    v0 = speed(b.mass_g() + a0.mass_g())[0]
    for lab, kw in (("height 8 -> 6", {"s": 6.0}), ("height 8 -> 10", {"s": 10.0}), ("root chord 36 -> 28", {"c_r": 28.0}),
                    ("thickness 0.8 -> 1.2", {"t": 1.2}), ("vane station xi 29 -> 40", None)):
        if kw is None:
            old = XI_V
            XI_V = 40.0
            st = barrowman(b, a0, None)
            XI_V = old
            mv = a0.mass_g()
        else:
            o2 = Option(**{**a0.__dict__, **kw})
            st = barrowman(b, o2, None)
            mv = o2.mass_g()
        v = speed(b.mass_g() + mv)[0]
        L.append(f"  {lab:26s} margin {st['margin_cal']:6.2f} cal ({100 * (st['margin_cal'] / ref - 1):+6.1f} %), "
                 f"v {v:6.2f} m/s ({100 * (v / v0 - 1):+5.2f} %)")
    for ea in (150e3, 600e3):
        v = launch(path, b.mass_g() + a0.mass_g(), s_l, ea_n=ea, zeta=se["zeta"], fields=fld)["v_mps"]
        vb = launch(path, b.mass_g(), s_l, ea_n=ea, zeta=se["zeta"], fields=fld)["v_mps"]
        L.append(f"  string EA {ea / 1e3:.0f} kN: B250 bare {vb:.2f}, with A {v:.2f} m/s (dv {v - vb:+.2f})")
    (HERE / "options.txt").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    (HERE / "options.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
