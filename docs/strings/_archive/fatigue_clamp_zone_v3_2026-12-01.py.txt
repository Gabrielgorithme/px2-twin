"""STR-05: what the CAD has at the limb root (the zone where the twin puts its clamp point).

Run from the repository root:  python docs/strings/fatigue_clamp_zone.py [--png out.png]

Reads the CAD-01 export pack (data/cad_exports/2026-11-30_v1: meshes + transforms, Load pose) and
reports, in the frame of the straight part of the lower left limb, which parts face which limb face.
Everything printed is nominal CAD geometry read from the display tessellation (not measured, not
simulated). Mesh accuracy is that of the export (chordal error on curved faces, a few 0.01 mm).

Frame: origin = the twin's clamp point B(-286.43, 72.74); s along the straight limb toward the tip;
n normal to the limb in the xy plane; z = B z. The limb's faces are n = +t/2 and n = -t/2.
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[2] / "data" / "cad_exports" / "2026-11-30_v1"
CLAMP_B = np.array([-286.43, 72.74])       # twin clamp point (HANDOFF section 3.1)
LIMB = "A. Riser-1/25mm Limb-2"            # lower left limb, z -8.2..16.8
PARTS = ["RearLimbHolder-1", "LimbCushion-2", "FrontLimbHolder-1", "BottomCylLimbRetainer-1",
         "TopCylLimbRetainer-2", "M3x6-2", "M5x50-1"]
Z_SLICE = 4.3                              # mid-width of that limb


def stl(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)
    return a["v"].astype(float)


def load(comps, name):
    c = comps[name]
    r = np.array(c["Load"]["R_rowvec"]).reshape(3, 3)
    return stl(EXP / c["mesh"]) @ r + np.array(c["Load"]["T_mm"])


def zslice(tri, z):
    segs = []
    for t in tri:
        zz = t[:, 2] - z
        if zz.min() > 0 or zz.max() < 0:
            continue
        pts = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            za, zb = a[2] - z, b[2] - z
            if (za < 0) != (zb < 0):
                pts.append(a[:2] + za / (za - zb) * (b[:2] - a[:2]))
        if len(pts) == 2:
            segs.append(pts)
    return np.array(segs)


def main():
    t = json.load(open(EXP / "transforms.json"))
    comps = t.get("components", t)
    mats = json.load(open(EXP / "mass_properties.json"))["components"]

    limb = load(comps, LIMB)
    p = limb.reshape(-1, 3)
    d0 = np.array([math.cos(math.radians(15)), math.sin(math.radians(15))])
    n0 = np.array([-d0[1], d0[0]])
    r = p[:, :2] - CLAMP_B
    face = p[(r @ d0 < 0.5) & (r @ n0 > 0)][:, :2]          # one face of the straight part
    vt = np.linalg.svd(face - face.mean(0))[2]
    d = vt[0] * np.sign(vt[0] @ d0)
    nrm = np.array([-d[1], d[0]])

    def loc(v):
        q = np.asarray(v, dtype=float)
        sh = q.shape
        q = q.reshape(-1, sh[-1])
        rr = q[:, :2] - CLAMP_B
        out = np.c_[rr @ d, rr @ nrm, q[:, 2]] if sh[-1] == 3 else np.c_[rr @ d, rr @ nrm]
        return out.reshape(sh)

    L = loc(limb).reshape(-1, 3)
    st = L[L[:, 0] < 0.5]
    top, bot = st[:, 1].max(), st[:, 1].min()
    print("All values: nominal CAD geometry, Load pose, read from the export meshes. mm.")
    print(f"Limb straight part: axis {math.degrees(math.atan2(d[1], d[0])):.2f} deg in B (twin: 15), s {st[:, 0].min():.2f} to {st[:, 0].max():.2f}, "
          f"faces n = {bot:+.2f} and {top:+.2f} (thickness {top - bot:.2f}), z {L[:, 2].min():.2f} to {L[:, 2].max():.2f}")
    print(f"  CAD material of the limb: {mats[LIMB]['material']} (an assignment in the CAD, not an identification of the strips)")
    print("  The CAD limb is drawn curving from s = 0. Its mid-plane, n at given s:")
    for sq in (0.0, 10.0, 20.6, 30.0, 60.0):
        w = L[np.abs(L[:, 0] - sq) < 2.5]
        print(f"    s = {sq:5.1f}: n = {(w[:, 1].min() + w[:, 1].max()) / 2:+.2f}")
    print("  -> the limb bends toward -n: the -n face is concave (compression), the +n face is convex (tension).\n")

    print(f"Parts in the slice z = {Z_SLICE} (mid-width of the limb). 'gap' is measured to the STRAIGHT limb face; negative = nominal overlap.")
    slices = {}
    for name in PARTS:
        tri = load(comps, "A. Riser-1/" + name)
        q = loc(tri).reshape(-1, 3)
        sg = zslice(tri, Z_SLICE)
        slices[name] = loc(sg) if len(sg) else sg
        zz = q[:, 2]
        print(f"  {name:24s} {mats['A. Riser-1/' + name]['material']:14s} whole part s {q[:, 0].min():6.2f} to {q[:, 0].max():6.2f}, "
              f"n {q[:, 1].min():6.2f} to {q[:, 1].max():6.2f}, z {zz.min():6.2f} to {zz.max():6.2f}")
        if not len(sg):
            print("      not cut by this slice")
            continue
        pts = slices[name].reshape(-1, 2)
        for lab, f, sgn in (("+n (tension) face", top, 1.0), ("-n (compression) face", bot, -1.0)):
            gap = sgn * (pts[:, 1] - f)
            k = (gap > -1.5) & (gap < 1.0) & (sgn * pts[:, 1] > 0)
            if k.sum() < 2:
                continue
            w, g = pts[k], gap[k]
            o = np.argsort(w[:, 0])
            w, g = w[o], g[o]
            c = g < 0.05
            if not c.any():
                print(f"      nearest to the limb {lab}: gap {g.min():+.2f} at s {w[int(np.argmin(g)), 0]:.2f} (no nominal contact)")
                continue
            land = c & (g < g.min() + 0.15)
            print(f"      on the limb {lab}: nominal contact s {w[c, 0].min():.2f} to {w[c, 0].max():.2f}, deepest overlap {-g.min():.2f}, "
                  f"land (within 0.15 of the deepest) s {w[land, 0].min():.2f} to {w[land, 0].max():.2f}")
    print()
    cu = slices["LimbCushion-2"].reshape(-1, 2)
    sc = loc(load(comps, "A. Riser-1/M3x6-2")).reshape(-1, 3)
    print(f"Steel screw M3x6-2 (holds the cushion): s {sc[:, 0].min():.2f} to {sc[:, 0].max():.2f}, z {sc[:, 2].min():.2f} to {sc[:, 2].max():.2f}, "
          f"nearest point to the limb n = {sc[:, 1].min():.2f}, that is {sc[:, 1].min() - top:.2f} mm from the straight limb's +n face.")
    inhole = cu[(cu[:, 0] > sc[:, 0].min() + 0.3) & (cu[:, 0] < sc[:, 0].max() - 0.3) & (cu[:, 1] < sc[:, 1].min() - 0.05)]
    print("  cushion material between that screw and the limb in this slice: "
          + ("none (the hole is open to the limb face)" if len(inhole) == 0 else "present"))
    re_ = slices["BottomCylLimbRetainer-1"].reshape(-1, 2)
    flat = re_[(re_[:, 1] > bot - 0.2)]
    cf = cu[cu[:, 1] < top + 0.1]
    print(f"Nominal squeeze: retainer flat at n = {flat[:, 1].max():+.2f}, cushion face at n = {cf[:, 1].min():+.2f}: "
          f"opening {cf[:, 1].min() - flat[:, 1].max():.2f} mm for a {top - bot:.2f} mm limb.")

    if "--png" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(13, 4.6))
        col = {"RearLimbHolder-1": "tab:green", "LimbCushion-2": "tab:orange", "FrontLimbHolder-1": "tab:blue",
               "BottomCylLimbRetainer-1": "tab:purple", "TopCylLimbRetainer-2": "tab:purple", "M3x6-2": "tab:red", "M5x50-1": "0.5"}
        lab = {"RearLimbHolder-1": "RearLimbHolder (6061)", "LimbCushion-2": "LimbCushion (TPU 95A)", "FrontLimbHolder-1": "FrontLimbHolder (6061)",
               "BottomCylLimbRetainer-1": "CylLimbRetainer (6061)", "M3x6-2": "M3x6 screw (steel)", "M5x50-1": "M5x50 bolt"}
        for a, b in loc(zslice(limb, Z_SLICE)):
            ax.plot([a[0], b[0]], [a[1], b[1]], "k", lw=1.2)
        ax.plot([], [], "k", label="limb as drawn in the CAD (Load pose)")
        for name, sg in slices.items():
            for a, b in sg:
                ax.plot([a[0], b[0]], [a[1], b[1]], color=col[name], lw=1)
            if name in lab:
                ax.plot([], [], color=col[name], label=lab[name])
        ax.axvline(0, color="k", ls=":", lw=0.8)
        ax.text(0.4, -13, "twin clamp point, s = 0", fontsize=8)
        ax.set_aspect("equal")
        ax.set_xlim(-64, 46)
        ax.set_ylim(-15, 14)
        ax.grid(True, lw=0.3)
        ax.set_xlabel("s along the straight limb, mm (tip to the right)")
        ax.set_ylabel("n, mm")
        ax.set_title(f"PX2 limb root, CAD export 2026-11-30_v1, slice at z = {Z_SLICE} (nominal CAD geometry)", fontsize=10)
        ax.legend(fontsize=7, loc="upper right", ncol=2)
        fig.tight_layout()
        out = sys.argv[sys.argv.index("--png") + 1]
        fig.savefig(out, dpi=110)
        print("wrote", out)


if __name__ == "__main__":
    main()
