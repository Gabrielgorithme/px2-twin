"""TRIG-NUT geometries (local frame of docs/trigger_mfg/nut_geom.py: s outboard along the catch face, z depth into the
nut, origin on the catch face; B = C_NS + s T_OUT - z D_NS). Each option gives:
  ins_fe, nut_fe   polygons for the FE (contact faces offset by the layer T on the nut side)
  ins, nut         drawing polygons (t = 0)
  contacts()       {name: ("z"|"s", insert coord, nut coord, (lo, hi), normal insert->nut) | ("arc", centre, R, (a0, a1))}
  breaks(h_min)    grid break points
  mat_nut          3 (7075) or 4 (steel)
"""
import numpy as np
from shapely.geometry import Polygon, box

import tn_fe as F

NG = F.NG
T = F.T


class Solid:
    """Probe: the nut outline in one material, no insert, no pocket (the stiffest nut there can be)."""
    name = "solid"

    def __init__(self, mat_nut=3):
        self.mat_nut = mat_nut
        self.ins_fe = None
        self.nut_fe = NG.nut_outline_local().difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe

    def contacts(self):
        return {}

    def breaks(self, h_min):
        sb = [NG.S_SH, NG.S_CH, NG.S_OUT]
        zb = [0.0, NG.Z_TIP]
        return sb, list(sb), zb, list(zb), []


def relief_disc(corner, into, r):
    """Relief at a re-entrant outline corner: disc of radius r whose centre sits r * 0.70 from the corner along the
    unit vector `into` (pointing into the part, bisecting the corner). Returns the disc to subtract."""
    from shapely.geometry import Point
    c = np.asarray(corner, float) + 0.70 * r * np.asarray(into, float) / np.linalg.norm(into)
    return Point(*c).buffer(r, quad_segs=64), c


RISER = (-2.8999, 0.0)          # catch-face plane meets the riser (outline vertices 1-2-3)
TIPJ = (1.1956, 0.7999)         # R8 periphery meets the insert end-back chamfer (vertices 241/242)


class SteelNut(Solid):
    """Option C: the whole nut one hardened-steel part (no insert, no pocket, outline unchanged) with two reliefs where
    the union outline had re-entrant corners between insert and 7075: the riser corner and the tip-end junction."""
    name = "steel"

    def __init__(self, r_riser=30, r_tip=15, mat_nut=4):
        self.mat_nut = mat_nut
        self.r_riser, self.r_tip = r_riser / 100, r_tip / 100
        self.ins_fe = None
        out = NG.nut_outline_local()
        self.cuts = {}
        if self.r_riser > 0:
            d, c = relief_disc(RISER, (-1.0, 1.0), self.r_riser)
            out = out.difference(d)
            self.cuts["riser"] = (c, self.r_riser)
        if self.r_tip > 0:
            d, c = relief_disc(TIPJ, (-0.38, -0.92), self.r_tip)
            out = out.difference(d)
            self.cuts["tip"] = (c, self.r_tip)
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steel_r{r_riser}_t{r_tip}"

    def breaks(self, h_min):
        sb = [NG.S_SH, NG.S_CH, NG.S_OUT, RISER[0], TIPJ[0]]
        zb = [0.0, NG.Z_TIP, TIPJ[1]]
        for c, r in self.cuts.values():
            sb += list(np.arange(c[0] - r - 0.05, c[0] + r + 0.05, h_min))
            zb += list(np.arange(c[1] - r - 0.05, c[1] + r + 0.05, h_min))
        se = [NG.S_SH, NG.S_CH, NG.S_OUT]
        ze = [0.0, NG.Z_TIP]
        return sb, se, zb, ze, []


