"""TENS-TOPO: the held tip (tipkept.py) and the optimiser's arm behind it as two smooth height surfaces in one outline, made solid by smooth.py. Called by tipkept."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import smooth as Sm
from docs.tens_topo.whole import tipkept as K
from docs.tens_topo.whole import wholeopt as O

SOLID = dict(whole=1, clear=True, seat=11.0, pitch=1.5, fine=(0.45, ((-208.0, -181.0),), ((20.0, 49.0), (-49.1, -20.1))), lam=0.6, lam_top=0.3, edge=0.7, rim=1.8, steep=8.0, fair=0.05, root=0.0, tipfirm=20000.0, flank=5.0, gap=0.05, up=0.7, front=-201.4, y_up=10.1, lean=1.6, corner=11.0, bevel=1.05, beside=0.05, waist=12.0, shoulder=6.0)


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
        pad = lambda v: np.pad(v, ((0, 0), (len(a[1]) - 1, 0)), "reflect")[:, : 2 * len(a[1])]  # noqa: E731,F841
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
        hi, lo = (v + soft * (gaussian_filter(v, 1.3 / g["grid"]) - v) for v in (hi, lo))
        hi, lo = np.minimum(hi, 23.0), np.maximum(lo, np.where(left[..., 1] < 12.6, np.maximum(lin(q["low"]), 9.0), 9.0))
        s = np.clip((left[..., 1] - g["y_up"]) / 4, 0, 1)                # outside the bolt holder's foot the arm's top is 0.7 higher, as on `tie` and where Fusion's tip ends
        hi = hi + g["up"] * s * s * (3 - 2 * s) * np.clip((hi - 21.5) / 1.5, 0, 1)
        u, th, tl, wide = K.read(left)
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
        far = np.clip((K.UJ - u) / 4, 0, 1)
        firm = (1 + (g["tipfirm"] - 1) * (1 - far)).ravel()
        m = SimpleNamespace(bounds=np.array([[pol.bounds[0], pol.bounds[1], 9], [pol.bounds[2], pol.bounds[3], 23]]))
        print("outline", np.round(pol.bounds, 2), "holes", len(pol.interiors), flush=True)
        return m, G.reshape(-1, 2), lo.ravel(), hi.ravel(), np.full(hi.size, 2), hi.shape, pol, firm
    return f


def main(name, **kw):
    Sm.SHAPES[name] = SOLID | dict(given=given(name))
    Sm.main(name, **kw)
