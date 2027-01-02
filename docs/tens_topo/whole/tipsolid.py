"""TENS-TOPO: the held tip (tipkept.py) and the optimiser's arm behind it as two smooth height surfaces in one outline, made solid by smooth.py. Called by tipkept."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import smooth as Sm
from docs.tens_topo.whole import tipkept as K
from docs.tens_topo.whole import wholeopt as O

SOLID = dict(whole=1, clear=True, seat=11.0, pitch=1.5, fine=(0.45, ((-208.0, -181.0),), ((20.0, 49.0), (-49.1, -20.1))), lam=3.0, lam_top=3.0, edge=0.7, rim=3.0, steep=3.0, fair=0.05, root=0.0, tipfirm=500.0, flank=8.0, gap=0.08, hold=40.0, up=0.67, front=-201.4, y_up=10.7, lean=1.5, corner=10.0, bevel=0.95, mountfirm=3000.0, beside=0.05, waist=12.0, shoulder=6.0, tie=3.0, tie_low=18.5, win_x=-209.5, win_y0=8.0, win_y1=14.0, win_r=2.0, wing=8.0, calm=5.0, band=-1.0, wall=11.0, till=7.0, crest=3.0, crestfirm=65.0, topfirm=6000.0, wingtop=15.0, heel=0.2, relief=0.2, rise=2.8, foot=150.0)


def given(name):
    def f(g):
        from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
        from scipy.signal import fftconvolve
        from shapely.affinity import scale
        from shapely.geometry import Polygon
        from shapely.geometry import box as shbox
        from shapely.ops import unary_union
        q = np.load(O.OUT / f"{name}.npz")
        hx, hz, N, a = O.axes(int(q["n"]))
        dc = q["dc"]
        kern = O.cone(float(q["rp"]), hx)
        metal = fftconvolve(np.where(dc, q["d"][0], q["solid"]) * 1.0, kern, "same") / kern.sum()
        x, y = np.arange(O.X0 - 1, B.X1 + 3, g["grid"]) + 0.0137, np.arange(-60, 60, g["grid"]) + 0.0137
        G = np.stack(np.meshgrid(x, y, indexing="ij"), -1)
        left = np.stack([G[..., 0], abs(G[..., 1] - B.YM) + B.YM], -1)
        at = np.stack([(left[..., 0] - a[0][0]) / hx, (left[..., 1] - a[1][0]) / hx])
        keep = O.room(int(q["n"]))[0]
        src = dc | (keep.sum(2) * hz > 3)                        # the strip between the bolt holder's screws is his own
        z = a[2]
        full = keep > 0.5
        Tk, Lk = np.where(full.any(2), z[full.shape[2] - 1 - full[:, :, ::-1].argmax(2)] + hz / 2, 23.0), np.where(full.any(2), z[full.argmax(2)] - hz / 2, 17.9)
        Tk, Lk = np.where(Tk > 22.3, 23.0, Tk), np.where(abs(Lk - 17.9) < 0.6, 17.9, Lk)
        near = tuple(distance_transform_edt(~src, return_distances=False, return_indices=True))
        lin = lambda v: map_coordinates(v, at, order=1, mode="nearest")  # noqa: E731
        hi, lo = lin(np.where(dc, q["T"], Tk)[near]), lin(np.where(dc, q["L"], Lk)[near])
        soft = np.clip((left[..., 1] - 13) / 3, 0, 1)               # the cells' steps taken out of the arm, not of the middle
        hi, lo = (v + soft * (gaussian_filter(v, g["calm"] / g["grid"]) - v) for v in (hi, lo))
        hi, lo = np.minimum(hi, 23.0), np.maximum(lo, np.where(left[..., 1] < 12.6, np.maximum(lin(q["low"]), 9.0), 9.0))
        s = np.clip((left[..., 1] - g["y_up"]) / g["rise"], 0, 1)                # outside the bolt holder's foot the arm's top is 0.7 higher, as on `tie` and where Fusion's tip ends
        hi = hi + g["up"] * s * s * (3 - 2 * s) * np.clip((hi - 21.5) / 1.5, 0, 1)
        u, th, tl, wide = K.read(left, g["wall"], g["till"])
        t = np.clip((u - K.UJ + g["flank"]) / g["flank"], 0, 1)     # over the last 3 mm the arm's heights go over into the tip's own, run on
        t = t * t * (3 - 2 * t)
        hi, lo = hi + t * (th - hi), lo + t * (tl - lo)
        p = lin(metal) - 0.5
        p /= np.maximum(np.hypot(*np.gradient(p, g["grid"])), 0.06)
        p = p + t * (np.clip(wide, -4, 4) - p)
        import contourpy
        rings = [Polygon(c) for c in contourpy.contour_generator(x, y, p.T).lines(0.0) if len(c) > 20]
        rings = sorted(rings, key=lambda r: -r.area)
        pol = rings[0].buffer(0)
        for r in rings[1:]:
            if r.area > 15 and pol.contains(r.representative_point()):
                pol = pol.difference(r)
        pol = unary_union([pol, scale(pol, 1, -1, origin=(0, B.YM)), shbox(-215, B.YM - 12, g["front"], B.YM + 12)])
        W = 60 * K.T.W                                           # behind the tip every hollow corner of the outline gets a round of `waist`: no shoulder between neck and mount, no notch between the hands
        c = B.S + (K.UJ + 1.5) * K.T.U
        arm = Polygon([c + W, c - W, c - W - 90 * K.T.U, c + W - 90 * K.T.U]).intersection(shbox(-300, B.YM, 0, 100))
        lean = Polygon([(-300, 9.0), (-219.4 + g["lean"], 9.0), (-209.3, 33.0), (-209.3, 34.0), (-300, 34.0)])      # the rear edge runs straight from the corner's round to the neck
        mount = pol.intersection(shbox(-300, -B.YM - 10.5, -205, 10.5))
        pol = pol.difference(unary_union([lean, scale(lean, 1, -1, origin=(0, B.YM))])).union(mount)
        slim = pol.buffer(-g["shoulder"], quad_segs=48).buffer(g["shoulder"], quad_segs=48)
        back = arm.intersection(shbox(-218, B.YM + 14, 0, 60))     # and every outer corner there one of `shoulder`
        both = back.union(scale(back, 1, -1, origin=(0, B.YM)))
        pol = pol.difference(both).union(slim.intersection(both)).buffer(0.02)
        corner = pol.buffer(g["corner"], quad_segs=64).buffer(-g["corner"], quad_segs=64).intersection(shbox(B.CUT + 0.02, 9, -205, 20))      # the round out of the mount, as large as the handle's nose lets it
        more = pol.buffer(g["waist"], quad_segs=48).buffer(-g["waist"], quad_segs=48).intersection(arm).intersection(shbox(-212, -60, 0, 60)).union(corner)
        pol = unary_union([pol, more, scale(more, 1, -1, origin=(0, B.YM))]).buffer(0.02)
        pol = pol.buffer(-1.5, quad_segs=24).buffer(1.5, quad_segs=24) if g.get("soft") else pol
        pol = max(getattr(pol, "geoms", [pol]), key=lambda r: r.area)
        if g["tie"]:                                             # the thin bridge: a window behind the front edge, its sides in line with the arms' front edges (Gabriel, 1 January, 20:09)
            x0, y0, y1, x1, r = g["win_x"], g["win_y0"], g["win_y1"], g["front"] - g["tie"], g["win_r"]
            pol = pol.difference(Polygon([(x0, B.YM - y0), (x1, B.YM - y1), (x1, B.YM + y1), (x0, B.YM + y0)]).buffer(-r).buffer(r, quad_segs=32))
        far = np.clip((K.UJ - u) / 4, 0, 1)
        firm = (1 + (g["tipfirm"] - 1) * (1 - far)).ravel()
        if g["wing"]:                                            # only the tip's true flats (land and rib below, the knob's seat above) are held hard; hollows, saddle and flanks keep their course but not their lumps
            on = lambda k: gaussian_filter((k & (u > K.UJ)) * 1.0, 0.3 / g["grid"])  # noqa: E731
            near = lambda k: gaussian_filter((distance_transform_edt(~(k & (u > K.UJ))) * g["grid"] < g["crest"]) * 1.0, 0.5 / g["grid"])  # noqa: E731      the crest behind the knob, the edge of land and rib: what the tip is known by
            firm = tuple((1 + (1 - far) * (v - 1) + near(k) * (c - v) + on(k) * (max(g["tipfirm"], c) - c)).ravel() for k, c, v in ((lo < 9.04, g["crestfirm"], g["wing"]), (abs(hi - 19) < 0.04, g["topfirm"], g["wingtop"])))
        m = SimpleNamespace(bounds=np.array([[pol.bounds[0], pol.bounds[1], 9], [pol.bounds[2], pol.bounds[3], 23]]))
        foot = (left[..., 1] < 10.0) & (x[:, None] < g["front"] + 1)       # the bolt holder stands here: a true flat
        firm = tuple(np.where(foot.ravel() & (k == 1), np.maximum(f, g["foot"]), f) for k, f in enumerate(firm if isinstance(firm, tuple) else (firm, firm)))
        print("outline", np.round(pol.bounds, 2), "holes", len(pol.interiors), flush=True)
        return m, G.reshape(-1, 2), lo.ravel(), hi.ravel(), np.full(hi.size, 2), hi.shape, pol, firm
    return f


def under(g):
    """The bridge's underside is one flat; the metal behind the window keeps the mount strip's own."""
    def f(xy, lo, hi):
        y, x = abs(xy[:, 1] - B.YM), xy[:, 0]
        t = np.clip((x - g["win_x"]) / (g["front"] - g["tie"] - g["win_x"]), 0, 1)
        z = 17.9 + (g["tie_low"] - 17.9) * t * t * (3 - 2 * t)
        k = (x > B.CUT + 4.5) & (y < 10.5) & np.isfinite(lo)
        lo = np.where(k, z, lo)
        e = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))  # noqa: E731
        return lo - g["heel"] * e((-216.5 - x) / 3.0) * e((x - B.CUT) / 2.4) * e((13.5 - y) / 1.5) * e((y - 8.0) / 2.0) + g["relief"] * np.exp(-((x + 213.8) ** 2 + (y - 12.5) ** 2) / 2 / 1.5**2) + 0.09 * np.exp(-((x + 198.2) ** 2 + (y - 27.3) ** 2) / 2 / 2.0**2), hi      # where the arm leaves the mount every tenth of height counts; no plate stands there; the relief is for the outer plates' front corners, the last term keeps the smoothed underside within the 15 mm stock
    return f


def main(name, **kw):
    Sm.SHAPES[name] = SOLID | dict(given=given(name), last=under(SOLID | kw) if (SOLID | kw)["tie"] else None)
    Sm.main(name, **kw)
