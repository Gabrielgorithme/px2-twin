"""TENS-ROOT: hand check of the Tensioner wing root (independent of the FE).

Today's root is an S-joggle: a wall of normal thickness t (measured on the CAD export, section at x -208: 1.78 mm at
the neck) running along x over the joggle span L 17.04 mm (x -216.54 .. -199.5), inclined at theta to the horizontal
at the neck. The wing and the knob outboard of the neck are a free body: the cable force F = Ts (dx, dy, 0) acts at
the cable point P (knob centre, z 20.0). At the neck section (centroid G, axes x along the wall's length, n through
its thickness, s along the wall in the (y, z) plane) the resultant is F and M = (P - G) x F:
- plate bending (moment about x):            sigma_b = 6 |M.x| / (L t^2), x Ki (curved-beam inner fibre, R/c)
- in-plane bending of the strip (about n):   sigma_n = 6 |M.n| / (t L^2)  (largest at the joggle's ends)
- axial along s:                              sigma_a = F.s / (L t)
- torsion of the thin strip (about s):        tau = |M.s| / (beta L t^2), beta = (1 - 0.63 t / L) / 3
Surface von Mises at the strip end: sqrt((Ki sigma_b + sigma_n + sigma_a)^2 + 3 tau^2) (all terms taken additive:
an upper-side estimate). The same formulas are applied to the redesigned roots with their own critical ligament.

    python docs/tens_root/hand_check.py   -> docs/tens_root/hand_check.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))

KNOBS = {"a": ([-188.187, 27.677], {"brace": [0.7213, 0.6926], "rear stop": [0.8826, 0.4701]}),
         "b": ([-190.5, 38.5], {"brace": [0.7533, 0.6577], "rear stop": [0.9213, 0.3889]}),
         "c": ([-196.9545, 39.9895], {"brace": [0.7703, 0.6377], "rear stop": [0.9334, 0.3588]})}
Z_CABLE = 20.0


def neck_today(x=-208.0):
    """Neck of the CAD's S at section x: the shortest segment between the S's top and bottom surfaces."""
    from load import world, section
    from shapely.geometry import LineString, Point
    g = section(world("A. Handles-1/Tensioner-1"), x, axis=0)
    g = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
    c = np.asarray(g.exterior.coords)
    top = c[(c[:, 1] > 18.02) & (c[:, 0] > 10.5) & (c[:, 0] < 19.5)]
    bot = c[(c[:, 1] < 17.89) & (c[:, 0] > 11.5) & (c[:, 0] < 21) & (c[:, 1] > 12.85)]
    B = LineString(bot[np.argsort(bot[:, 0])])
    best = min(((B.distance(Point(p)), p) for p in top), key=lambda q: q[0])
    t, p = best
    q = np.asarray(B.interpolate(B.project(Point(p))).coords[0])
    return dict(t=float(t), top=p.tolist(), bottom=q.tolist(), G=((p + q) / 2).tolist(),
                theta_deg=90.0 - float(math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))))


def strip(L, t, G_yz, theta_deg, x_mid, knob, d, Ki=1.0):
    """Stresses per kN for a strip section (length L along x, thickness t), wall at theta below horizontal (going
    outboard), centroid (x_mid, G_yz)."""
    th = math.radians(theta_deg)
    s = np.array([0.0, math.cos(th), -math.sin(th)])
    n = np.array([0.0, math.sin(th), math.cos(th)])
    ex = np.array([1.0, 0.0, 0.0])
    F = 1000.0 * np.array([d[0], d[1], 0.0]) / math.hypot(*d)
    r = np.array([knob[0] - x_mid, knob[1] - G_yz[0], Z_CABLE - G_yz[1]])
    M = np.cross(r, F)
    beta = (1 - 0.63 * t / L) / 3
    sb = 6 * abs(M @ ex) / (L * t * t)
    sn = 6 * abs(M @ n) / (t * L * L)
    sa = (F @ s) / (L * t)
    tau = abs(M @ s) / (beta * L * t * t)
    vm = math.sqrt((Ki * sb + sn + sa) ** 2 + 3 * tau ** 2)
    return dict(M_Nmm=[round(float(v), 1) for v in M], plate_bending=round(sb, 1), in_plane=round(sn, 1),
                axial=round(sa, 1), torsion=round(tau, 1), Ki=Ki, vm=round(vm, 1))


def main():
    out = {"today neck": {}}
    necks = {x: neck_today(x) for x in (-215.5, -208.0, -201.0)}
    for x, nk in necks.items():
        out["today neck"][str(x)] = {k: (round(v, 3) if isinstance(v, float) else [round(u, 3) for u in v]) for k, v in nk.items()}
    nk = necks[-208.0]
    print("neck at x -208:", out["today neck"]["-208.0"])
    # radius of the wall's centre line at the neck: the S's top surface there is the concave fillet that meets the
    # wing top (z 18.0) at y 18.5; fitted below from the CAD section (R_top), centre-line radius R_top + t/2
    from load import world, section
    g = section(world("A. Handles-1/Tensioner-1"), -208.0, axis=0)
    g = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
    c = np.asarray(g.exterior.coords)
    sel = c[(c[:, 1] > 18.05) & (c[:, 1] < 19.4) & (c[:, 0] > 14.8) & (c[:, 0] < 18.4)]
    A = np.column_stack([2 * sel[:, 0], 2 * sel[:, 1], np.ones(len(sel))])
    sol, *_ = np.linalg.lstsq(A, (sel ** 2).sum(1), rcond=None)
    yc, zc = sol[0], sol[1]
    R_top = math.sqrt(sol[2] + yc ** 2 + zc ** 2)
    out["S top concave fillet fit"] = dict(centre=[round(yc, 3), round(zc, 3)], R=round(R_top, 3), n_pts=int(len(sel)))
    Rc = R_top + nk["t"] / 2
    cc = nk["t"] / 2
    e = Rc - 2 * cc / math.log((Rc + cc) / (Rc - cc))
    Ki = (cc - e) / (e * (Rc - cc)) * (Rc - cc) * cc / (cc * cc / 3) / Rc * Rc / Rc if False else \
        ((cc - e) / (3 * e * (Rc - cc))) * (cc / (cc ** 2 / 3)) * cc
    # Winkler: sigma_i = M (c - e) / (A e (R - c)); straight beam: M c / I = 3 M / (2 c^2 * width)... ratio below
    Ki = ((cc - e) / (2 * cc * e * (Rc - cc))) / (3 / (2 * cc ** 2))
    out["curved beam"] = dict(R_centre_line=round(Rc, 3), c=round(cc, 3), e=round(e, 4), Ki=round(Ki, 3))
    print("concave top fillet R", round(R_top, 2), "Ki", round(Ki, 3))
    L = 17.04
    x_mid = (-216.54 + -199.5) / 2
    rows = {}
    for k, (knob, dirs) in KNOBS.items():
        for dn, d in dirs.items():
            rows[f"{k} {dn}"] = strip(L, nk["t"], nk["G"], nk["theta_deg"], x_mid, knob, d, Ki)
            print(k, dn, rows[f"{k} {dn}"])
    out["today root, per kN"] = rows
    out["solid root O3, per kN"] = solid_root()
    out["solid root O3w, per kN"] = solid_root(y1=21.0)
    for k2 in ("O3", "O3w"):
        print(k2, {k: (v["A"]["vm_with_Kt"], v["B"]["vm_with_Kt"]) for k, v in out[f"solid root {k2}, per kN"].items()
                   if k != "geometry"}, out[f"solid root {k2}, per kN"]["geometry"])
    (HERE / "hand_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


# ------------------------------------------------------------------------------------------ the solid root (O3)
def solid_root(y0=13.9, y1=19.5, x_front_in=-201.0, x_front=-199.5, r_in=1.6, r_plan=1.5):
    """Hand check of the 2.5D solid root (geom.root_block), per kN, at its two thin sections:
    A. the cut y = y0 just inboard of the lower block (only the central plate, z 17.9..23, carries: t 5.1), length from
       the rear line (70.654 deg through (-216.54, 17.03)) to x_front_in. Peterson stepped flat bar, assumed: plate
       bending x Kt(r_in / t, D/d 2.0), in-plane bending x Kt(r_plan / L, D/d large) at the rear plan corner; both
       applied at once (upper side: they peak at different points).
    B. the cut y = y1 where the wing plate (z 12.9..18.0, t 5.1) leaves the block, length = the force-line outline's
       chord at y1; the step up to the block (r_out on the wing top) x Kt bending of a shoulder."""
    import math
    from shapely.geometry import LineString
    sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
    import wing_geom as W
    k = 1 / math.tan(math.radians(70.654))
    rear = lambda y: -216.54 + (y - 17.03) * k
    out = {}
    LA = x_front_in - rear(y0)
    outline = W.new_outline()[0]
    ch = outline.intersection(LineString([(-260, y1), (-150, y1)]))
    xb0, _, xb1, _ = ch.bounds
    LB = xb1 - xb0
    # Kt, Peterson stepped flat bar in bending (charts 3.10/3.11), read at the listed r/d and D/d (assumed)
    def kt_step(r_d, D_d):
        # fit to Peterson's D/d 2 curve: Kt ~ 1 + 0.36 (r/d)^-0.47 capped; D/d >= 2 taken as 2 (upper side)
        return min(1 + 0.36 * r_d ** -0.47, 3.5)
    kA_b = kt_step(r_in / 5.1, 2.0)
    kA_n = kt_step(r_plan / LA, 2.0)
    kB = kt_step(1.5 / 5.1, 2.0)
    out["geometry"] = dict(L_A=round(LA, 2), L_B=round(LB, 2), x_B=[round(xb0, 2), round(xb1, 2)],
                           Kt_A_plate=round(kA_b, 2), Kt_A_inplane=round(kA_n, 2), Kt_B=round(kB, 2))
    for kk, (knob, dirs) in KNOBS.items():
        if kk == "a":
            continue
        for dn, d in dirs.items():
            a = strip(LA, 5.1, [y0, 20.45], 0.0, (rear(y0) + x_front_in) / 2, knob, d, 1.0)
            vmA = math.sqrt((kA_b * a["plate_bending"] + kA_n * a["in_plane"] + a["axial"]) ** 2 + 3 * a["torsion"] ** 2)
            b = strip(LB, 5.1, [y1, 15.45], 0.0, (xb0 + xb1) / 2, knob, d, 1.0)
            vmB = math.sqrt((kB * (b["plate_bending"] + b["in_plane"]) + b["axial"]) ** 2 + 3 * (kB * b["torsion"]) ** 2)
            out[f"{kk} {dn}"] = dict(A=dict(a, vm_with_Kt=round(vmA, 1)), B=dict(b, vm_with_Kt=round(vmB, 1)))
    return out


# ------------------------------------------------------------------------------------------ the solid root N4 (OCC)
def solid_root_n4(prm=None):
    """Hand check of the redesigned solid root (geom_occ, defaults = N4), per kN, at its three governing places:
    A. the cut y = 12.5 through the top block (z 17.9..23, t 5.1, the plate's own plane; the cable at z 20.0 is 0.45
       below its mid-plane, so A is loaded in plane): in-plane bending x Kt at the rear plan corner (r_rear) and the
       front plan corner (r_front), Peterson stepped flat bar in bending, fit kt_step (upper side, as solid_root);
    B. the cut y = y1 where the wing (z 12.9..18.0, t 5.1) leaves the block: plate bending (cable 4.55 above the wing
       mid-plane) + in-plane bending + torsion, x Kt of the r_out shoulder;
    C. the full-depth block y0..y1 (z 12.9..23, t 10.1) between them: bending of the 10.1 deep section (no Kt)."""
    import math
    from shapely.geometry import LineString
    sys.path.insert(0, str(HERE))
    import geom_occ as O
    pl, p = O.plans(prm)
    up, lo = pl["upper"], pl["lower"]

    def chord(poly, y, x0=-223.0, x1=-190.0):
        ix = poly.intersection(LineString([(x0, y), (x1, y)]))
        g = max(getattr(ix, "geoms", [ix]), key=lambda q: q.length)
        return g.bounds[0], g.bounds[2]

    def kt_step(r_d):
        return min(1 + 0.36 * r_d ** -0.47, 3.5)
    out = {}
    ya = 12.5
    xa0, xa1 = chord(up, ya)
    LA = xa1 - xa0
    yb = p["y1"] + 0.01
    xb0, xb1 = chord(lo, yb, -219.0, -190.0)
    LB = xb1 - xb0
    yc = 0.5 * (p["y0"] + p["y1"])
    xc0, xc1 = chord(lo, yc, -219.0, -190.0)
    LC = xc1 - xc0
    kA_rear, kA_front = kt_step(p["r_rear"] / LA), kt_step(p["r_front"] / LA)
    kB = kt_step(p["r_out"] / 5.1)
    out["geometry"] = dict(A=dict(y=ya, x=[round(xa0, 2), round(xa1, 2)], L=round(LA, 2), t=5.1,
                                  Kt_rear=round(kA_rear, 2), Kt_front=round(kA_front, 2)),
                           B=dict(y=round(yb, 2), x=[round(xb0, 2), round(xb1, 2)], L=round(LB, 2), t=5.1,
                                  Kt=round(kB, 2)),
                           C=dict(y=yc, x=[round(xc0, 2), round(xc1, 2)], L=round(LC, 2), t=10.1))
    for kk, (knob, dirs) in KNOBS.items():
        if kk == "a":
            continue
        for dn, d in dirs.items():
            a = strip(LA, 5.1, [ya, 20.45], 0.0, (xa0 + xa1) / 2, knob, d, 1.0)
            vA = math.sqrt((max(kA_rear, kA_front) * a["in_plane"] + a["plate_bending"] + a["axial"]) ** 2
                           + 3 * a["torsion"] ** 2)
            b = strip(LB, 5.1, [yb, 15.45], 0.0, (xb0 + xb1) / 2, knob, d, 1.0)
            vB = math.sqrt((kB * (b["plate_bending"] + b["in_plane"]) + b["axial"]) ** 2 + 3 * (kB * b["torsion"]) ** 2)
            c = strip(LC, 10.1, [yc, 17.95], 0.0, (xc0 + xc1) / 2, knob, d, 1.0)
            out[f"{kk} {dn}"] = dict(A=dict(a, vm_with_Kt=round(vA, 1)), B=dict(b, vm_with_Kt=round(vB, 1)),
                                     C=dict(c, vm_with_Kt=c["vm"]))
    return out


def main_n4():
    d = json.loads((HERE / "hand_check.json").read_text(encoding="utf-8"))
    d["solid root N4, per kN"] = solid_root_n4()
    (HERE / "hand_check.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    r = d["solid root N4, per kN"]
    print(r["geometry"])
    for k, v in r.items():
        if k != "geometry":
            print(k, {s: (v[s]["vm_with_Kt"], v[s]["in_plane"], v[s]["plate_bending"], v[s]["torsion"]) for s in "ABC"})


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "n4":
        main_n4()
    else:
        main()