def fillet_patch(corner, d1, d2, r):
    """Material that fills a re-entrant outline corner with a fillet of radius r tangent to the two edges leaving the
    corner along unit vectors d1, d2 (into the void side edges). Returns (patch polygon, centre)."""
    from shapely.geometry import Point, Polygon as Pg
    c0 = np.asarray(corner, float)
    d1, d2 = np.asarray(d1, float) / np.linalg.norm(d1), np.asarray(d2, float) / np.linalg.norm(d2)
    half = np.arccos(np.clip(d1 @ d2, -1, 1)) / 2
    bis = (d1 + d2) / np.linalg.norm(d1 + d2)
    c = c0 + bis * r / np.sin(half)
    t1, t2 = c0 + d1 * r / np.tan(half), c0 + d2 * r / np.tan(half)
    return Pg([tuple(c0), tuple(t1), tuple(c), tuple(t2)]).difference(Point(*c).buffer(r, quad_segs=128)), c


class SteelNutF(SteelNut):
    """Option C with fillets (material added into the void) at the riser corner (R r_riser/100, tangent to the catch-face
    plane and the riser) and at the tip-end junction (R r_tip/100, tangent to the R8 periphery end and the end-back
    chamfer)."""

    def __init__(self, r_riser=40, r_tip=15, mat_nut=4):
        self.mat_nut = mat_nut
        self.r_riser, self.r_tip = r_riser / 100, r_tip / 100
        self.ins_fe = None
        out = NG.nut_outline_local()
        self.cuts = {}
        if self.r_riser > 0:
            p, c = fillet_patch(RISER, (1.0, 0.0), (0.0, -1.0), self.r_riser)
            out = out.union(p).buffer(0)
            self.cuts["riser"] = (c, self.r_riser)
        if self.r_tip > 0:
            per = np.array([1.2236, 0.8171]) - np.array(TIPJ)
            cha = np.array([1.416, 0.5793]) - np.array(TIPJ)
            p, c = fillet_patch(TIPJ, per, cha, self.r_tip)
            out = out.union(p).buffer(0)
            self.cuts["tip"] = (c, self.r_tip)
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steelF_r{r_riser}_t{r_tip}"


class SteelNutR(SteelNut):
    """Option C, material removal only at the riser: the catch-face plane is recessed delta (d/100) from the riser to
    s_r1, then ramps back to the catch-face plane at `ramp` deg (reaching z 0 at s_r2 <= -0.60, inboard of every sear
    contact s >= -0.015); the riser-recess corner gets a fillet R = delta tangent to the riser line at z 0 (no material
    above the catch-face plane). Tip-end junction: fillet r_tip/100 (adds a sliver under the end-back chamfer)."""

    def __init__(self, d=80, s_r1=-180, ramp=20, r_tip=15, mat_nut=4):
        from shapely.geometry import Polygon as Pg, Point
        self.mat_nut = mat_nut
        dl, sr1 = d / 100, s_r1 / 100
        sr2 = sr1 + dl / np.tan(np.radians(ramp))
        assert sr2 <= -0.60 + 1e-9, sr2
        self.ins_fe = None
        out = NG.nut_outline_local()
        s0 = RISER[0]
        rec = Pg([(s0, -0.001), (sr2, -0.001), (sr1, dl), (s0, dl)])
        out = out.difference(rec)
        # fillet in the corner (s0, dl): material added back between riser line and floor, radius dl
        c = np.array([s0 + dl, 0.0])
        fil = Pg([(s0, 0.0), (s0, dl), (s0 + dl, dl), (s0 + dl, 0.0)]).difference(Point(*c).buffer(dl, quad_segs=128))
        out = out.union(fil.intersection(Pg([(s0, 0), (s0 + dl, 0), (s0 + dl, dl), (s0, dl)]))).buffer(0)
        self.cuts = {"riser": (c, dl)}
        self.r_tip = r_tip / 100
        if self.r_tip > 0:
            per = np.array([1.2236, 0.8171]) - np.array(TIPJ)
            cha = np.array([1.416, 0.5793]) - np.array(TIPJ)
            p, ct = fillet_patch(TIPJ, per, cha, self.r_tip)
            out = out.union(p).buffer(0)
            self.cuts["tip"] = (ct, self.r_tip)
        self.recess = dict(delta=dl, s_r1=sr1, s_r2=round(sr2, 4), ramp_deg=ramp, fillet_R=dl)
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steelR_d{d}_s{-s_r1}_a{ramp}_t{r_tip}"

    def breaks(self, h_min):
        sb, se, zb, ze, lay = super().breaks(h_min)
        r = self.recess
        sb += [r["s_r1"], r["s_r2"]]
        zb += [r["delta"]]
        return sb, se, zb, ze, lay


