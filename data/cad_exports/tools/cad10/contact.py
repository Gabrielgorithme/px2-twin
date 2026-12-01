import json, re, numpy as np
from load import *
HOLD = re.compile(r'CylLimbRetainer|LimbCushion|LimbHolder|LimbClamp|ExtLimbClamp|LimbClampSpacer|Riser(Left|Right)|RiserClamp')
out = {}
for cfg, limbs in (('Load', ['A. Riser-1/25mm Limb-1', 'A. Riser-1/25mm Limb-2', 'A. Riser-1/25mm Limb-3', 'A. Riser-1/25mm Limb-4']),):
    for L in limbs:
        tri = world(L, cfg); zlo, zhi = tri[:, :, 2].min(), tri[:, :, 2].max(); foot = section(tri, (zlo + zhi) / 2)
        sgn = 1 if foot.centroid.y > 0 else -1
        res = {}
        for n in parts(cfg):
            if not HOLD.search(n): continue
            w = world(n, cfg); a, b = w[:, :, 2].min(), w[:, :, 2].max()
            if b < zlo - 1 or a > zhi + 1: continue
            g0 = section(w, (max(a, zlo) + min(b, zhi)) / 2)
            if g0.is_empty or g0.distance(foot) > 0.3 or (g0.centroid.y * sgn < 0): continue
            zz = [z for z in np.arange(max(a, zlo) + 0.05, min(b, zhi), 0.1) if section(w, z).distance(foot) <= 0.3]
            if zz: res[n.split('/')[-1]] = dict(contact_z=[round(min(zz) - 0.05, 2), round(max(zz) + 0.05, 2)], part_z=[round(a, 2), round(b, 2)], contact_len=round(max(zz) - min(zz) + 0.1, 2))
        out[L.split('/')[-1]] = dict(z=[round(zlo, 2), round(zhi, 2)], holders=res)
        print(L, round(zlo, 2), round(zhi, 2)); [print('   ', k, v) for k, v in res.items()]
json.dump(out, open('contact.json', 'w'), indent=1)
