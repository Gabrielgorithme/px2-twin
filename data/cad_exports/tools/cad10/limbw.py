import json, re, numpy as np
from load import *
from shapely.geometry import box
from shapely.ops import unary_union
out = {}
for cfg, limbs in (('Load', ['A. Riser-1/25mm Limb-1', 'A. Riser-1/25mm Limb-2']), ('Preload', ['A. Riser-1/25mm Limb Preload-1', 'A. Riser-1/25mm Limb Preload-3'])):
    others = [n for n in parts(cfg) if 'String' not in n]
    W = {n: world(n, cfg) for n in others}
    Wz = {n: (W[n][:, :, 2].min(), W[n][:, :, 2].max()) for n in others}
    for L in limbs:
        tri = W[L]; zlo, zhi = Wz[L]; foot = section(tri, (zlo + zhi) / 2).buffer(-0.05)
        res = {}
        for dirn, zs in (('up', np.arange(zhi + 0.1, zhi + 15.01, 0.1)), ('down', np.arange(zlo - 0.1, zlo - 15.01, -0.1))):
            first = {}
            for z in zs:
                for n in others:
                    if n == L or n in first or not (Wz[n][0] <= z <= Wz[n][1]): continue
                    g = section(W[n], z).buffer(0)
                    if g.is_empty: continue
                    ii = g.intersection(foot)
                    if ii.area > 0.02:
                        first[n] = dict(z=round(float(z), 2), room_mm=round(abs(float(z) - (zhi if dirn == 'up' else zlo)), 2), x=[round(ii.bounds[0], 1), round(ii.bounds[2], 1)])
            res[dirn] = dict(sorted(first.items(), key=lambda kv: kv[1]['room_mm']))
        out[f'{cfg}:{L}'] = dict(z=[round(zlo, 2), round(zhi, 2)], **res)
        print(cfg, L, round(zlo, 2), round(zhi, 2))
        for d in ('up', 'down'):
            for n, v in list(res[d].items())[:8]: print('   ', d, n.split('/')[-1], v)
json.dump(out, open('limbw.json', 'w'), indent=1)