class Thick(Solid):
    """Option B probe: TRIG-MFG's newD nut (pocket, insert, contacts unchanged) with the nut's bottom R8 periphery
    grown by g/100 mm (a disc about the pivot of radius 7.96 + g, clipped to z > 2.0, s > -5.5): more 7075 under the
    catch than the midarm allows (TRIG-CHK2: least closing gap 0.30 mm = the relief clearance)."""

    def __init__(self, g=100):
        import mfg_nut_fe as MF
        from shapely.geometry import Point, box as bx
        self.g = g / 100
        grow = Point(*NG.to_loc(NG.PIV_B)).buffer(7.96 + self.g, quad_segs=128).intersection(bx(-5.5, 2.0, 1.25, 9.0))
        orig = NG.nut_outline_local
        NG.nut_outline_local = lambda: orig().union(grow).buffer(0)
        self.MF = MF
        self.name = f"thick_g{g}"


class SteelNutE(SteelNut):
    """Option C with an elliptic fillet at the riser: quarter ellipse tangent to the catch-face plane at s -2.90 + a and
    to the riser at z -b (b <= 0.40, under the R1.05 boss-flank scallop); material added above the catch-face plane,
    a/100, b/100 in mm. Tip-end junction fillet r_tip/100."""

    def __init__(self, a=120, b=40, r_tip=15, mat_nut=4):
        from shapely.geometry import Polygon as Pg, Point
        from shapely import affinity
        self.mat_nut = mat_nut
        A, B = a / 100, b / 100
        assert B <= 0.40 + 1e-9
        self.ins_fe = None
        out = NG.nut_outline_local()
        s0 = RISER[0]
        c = (s0 + A, -B)
        ell = affinity.scale(Point(*c).buffer(1.0, quad_segs=256), A, B)
        patch = Pg([(s0, 0.0), (s0 + A, 0.0), (s0 + A, -B), (s0, -B)]).difference(ell)
        out = out.union(patch).buffer(0)
        self.cuts = {"riser": (np.array(c), max(A, B))}
        self.r_tip = r_tip / 100
        if self.r_tip > 0:
            per = np.array([1.2236, 0.8171]) - np.array(TIPJ)
            cha = np.array([1.416, 0.5793]) - np.array(TIPJ)
            p, ct = fillet_patch(TIPJ, per, cha, self.r_tip)
            out = out.union(p).buffer(0)
            self.cuts["tip"] = (ct, self.r_tip)
        self.fillet = dict(a=A, b=B, centre=[round(float(x), 4) for x in c])
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steelE_a{a}_b{b}_t{r_tip}"


