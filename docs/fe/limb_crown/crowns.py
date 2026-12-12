"""LIMB-CROWN: candidate retainer crown profiles for LIMB-ROOT's 2D CalculiX model (docs/fe/limb_root/root2d.py).

Frame: root (s, n), apex s 15.3429 n -2.150 (post axis n -7.00 + 4.85, CylLimbRetainerStock Sketch2/Sketch4).
The limb only ever rolls FORWARD of the apex (tangent +0.43 deg at the shot to +3.20 deg at the E40 rear stop,
LIMB-ROOT 2b), so only the front half of the crown carries the drawn limb. A profile here = the rear half as the CAD
has it today (R 40 apex + Fillet2 blend, sampled CAD_CROWN) and a front half made of tangent arcs, lines and arcs only:
pieces [(R_mm, slope_end_deg), ...] from slope 0 at the apex; the last piece ends on the 20 deg side line of Sketch4
(Line1), which the profile then follows. The boss face ends at ds +5.708 (Sketch4 arc end, read 12-11): a profile
whose arcs run past that point needs the boss widened (flagged by `fits_boss`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "limb_root"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

APEX_S, APEX_H = 15.3429, 4.85  # apex s; height above the post axis (n -7.00)
BOSS_HALF = 5.708  # Sketch4 arc end, ds from the apex
SIDE_DEG = 20.0


class ArcCrown:
    def __init__(self, name, pieces, desc="", smooth_pieces=None, symmetric=False, apex_shift=0.0, rear_pieces=None):
        import root2d as R  # noqa: F401  (CAD_CROWN for the rear half)
        from scipy.interpolate import CubicSpline
        a = np.array(R.CAD_CROWN)
        self._rear = CubicSpline(np.concatenate([-a[:0:-1, 0], a[:, 0]]), np.concatenate([a[:0:-1, 1], a[:, 1]]))
        self.rear_half = float(a[-1, 0])
        self.name, self.desc, self.pieces = name, desc, list(pieces)
        # front: walk the arcs: (ds0, h0, th0, th1, R)
        segs, ds, h, th = [], 0.0, APEX_H, 0.0
        for Rr, the in self.pieces:
            th1 = math.radians(the)
            dds = Rr * (math.sin(th1) - math.sin(th))
            dh = -Rr * (math.cos(th) - math.cos(th1))
            segs.append((ds, h, th, th1, Rr))
            ds, h, th = ds + dds, h + dh, th1
        self.segs, self.front_end = segs, ds  # end of the last arc (slope = last piece's end)
        self.end_slope_deg = math.degrees(th)
        # end of the smooth crown for the slope-spare criterion: the last piece that is not an edge break
        k = len(self.pieces) if smooth_pieces is None else smooth_pieces
        self.smooth_end_deg = float(self.pieces[k - 1][1])
        # end of the low-pressure surface (the largest radius), where the full-draw pressure holds
        j = max(range(len(self.pieces)), key=lambda i: self.pieces[i][0])
        self.main_R, self.main_end_deg = float(self.pieces[j][0]), float(self.pieces[j][1])
        self.front_half = ds + 0.6  # model a short run of the side line beyond the arcs
        self.symmetric = symmetric
        if symmetric:  # rear half = the front mirrored (one stock part serves both retainers)
            self.rear_half = self.front_half
        self.fits_boss = ds <= BOSS_HALF + 1e-6
        # LIMB-CROWN2: one-sided rocker. The apex moves apex_shift mm REARWARD on the boss (the boss itself and the
        # post stay where they are), the front gets the room; the rear is its own short arc chain (rear_pieces, walked
        # rearward from the apex the same way), ending on the rear side line.
        self.apex_shift = float(apex_shift)
        self.rear_segs = None
        if rear_pieces is not None:
            rs, ds_r, h_r, th_r = [], 0.0, APEX_H, 0.0
            for Rr, the in rear_pieces:
                th1 = math.radians(the)
                rs.append((ds_r, h_r, th_r, th1, Rr))
                ds_r, h_r, th_r = ds_r + Rr * (math.sin(th1) - math.sin(th_r)), h_r - Rr * (math.cos(th_r) - math.cos(th1)), th1
            self.rear_segs, self.rear_end = rs, ds_r
            self.rear_half = ds_r + 0.6
            self.rear_pieces = list(rear_pieces)
        # boss room (part frame): front face ends at +BOSS_HALF from the boss centre, rear at -BOSS_HALF
        self.fits_boss = (ds <= BOSS_HALF + self.apex_shift + 1e-6) and (
            rear_pieces is None or self.rear_end <= BOSS_HALF - self.apex_shift + 1e-6)
        self.crown_apex_s = APEX_S - self.apex_shift
        self.crown_edge_s = (self.crown_apex_s - self.rear_half, self.crown_apex_s + self.front_half)
        from px2_twin.sims.draw_force.root import RootGeometry
        self.base = RootGeometry(crown_R=40.0)

    def _front(self, ds, segs=None):
        segs = self.segs if segs is None else segs
        ds = np.asarray(ds, float)
        h = np.empty_like(ds)
        sl = np.empty_like(ds)
        k2 = np.empty_like(ds)
        for i, x in np.ndenumerate(ds):
            for (s0, h0, t0, t1, Rr) in segs:
                s1 = s0 + Rr * (math.sin(t1) - math.sin(t0))
                if x <= s1 + 1e-12:
                    # arc centre: below the start point along the normal
                    cx, cy = s0 - Rr * math.sin(t0), h0 - Rr * math.cos(t0)
                    yy = math.sqrt(max(Rr * Rr - (x - cx) ** 2, 1e-18))
                    h[i], sl[i], k2[i] = cy + yy, -(x - cx) / yy, 1.0 / Rr
                    break
            else:  # straight side line beyond the last arc
                s0, h0, t0, t1, Rr = segs[-1]
                s1 = s0 + Rr * (math.sin(t1) - math.sin(t0))
                h1 = h0 - Rr * (math.cos(t0) - math.cos(t1))
                h[i], sl[i], k2[i] = h1 - math.tan(t1) * (x - s1), -math.tan(t1), 0.0
        return h, sl, k2

    def crown_n(self, s):
        s = np.asarray(s, float)
        ds = s - self.crown_apex_s
        n = np.empty_like(ds)
        dn = np.empty_like(ds)
        r = ds < 0
        if self.rear_segs is not None:
            h, sl, _ = self._front(np.clip(-ds[r], 0, self.rear_half), self.rear_segs)
            n[r], dn[r] = -7.0 + h, -sl
        elif self.symmetric:
            h, sl, _ = self._front(np.clip(-ds[r], 0, self.front_half))
            n[r], dn[r] = -7.0 + h, -sl
        else:
            dr = np.clip(ds[r], -self.rear_half, 0)
            n[r], dn[r] = -7.0 + self._rear(dr), self._rear(dr, 1)
        f = ~r
        h, sl, _ = self._front(np.clip(ds[f], 0, self.front_half))
        n[f], dn[f] = -7.0 + h, sl
        return n, dn

    def crown_face_s(self):
        return self.crown_edge_s

    def front_tangent_deg(self):
        return self.smooth_end_deg

    def local_radius(self, s):
        ds = float(s) - self.crown_apex_s
        if ds < 0 and self.rear_segs is not None:
            k = float(self._front(np.array([-ds]), self.rear_segs)[2][0])
            return 1.0 / k if k else float("inf")
        if ds < 0 and self.symmetric:
            ds = -ds
        if ds < 0:
            d1, d2 = float(self._rear(ds, 1)), float(self._rear(ds, 2))
            return (1 + d1 * d1) ** 1.5 / abs(d2) if d2 else float("inf")
        k = float(self._front(np.array([ds]))[2][0])
        return 1.0 / k if k else float("inf")

    def slope_deg_at(self, ds):
        return math.degrees(math.atan(-float(self._front(np.array([ds]))[1][0])))

    def rear_n(self, s):
        return self.base.rear_n(s)

    def table(self):
        """Arc table in the root frame (for the CAD and the handoff)."""
        rows = []
        for (s0, h0, t0, t1, Rr) in self.segs:
            s1 = s0 + Rr * (math.sin(t1) - math.sin(t0))
            rows.append(dict(R_mm=Rr, slope_from_deg=round(math.degrees(t0), 3), slope_to_deg=round(math.degrees(t1), 3),
                             ds_from=round(s0, 4), ds_to=round(s1, 4), centre_ds=round(s0 - Rr * math.sin(t0), 4),
                             centre_h=round(h0 - Rr * math.cos(t0), 4)))
        return rows


def single(R):
    """Option (a): one radius over the whole face up to the boss end (ds 5.708), then an R 1.0 break to the 20 deg line."""
    th = math.degrees(math.asin(BOSS_HALF / R))
    return ArcCrown(f"a_R{R:g}", [(R, th), (1.0, SIDE_DEG)], f"(a) single R {R:g} to the boss end, R 1.0 edge break",
                    smooth_pieces=1)


def rocker(Ra, th1, Rb, th2, Rc=5.0, tag="", symmetric=False):
    """Option (b): apex arc Ra to slope th1, rocker arc Rb to th2 (carries full draw and the rear stop), Rc to 20 deg."""
    return ArcCrown(f"b_{tag or f'R{Rb:g}'}", [(Ra, th1), (Rb, th2), (Rc, SIDE_DEG)],
                    f"(b) rocker: R {Ra:g} to {th1:g} deg, R {Rb:g} to {th2:g} deg, R {Rc:g} to the 20 deg side"
                    + (", symmetric" if symmetric else ""), symmetric=symmetric)


def onesided(tag, Rb, th2, Rc=15.0, th3=5.938, Ra=10.0, th1=2.0, rear=((10.0, 5.0), (0.6, 30.0)), shift=None):
    """LIMB-CROWN2 one-sided rocker: nose Ra to th1, gentle face Rb to th2, Rc to th3, R 0.6 break, all FORWARD of an
    apex moved rearward on the boss just enough for the front chain to end where today's drawn crown ends (ds +5.610
    from the boss centre, R 0.6 meeting the side line); rear = R 10 nose to 5 deg then an R 0.6 break."""
    pieces = [(Ra, th1), (Rb, th2), (Rc, th3), (0.6, 30.0)]
    if shift is None:  # front arc chain to the end of the R 0.6 break at 80 deg (side line) = 5.610 from the boss centre
        ths = [0.0] + [math.radians(p[1]) for p in pieces[:-1]] + [math.radians(80.0)]
        L = sum(r * (math.sin(b) - math.sin(a)) for (r, _), a, b in zip(pieces, ths[:-1], ths[1:]))
        shift = round(L - 5.610, 3)
    return ArcCrown(f"c_{tag}", pieces, f"(c2) one-sided rocker: R {Ra:g} to {th1:g} deg, R {Rb:g} to {th2:g} deg, "
                    f"R {Rc:g} to {th3:g} deg, R 0.6 break; apex {shift:.2f} mm rearward on the boss; rear R 10 to 5 deg + R 0.6",
                    smooth_pieces=3, apex_shift=shift, rear_pieces=list(rear))


OPTIONS = {
    "a_R60": lambda: single(60.0),
    "a_R80": lambda: single(80.0),
    "b_R120": lambda: rocker(10.0, 2.3, 120.0, 4.0, tag="R120"),
    "b_R150": lambda: rocker(10.0, 2.5, 150.0, 3.9, tag="R150"),
    "b_R200w": lambda: rocker(10.0, 2.4, 200.0, 4.0, tag="R200w"),  # needs a wider boss
    # second round: the R 150 full-draw contact rode on the R 10 / R 150 junction (2.5 deg): junction moved to 2.0 deg
    "b2_R150": lambda: rocker(10.0, 2.0, 150.0, 3.6, Rc=3.0, tag="2_R150", symmetric=True),
    "b2_R160": lambda: rocker(10.0, 2.0, 160.0, 3.55, Rc=3.0, tag="2_R160", symmetric=True),
    # third round (the pick): b2's R 3 end arc is really about R 1 once tangent to the CAD's side line (Sketch4 Line1,
    # 20 deg from the radial = 80 deg slope), so it is an edge break; an R 15 arc to 5.6 deg keeps >= 2 deg of smooth
    # crown beyond the rear-stop contact (like today's R 13-16 Fillet2 blend that LIMB-ROOT counted as smooth crown).
    "b3_R140": lambda: ArcCrown("b3_R140", [(10.0, 2.0), (140.0, 3.7), (15.0, 5.6), (1.0, 30.0)],
                                "(b) rocker: R 10 to 2.0 deg, R 140 to 3.7 deg, R 15 to 5.6 deg, R ~1 into the side line, "
                                "symmetric", smooth_pieces=3, symmetric=True),
    # as drawn in CylLimbRetainerStock Sketch4 (read back from the saved part 12-11, scratch/limb_crown_drawn.json):
    # Arc6 R 10 centre on the axis, Arc7/10 R 140 tangent at 2.000 deg (D6), Arc8/11 R 15 tangent at 3.700 deg (D7 = 176.3),
    # Arc9/12 R 0.6 tangent to Arc8 at 5.938 deg and to the 10-deg side lines (Line1/3) at ds +-5.610, h 3.887.
    "b3_drawn": lambda: ArcCrown("b3_drawn", [(10.0, 2.0), (140.0, 3.7), (15.0, 5.938), (0.6, 30.0)],
                                 "(b) rocker as drawn: R 10 to 2.0 deg, R 140 to 3.7 deg, R 15 to 5.94 deg, R 0.6 into "
                                 "the side line, symmetric (Sketch4 12-11)", smooth_pieces=3, symmetric=True),
    # LIMB-CROWN2 (12-12): one-sided rockers, apex moved rearward on the same 11.4 mm boss (crown2 options)
    "c_R200": lambda: onesided("R200", 200.0, 3.6),
    "c_R250": lambda: onesided("R250", 250.0, 3.6),
    "c_R300": lambda: onesided("R300", 300.0, 3.55),
    "c_R350": lambda: onesided("R350", 350.0, 3.4),
    # beyond the boss (the apex shift leaves no room for the rear nose): what a widened boss would buy
    "w_R450": lambda: onesided("R450w", 450.0, 3.6),
    "w_R600": lambda: onesided("R600w", 600.0, 3.6),
    # symmetric, apex kept on the post axis, boss widened on both sides (one stock part still serves all four
    # retainers, no handed parts): the full-draw contact moves forward instead of the brace contact moving rearward
    "f_R300": lambda: ArcCrown("f_R300", [(10.0, 2.0), (300.0, 3.6), (15.0, 5.938), (0.6, 30.0)],
                               "(f) symmetric wide rocker: R 10 to 2.0 deg, R 300 to 3.6 deg, R 15 to 5.94 deg, R 0.6; "
                               "apex on the post axis, boss widened", smooth_pieces=3, symmetric=True),
    # session 2: f_R300's full-draw contact tangent (3.58 deg) sits at its R 300 / R 15 junction (3.6) and the rear stop
    # (3.75) rides onto the R 15: the R 300 face carried on to 4.0 deg keeps both contacts on the gentle face
    "f_R300e": lambda: ArcCrown("f_R300e", [(10.0, 2.0), (300.0, 4.0), (15.0, 5.938), (0.6, 30.0)],
                                "(f) symmetric wide rocker: R 10 to 2.0 deg, R 300 to 4.0 deg, R 15 to 5.94 deg, R 0.6; "
                                "apex on the post axis, boss widened", smooth_pieces=3, symmetric=True),
    "f_R450": lambda: ArcCrown("f_R450", [(10.0, 2.0), (450.0, 3.6), (15.0, 5.938), (0.6, 30.0)],
                               "(f) symmetric wide rocker: R 10 to 2.0 deg, R 450 to 3.6 deg, R 15 to 5.94 deg, R 0.6; "
                               "apex on the post axis, boss widened", smooth_pieces=3, symmetric=True),
    "f_R600": lambda: ArcCrown("f_R600", [(10.0, 2.0), (600.0, 3.6), (15.0, 5.938), (0.6, 30.0)],
                               "(f) symmetric wide rocker: R 10 to 2.0 deg, R 600 to 3.6 deg, R 15 to 5.94 deg, R 0.6; "
                               "apex on the post axis, boss widened", smooth_pieces=3, symmetric=True),
}
