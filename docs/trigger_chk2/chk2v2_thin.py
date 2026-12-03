"""TRIG-CHK2 (second pass): sections under 2.0 mm of the real part bodies on TRIG-FIX's layout.

Bodies (frame B, mm), from docs/trigger_fix/trigfix_spec.json regenerated with trigger_v3:
  nut 7075-T6   : TRIG-FIX nut outline minus the insert + bond lines + hook gap (the FE geometry of
                  chk2v2_peel_nut.py, t 0.05) minus the bore Ø3.05 (R11 basis)
  sear 4140     : centre plate (with the Ø2 axle hole) and cheeks (with the Ø3 nose-dowel hole, Ø1.5 lock-pin hole),
                  each minus the Ø3.0 bore
  trigger 7075  : generated union minus the release block (pocket) minus the Ø3.0 bore
Local thickness on a 0.02 mm raster: a point's thickness is the diameter of the largest disc inside the body that
contains it (opening by discs r = 0.02 .. 1.0 mm). Every connected region thinner than 2.0 mm is listed (area >=
0.02 mm2) with its least thickness and where it is; whether it carries load is judged in the handoff.

    python docs/trigger_chk2/chk2v2_thin.py      -> docs/trigger_chk2/chk2v2_thin.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from shapely.geometry import Point, Polygon
from shapely import contains_xy

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
OUT = HERE / "chk2v2_thin.json"
PX = 0.02


def gen():
    from px2_twin.sims.latch_contact import trigger_v3 as G
    spec = json.loads(SPEC.read_text())
    store = {}
    o_t, o_s = G._trigger, G._sear

    def wt(p, L, cad, sb):
        trig, f = o_t(p, L, cad, sb)
        store["blade"], store["trig"] = L["_trig_blade"], trig
        return trig, f

    def ws(p, L):
        r = o_s(p, L)
        store["centre"], store["cheek"], store["L"] = L["_sear_centre"], L["_sear_cheek"], L
        return r
    G._trigger, G._sear = wt, ws
    try:
        G.generate(spec["parameters"])
    finally:
        G._trigger, G._sear = o_t, o_s
    return spec, store


def raster(poly_fn, bounds):
    x0, z0, x1, z1 = bounds
    xs = np.arange(x0, x1, PX) + PX / 2
    zs = np.arange(z0, z1, PX) + PX / 2
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    return xs, zs, poly_fn(X, Z)


def local_thickness(mask):
    edt = ndimage.distance_transform_edt(mask) * PX
    th = np.zeros(mask.shape)
    for r in np.arange(PX, 1.0 + 1e-9, PX):
        core = edt >= r
        if not core.any():
            break
        d = ndimage.distance_transform_edt(~core) * PX
        th[(d <= r) & mask] = 2 * r
    return th


def regions(name, mask, xs, zs, limit=2.0):
    th = local_thickness(mask)
    thin = mask & (th < limit - 1e-9)
    lab, n = ndimage.label(thin)
    out = []
    for k in range(1, n + 1):
        m = lab == k
        area = m.sum() * PX * PX
        if area < 0.02:
            continue
        i, j = np.where(m)
        kmin = np.argmin(th[m])
        out.append({"part": name, "least_mm": round(float(th[m][kmin]), 2), "area_mm2": round(float(area), 3),
                    "at_B": [round(float(xs[i[kmin]]), 2), round(float(zs[j[kmin]]), 2)],
                    "bbox_B": [round(float(xs[i.min()]), 2), round(float(zs[j.min()]), 2),
                               round(float(xs[i.max()]), 2), round(float(zs[j.max()]), 2)]})
    return sorted(out, key=lambda r: r["least_mm"])


def main():
    import chk2v2_peel_nut as H
    spec, st = gen()
    res = {}
    # ---- nut
    piv = np.array(spec["pivots_B"]["nut"])
    nutB = Polygon([tuple(piv + q) for q in spec["profiles_rel_B"]["nut"]]).buffer(0)
    M = H.HookModel.__new__(H.HookModel)
    M.t, M.t2, M.tw, M.t_h, M.walls, M.hook = 0.05, 0.05, 0.05, 0.02, "free", "bonded"
    from shapely.prepared import prep
    M.nut = prep(H.nut_local())
    P = H.P

    def nut_fn(X, Z):
        v0, v1 = X - P.C_NS[0], Z - P.C_NS[1]
        s = v0 * P.T_OUT[0] + v1 * P.T_OUT[1]
        z = -(v0 * P.D_NS[0] + v1 * P.D_NS[1])
        inside = contains_xy(nutB, X, Z)
        near = inside & (s > -4.6) & (s < 1.6) & (z > -1.0) & (z < 1.6)
        out = inside.copy()
        for a, b in zip(*np.where(near)):
            out[a, b] = M.mat(s[a, b], z[a, b])[0] == 3
        out &= (X - piv[0]) ** 2 + (Z - piv[1]) ** 2 > 1.525 ** 2
        return out
    b = nutB.bounds
    xs, zs, m = raster(nut_fn, (b[0] - 0.1, b[1] - 0.1, b[2] + 0.1, b[3] + 0.1))
    res["nut_7075"] = regions("nut 7075", m, xs, zs)
    # ---- sear
    L = st["L"]
    S = np.asarray(L["S"])
    for nm, poly, holes in (("sear centre plate 4140", st["centre"], [(L["P_t"], 1.0)]),
                            ("sear cheek 4140", st["cheek"], [(L["P_n"], 1.5)] +
                             ([(L["_sear_lock_pin"], 0.75)] if "_sear_lock_pin" in L else []))):
        g = poly.difference(Point(*S).buffer(1.5, quad_segs=64))
        for c, r in holes:
            g = g.difference(Point(*c).buffer(r, quad_segs=64))
        b = g.bounds
        xs, zs, m = raster(lambda X, Z, g=g: contains_xy(g, X, Z), (b[0] - 0.1, b[1] - 0.1, b[2] + 0.1, b[3] + 0.1))
        res[nm] = regions(nm, m, xs, zs)
    # ---- trigger
    T = np.array(spec["pivots_B"]["trigger"])
    body = st["trig"].difference(st["blade"].buffer(1e-6)).difference(Point(*T).buffer(1.5, quad_segs=64))
    b = body.bounds
    xs, zs, m = raster(lambda X, Z: contains_xy(body, X, Z), (b[0] - 0.1, b[1] - 0.1, b[2] + 0.1, b[3] + 0.1))
    res["trigger_7075"] = regions("trigger 7075", m, xs, zs)
    res["features_B"] = {"sear_pivot": S.round(4).tolist(), "roller_axle": np.round(L["P_t"], 4).tolist(),
                         "nose_dowel": np.round(L["P_n"], 4).tolist(),
                         "lock_pin": np.round(L.get("_sear_lock_pin", [0, 0]), 4).tolist(),
                         "nut_pivot": piv.tolist(), "trigger_pivot": T.tolist()}
    OUT.write_text(json.dumps({"doc": __doc__.split("\n\n")[0], "px_mm": PX, **res}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")
    for k, v in res.items():
        print(k)
        for r in (v if isinstance(v, list) else [v]):
            print("  ", r)


if __name__ == "__main__":
    main()