class SteelNutO(SteelNut):
    """Option C with the latch-zone outline opened up (a probe for a follow-up latch task): the lower part of the R1.05
    boss-flank scallop above the riser is filled flush with the riser line (s -2.90) up to z -zf/100 (adds <= 0.18 mm
    into today's sear clearance), then a fillet R r/100 tangent to the catch-face plane and to that riser line."""

    def __init__(self, r=100, zf=143, r_tip=15, mat_nut=4):
        from shapely.geometry import box as bx
        self.mat_nut = mat_nut
        R, Zf = r / 100, zf / 100
        self.ins_fe = None
        out = NG.nut_outline_local().union(bx(-3.10, -Zf, RISER[0], 0.0)).buffer(0)
        p, c = fillet_patch(RISER, (1.0, 0.0), (0.0, -1.0), R)
        out = out.union(p).buffer(0)
        self.cuts = {"riser": (c, R)}
        self.r_tip = r_tip / 100
        if self.r_tip > 0:
            per = np.array([1.2236, 0.8171]) - np.array(TIPJ)
            cha = np.array([1.416, 0.5793]) - np.array(TIPJ)
            p2, ct = fillet_patch(TIPJ, per, cha, self.r_tip)
            out = out.union(p2).buffer(0)
            self.cuts["tip"] = (ct, self.r_tip)
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steelO_r{r}_zf{zf}"


# ---- TRIG-NUT follow-up (Gabriel 12-03 17:05, option a): the final one-piece steel nut ---------------------------
# Exact primitives (local frame) shared by the FE (SteelNutT) and the CAD-D1 drawing table (tn_drawing.py).
S_RISER = -2.8999                     # riser line, perpendicular to the catch face (today's riser, CAD-D row 6)
R_RISER = 1.0                         # riser fillet, tangent to the catch-face plane and the riser line
BOSS_C = np.array([-6.2051, -2.0459])  # boss-flank arc about the pivot, CAD-D row 9 (B centre (-185.9582, 16.0068))
BOSS_R = 3.3268
R_BLEND = 1.0                         # concave blend: riser line -> boss arc (replaces the scallop-fill top kink)
CHAMFER = (np.array([1.4454, 0.5499]), np.array([1.1953, 0.8000]))   # end-back chamfer (TRIG-MFG insert row)
TIP_C = np.array([1.1580, 0.8926])    # tip-floor corner R0.1 of the nut (CAD-D row 59), convex
TIP_R0 = 0.10
R_TIP = 0.15                          # concave tip-end fillet: chamfer -> CAD-D row 59 arc


def blend_points(r=R_BLEND):
    """Concave fillet r tangent to the riser line s = S_RISER (void at s > S_RISER) and externally tangent to the
    boss arc (material inside). Returns (centre, tangent on the riser line, tangent on the boss arc)."""
    sc = S_RISER + r
    dz = np.sqrt((BOSS_R + r) ** 2 - (sc - BOSS_C[0]) ** 2)
    c = np.array([sc, BOSS_C[1] + dz])
    t1 = np.array([S_RISER, c[1]])
    t2 = BOSS_C + BOSS_R * (c - BOSS_C) / np.linalg.norm(c - BOSS_C)
    return c, t1, t2


def tip_points(r=R_TIP):
    """Concave fillet r tangent to the end-back chamfer line (void on the catch side) and externally tangent to the
    nut's convex R0.1 tip-floor corner (CAD-D row 59). Returns (centre, tangent on the chamfer, tangent on R0.1)."""
    from scipy.optimize import brentq
    a, b = CHAMFER
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([u[1], -u[0]])            # unit normal into the void wedge (s + z > chamfer line: under the nose)
    if n @ np.array([1.0, 1.0]) < 0:
        n = -n
    # centre = a + t u + r n, |centre - TIP_C| = TIP_R0 + r
    f = lambda t: np.linalg.norm(a + t * u + r * n - TIP_C) - (TIP_R0 + r)
    L = np.linalg.norm(b - a)
    t = brentq(f, 0.3 * L, 1.5 * L)
    c = a + t * u + r * n
    t1 = a + t * u
    t2 = TIP_C + TIP_R0 * (c - TIP_C) / np.linalg.norm(c - TIP_C)
    return c, t1, t2


def _arc_patch(p_from, corner, p_to, c, r):
    """Material between a re-entrant corner and its fillet (corner polygon minus the fillet disc)."""
    from shapely.geometry import Point, Polygon as Pg
    return Pg([tuple(p_from), tuple(corner), tuple(p_to), tuple(c)]).buffer(0).difference(
        Point(*c).buffer(r, quad_segs=256))


