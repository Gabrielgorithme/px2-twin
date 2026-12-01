import json, re, numpy as np, math
from load import *
from anchors import cable
from shapely.geometry import Point, LineString
from shapely.prepared import prep
ZG = np.round(np.arange(-20, 65.01, 0.5), 2)
poses = {'Load': ((-69.259, 47.317), 79.92116831202642, 21.18), 'Preload': ((-68.255, 115.513), -132.07887386294456, 21.30)}
knob = np.array([-188.187, 27.677])
out = {}
for cfg, (ax, phi, zt) in poses.items():
    t = np.array(cable(ax, phi, knob)); d = knob - t; Lt = np.linalg.norm(d)
    samples = [t + d * f for f in np.linspace(0.02, (Lt - 9.0) / Lt, 40)]
    line = LineString([tuple(t), tuple(knob)])
    near = {}
    for n in parts(cfg):
        if re.search(r'SecondaryString|CableKnob|M6x16 Countersunk', n): continue
        w = world(n, cfg); ww = w.reshape(-1, 3)
        if LineString([tuple(t), tuple(samples[-1])]).distance(Point(ww[:, 0].mean(), ww[:, 1].mean())) > 120: continue
        a, b = ww[:, 2].min(), ww[:, 2].max()
        for z in ZG:
            if not (a <= z <= b): continue
            g = section(w, z).buffer(0)
            if g.is_empty: continue
            pg = prep(g.buffer(1.5))
            for i, s in enumerate(samples):
                if pg.contains(Point(*s)):
                    zc = zt + (19.99 - zt) * (i / (len(samples) - 1)) * ((Lt - 9) / Lt)
                    key = n.split('/')[-1]
                    e = near.setdefault(key, dict(z=[99, -99], x=[999, -999], zc=round(zc, 2)))
                    e['z'] = [min(e['z'][0], float(z)), max(e['z'][1], float(z))]; e['x'] = [min(e['x'][0], round(s[0], 1)), max(e['x'][1], round(s[0], 1))]
    rows = {}
    for k, e in near.items():
        below = e['z'][1] < 21; gap = round((19.99 - 1.5) - e['z'][1], 2) if below else round(e['z'][0] - (zt + 1.5), 2)
        rows[k] = dict(z_material=e['z'], x_along_cable=e['x'], side='below' if below else 'above', z_gap_to_cable_mm_approx=gap)
    out[cfg] = dict(tangent_on_cam=[round(t[0], 2), round(t[1], 2)], length_to_knob_centre=round(Lt, 2), parts_within_1p5_in_xy=rows)
    print(cfg, out[cfg]['tangent_on_cam'], round(Lt, 2)); [print('  ', k, v) for k, v in sorted(rows.items(), key=lambda kv: kv[1]['x_along_cable'][0])]
json.dump(out, open('passes.json', 'w'), indent=1)
