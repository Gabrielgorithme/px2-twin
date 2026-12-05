"""BOLT-G renders (PNG): today's BoltGuide and BoltSpring next to options S and R with the BoltHold arm.

    python docs/cad/BOLT-G/renders.py     # -> docs/handoffs/BOLT-G/*.png

Today's parts: the CAD export meshes (2026-11-30_v1, Load pose). Options: the BOLT-G profiles
(px2_twin/sims/bolt/guide_g.py) as height-map solids, and the arm outline of hold_arm_check.py. Frame B, mm.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(HERE))
from px2_twin.sims.bolt.design import _part_B, read_guide  # noqa: E402
from px2_twin.sims.bolt.guide_g import HALF_W, ZONE_B_X, profile  # noqa: E402
import hold_arm_check as H  # noqa: E402

EXP = REPO / "data" / "cad_exports" / "2026-11-30_v1"
OUT = REPO / "docs" / "handoffs" / "BOLT-G"
G = read_guide(EXP)
TABS = ((-168.62, -165.57), (-37.20, -34.14))
LIGHT = np.array([0.4, -0.6, 0.7]) / np.linalg.norm([0.4, -0.6, 0.7])


def shade(tris, base):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-12)
    k = 0.35 + 0.65 * np.abs(n @ LIGHT)
    return np.clip(np.array(base)[None, :] * k[:, None], 0, 1)


def solid_from_profile(pf, xs, ys):
    """Triangles of a height-map solid: top z_top(x, y), vertical sides, bottom at floor - 2.61."""
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = np.array([[float(pf.top_z(x, y)) for y in ys] for x in xs])
    tris = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            a, b, c, d = [(X[i, j], Y[i, j], Z[i, j]), (X[i + 1, j], Y[i + 1, j], Z[i + 1, j]),
                          (X[i + 1, j + 1], Y[i + 1, j + 1], Z[i + 1, j + 1]), (X[i, j + 1], Y[i, j + 1], Z[i, j + 1])]
            tris += [(a, b, c), (a, c, d)]
    bot = lambda x: pf.floor(x) - 2.61  # noqa: E731
    for j in (0, len(ys) - 1):  # long sides
        for i in range(len(xs) - 1):
            a, b = (xs[i], ys[j], Z[i, j]), (xs[i + 1], ys[j], Z[i + 1, j])
            c, d = (xs[i + 1], ys[j], bot(xs[i + 1])), (xs[i], ys[j], bot(xs[i]))
            tris += [(a, b, c), (a, c, d)]
    for i in (0, len(xs) - 1):  # ends
        for j in range(len(ys) - 1):
            a, b = (xs[i], ys[j], Z[i, j]), (xs[i], ys[j + 1], Z[i, j + 1])
            c, d = (xs[i], ys[j + 1], bot(xs[i])), (xs[i], ys[j], bot(xs[i]))
            tris += [(a, b, c), (a, c, d)]
    for x0, x1 in TABS:  # tabs, |y| 3.40-3.90, z bottom..23.0
        for s in (-1, 1):
            y0, y1 = s * HALF_W, s * 3.9
            zb = bot(0.5 * (x0 + x1))
            q = [(x0, y1, zb), (x1, y1, zb), (x1, y1, 23.0), (x0, y1, 23.0)]
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            q = [(x0, y0, 23.0), (x1, y0, 23.0), (x1, y1, 23.0), (x0, y1, 23.0)]
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return np.array(tris, float)


def bolt_tris(x0=-181.635, n=24):
    """Ø5 shaft (and the 2.5 x 4 tang) of a bolt seated on the floor line, from the tang rear face x0."""
    th = np.linspace(0, 2 * np.pi, n + 1)
    tris = []
    xs = np.linspace(x0 + 18.0, -10.0, 12)
    for i in range(len(xs) - 1):
        for k in range(n):
            pts = []
            for x in (xs[i], xs[i + 1]):
                zc = G["bottom_z0"] + G["bottom_slope"] * x + 2.5
                pts.append([(x, 2.5 * np.cos(t), zc + 2.5 * np.sin(t)) for t in (th[k], th[k + 1])])
            a, b = pts[0]; c, d = pts[1]
            tris += [(a, b, d), (a, d, c)]
    zc = G["bottom_z0"] + G["bottom_slope"] * x0 + 2.5
    bx = np.array([[x0, -1.25, zc - 2], [x0 + 18, -1.25, zc - 2], [x0 + 18, 1.25, zc - 2], [x0, 1.25, zc - 2]])
    for dz in (0.0, 4.0):
        q = bx + [0, 0, dz]; tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    for yy in (-1.25, 1.25):
        q = np.array([[x0, yy, zc - 2], [x0 + 18, yy, zc - 2], [x0 + 18, yy, zc + 2], [x0, yy, zc + 2]])
        tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return np.array(tris, float)


def arm_tris(t=1.5):
    arm, _, _ = H.arm_polygon()
    P = np.array(arm.exterior.coords)[:-1]
    tris = []
    c = P.mean(0)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        q = [(a[0], -t, a[1]), (b[0], -t, b[1]), (b[0], t, b[1]), (a[0], t, a[1])]
        tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    from shapely.ops import triangulate
    from shapely.geometry import Polygon
    for tri in triangulate(arm):
        if not tri.representative_point().within(arm):
            continue
        tc = np.array(tri.exterior.coords)[:3]
        for yy in (-t, t):
            tris.append([(p[0], yy, p[1]) for p in tc])
    return np.array(tris, float)


def string_line(ax, z=25.389, x=-42.65):
    """The string at brace across the guide (centre line), and its underside band."""
    ys = np.linspace(-12, 12, 2)
    ax.plot([x, x], ys, [z, z], color="#c0392b", lw=2)


def panel(ax, title, guide_tris, guide_col, extra, xlim):
    def clip(t):
        c = t[:, :, 0].mean(1)
        return t[(c > xlim[0] - 2) & (c < xlim[1] + 2)]
    g = clip(guide_tris)
    ax.add_collection3d(Poly3DCollection(g, facecolors=shade(g, guide_col), edgecolor="none"))
    for tris, col in extra:
        t = clip(tris)
        if len(t):
            a = 0.35 if col == (0.55, 0.55, 0.6) else 1.0
            ax.add_collection3d(Poly3DCollection(t, facecolors=shade(t, col), edgecolor="none", alpha=a))
    if xlim[0] < -42.65 < xlim[1]:
        string_line(ax)
    ax.set_xlim(*xlim); ax.set_ylim(-12, 12); ax.set_zlim(18, 42)
    ax.set_box_aspect((xlim[1] - xlim[0], 24, 24))
    ax.view_init(elev=28, azim=-58)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x B (mm)", fontsize=7); ax.set_zlabel("z", fontsize=7)
    ax.tick_params(labelsize=6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    today = solid_from_profile(profile("today", G), np.linspace(G["rear_x"] + 1e-3, G["front_x"] - 1e-3, 60),
                               np.linspace(-HALF_W, HALF_W, 35))  # the CAD trough law (fit rms <= 0.01 mm)
    spring = _part_B(EXP, "/BoltSpring-1")
    xs_s = np.r_[np.linspace(G["rear_x"] + 1e-3, ZONE_B_X - 1e-3, 40), np.linspace(ZONE_B_X + 1e-3, G["front_x"] - 1e-3, 6)]
    ys = np.linspace(-HALF_W, HALF_W, 35)
    S = solid_from_profile(profile("S", G), xs_s, ys)
    R = solid_from_profile(profile("R", G), xs_s, ys)
    bolt = bolt_tris()
    arm = arm_tris()
    grey, blue, green, gold, bolt_c = (0.72, 0.72, 0.75), (0.45, 0.6, 0.85), (0.45, 0.75, 0.5), (0.9, 0.7, 0.3), (0.55, 0.55, 0.6)
    fig = plt.figure(figsize=(16, 14))
    for k, (title, g_tris, col, extra) in enumerate((
            ("Today: BoltGuide (walls in the string's path) and BoltSpring "
             "(0.68 above the bolt, in the carriage's path)", today, grey, [(spring, gold), (bolt, bolt_c)]),
            ("Option S (simple): today's part, walls cut to 0.30-0.15 above the floor behind x -24; BoltHold arm",
             S, blue, [(arm, gold), (bolt, bolt_c)]),
            ("Option R (recommended): new part, Ø6 ball-nose trough R3.0, same two zones; BoltHold arm",
             R, green, [(arm, gold), (bolt, bolt_c)]))):
        for c, xl in enumerate(((-212.0, -140.0), (-60.0, -10.0))):
            ax = fig.add_subplot(3, 2, 2 * k + c + 1, projection="3d")
            panel(ax, title if c == 0 else "same, front: zone A ends at x -24, zone B cradle to -16", g_tris, col, extra, xl)
    fig.text(0.01, 0.005, "Red line: the string at brace (z 25.39). Today's guide drawn from its CAD trough law (sections fit the mesh to "
             "0.01 mm rms); BoltSpring from the CAD mesh. Translucent grey: the bolt (Ø5 shaft and 2.5 x 4 tang) seated, "
             "rear face at the latch. Frame B, mm. Tabs drawn as boxes: S keeps today's rounded tab corners and slanted rear end, R has square lugs and a vertical rear end.", fontsize=8)
    plt.tight_layout()
    fig.savefig(OUT / "bolt_g_options_3d.png", dpi=110)
    plt.close(fig)
    sections()
    side()


def sections():
    from matplotlib.patches import Circle, Rectangle
    fig, axs = plt.subplots(2, 3, figsize=(14, 8.5))
    for col, opt in enumerate(("today", "S", "R")):
        pf = profile(opt, G)
        for row, x in enumerate((-120.0, -20.0)):
            ax = axs[row, col]
            y = np.linspace(-HALF_W, HALF_W, 400)
            zt = pf.top_z(x, y)
            zb = pf.floor(x) - 2.61
            ax.fill_between(y, zb, zt, color={"today": "#bbb", "S": "#7fa6d9", "R": "#7fc28a"}[opt])
            fl = pf.floor(x)
            ax.add_patch(Circle((0, fl + 2.5), 2.5, fill=False, lw=1.2, color="k", ls="-" if row else ":"))
            ax.add_patch(Rectangle((3.9, 23.6), 2.0, 3.6, color="#e67e22", alpha=0.5))
            ax.add_patch(Rectangle((-5.9, 23.6), 2.0, 3.6, color="#e67e22", alpha=0.5))
            if row == 0:
                ax.add_patch(Rectangle((-1.25, fl + 0.5), 2.5, 4.0, fill=False, color="k", lw=1.2))
                for yy in (-2.75, 2.75):
                    ax.add_patch(Circle((yy, 25.389), 1.5, fill=False, color="#c0392b", lw=1.2))
                ax.set_title(f"{opt}: zone A (string path), x {x:.0f}", fontsize=9)
            else:
                ax.axhline(25.83, color="#8e44ad", ls="--", lw=1)
                ax.text(-6.5, 25.95, "carriage spacer stow swing, lowest z 25.83", fontsize=7, color="#8e44ad")
                ax.set_title(f"{opt}: zone B (front cradle), x {x:.0f}", fontsize=9)
            ax.axhline(23.0, color="k", lw=0.5, ls=":")
            ax.set_xlim(-7, 7); ax.set_ylim(19.5, 29); ax.set_aspect("equal"); ax.grid(lw=0.3)
            ax.tick_params(labelsize=7)
    fig.text(0.01, 0.01, "Black: Ø5 shaft on the floor (dotted in zone A: it is ahead when the nock passes); rectangle: the "
             "2.5 x 4 tang as the nock passes, with the string (red, Ø3 CAD, plane z 25.39) wrapped round its end. Orange: carriage head/tooth band (|y| >= 3.90, z >= 23.6, CAR-W). Dotted: body plates "
             "top z 23.0. Frame B, mm.", fontsize=8)
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "bolt_g_sections.png", dpi=110)
    plt.close(fig)


def side():
    from shapely import affinity
    from matplotlib.patches import Circle
    fig, ax = plt.subplots(figsize=(15, 5.5))
    xs = np.linspace(G["rear_x"] + 0.01, G["front_x"] - 0.01, 600)
    for opt, col in (("today", "#999"), ("S", "#3d6fb6"), ("R", "#2e8b57")):
        pf = profile(opt, G)
        ax.plot(xs, [pf.floor(x) + pf.lid(x) for x in xs], color=col, lw=1.6 if opt != "today" else 1.0,
                label=f"{opt}: top of the walls / lands", ls="-" if opt != "S" else "--")
    ax.plot(xs, [G["bottom_z0"] + G["bottom_slope"] * x for x in xs], color="k", lw=0.8, label="trough floor (bolt seat)")
    ax.axhline(25.389 - 1.5, color="#c0392b", lw=1, label="string underside at the plane (23.89)")
    ax.plot([-183.135, -172.15], [24.928 - 1.5] * 2, color="#c0392b", lw=1, ls=":", label="string underside at the latch (23.43)")
    ax.axvline(-27.137 + 1.5, color="#c0392b", lw=0.8, ls="-.", label="dry-fire string front (DRY-PAST)")
    arm, _, _ = H.arm_polygon()
    for th, a in ((0.0, 0.9), (6.85, 0.35)):
        P = np.array(affinity.rotate(arm, th, origin=H.PIVOT_B).exterior.coords)
        ax.fill(P[:, 0], P[:, 1], color="#d4a017", alpha=a, label="BoltHold arm (on its stop / lifted by the carriage)" if th == 0 else None)
    ax.add_patch(Circle(H.NUT_PIVOT, H.NUT_R, fill=False, color="#555", ls="--", lw=0.8))
    ax.text(-199, 30.0, "NutV2 swept circle", fontsize=7, color="#555")
    sp = __import__("json").loads((HERE / "hold_arm_check.json").read_text())
    ax.fill_between([-181.37, -174.27], 27.40, 32.88, color="#8e44ad", alpha=0.3, label="carriage SliderSpacer at the rear stop")
    ax.set_xlim(-215, -10); ax.set_ylim(18, 40); ax.set_aspect("equal"); ax.grid(lw=0.3)
    ax.legend(fontsize=7, loc="upper right", ncol=2)
    ax.set_title("Side view at y = 0 (frame B, mm): guide tops today / S / R, string, carriage spacer, BoltHold arm", fontsize=10)
    plt.tight_layout()
    fig.savefig(OUT / "bolt_g_side.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    main()