class SteelNutT(SteelNut):
    """Final C-open: one-piece hardened-steel nut, no insert. Riser line s -2.8999 filled flush over the R1.05
    boss-flank scallop up to the tangent blend R_BLEND into the boss arc (no step left at the fill top); riser fillet
    R_RISER tangent to the catch-face plane; R0.15 tip-end fillet tangent to the end-back chamfer and the R0.1 corner.
    r_riser, r_blend in 1/100 mm (sensitivity: tolerance of the wire-EDM radii)."""

    ZOOM = [(-3.05, -1.85, -2.75, -1.40), (1.10, 0.55, 1.50, 0.95)]      # blend and tip fillet only (L3 zoom)
    ZOOM_RISER = [(-2.95, -1.05, -1.85, 0.05)]                             # riser fillet only (L3 zoom)
    FULL = [(-3.10, -2.05, -0.85, 0.05),                                 # riser fillet and blend
            (TIPJ[0] - 0.25, TIPJ[1] - 0.30, TIPJ[0] + 0.30, TIPJ[1] + 0.25)]   # tip fillet

    def __init__(self, r_riser=100, r_blend=100, r_tip=15, mat_nut=4, zoom=False):
        from shapely.geometry import box as bx, Point
        self.mat_nut = mat_nut
        self.boxes = {False: self.FULL, True: self.ZOOM, "riser": self.ZOOM_RISER}[zoom]
        Rr, Rb, Rt = r_riser / 100, r_blend / 100, r_tip / 100
        self.ins_fe = None
        cb, b1, b2 = blend_points(Rb)
        out = NG.nut_outline_local().union(bx(-3.25, b1[1], S_RISER, 0.0)).buffer(0)
        # exact boss arc (CAD-D row 9) around the blend: the spec polygon is a chord set up to ~0.005 inside it
        out = out.union(Point(*BOSS_C).buffer(BOSS_R, quad_segs=1024).intersection(bx(-3.30, -2.00, -2.80, -1.40)))
        out = out.buffer(0)
        # blend patch: riser line meets the boss arc at X (lower intersection, z > boss centre z)
        X = np.array([S_RISER, BOSS_C[1] + np.sqrt(BOSS_R ** 2 - (S_RISER - BOSS_C[0]) ** 2)])
        out = out.union(_arc_patch(b1, X, b2, cb, Rb)).buffer(0)
        p, c = fillet_patch((S_RISER, 0.0), (1.0, 0.0), (0.0, -1.0), Rr)
        out = out.union(p).buffer(0)
        self.cuts = {"riser": (c, Rr), "blend": (cb, Rb)}
        ct, t1, t2 = tip_points(Rt)
        out = out.union(_arc_patch(t1, CHAMFER[1], t2, ct, Rt)).buffer(0)
        self.cuts["tip"] = (ct, Rt)
        self.pts = {"blend": (cb, b1, b2), "tip": (ct, t1, t2), "riser_c": c}
        self.outline = out
        self.nut_fe = out.difference(NG.bore_local(1.5))
        self.ins, self.nut = None, self.nut_fe
        self.name = f"steelT_r{r_riser}_b{r_blend}_t{r_tip}" + ({False: "", True: "_zoom", "riser": "_zoomriser"}[zoom])

    def breaks(self, h_min):
        sb = [NG.S_SH, NG.S_CH, NG.S_OUT, S_RISER, TIPJ[0]]
        zb = [0.0, NG.Z_TIP, TIPJ[1]]
        for s0, z0, s1, z1 in self.boxes:
            sb += list(np.arange(s0, s1, h_min))
            zb += list(np.arange(z0, z1, h_min))
        return sb, [NG.S_SH, NG.S_CH, NG.S_OUT], zb, [0.0, NG.Z_TIP], []
