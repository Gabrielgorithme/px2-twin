"""CAD-12 figures from data/cad_snapshots/2026-12-01_asbuilt_3.json (no other input)."""
import json, os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from cad12_geom import loop_points, ROOT
S = json.load(open(os.path.join(ROOT, 'data', 'cad_snapshots', '2026-12-01_asbuilt_3.json')))
OUT = os.path.join(ROOT, 'docs', 'cad', 'CAD-12_figures')

# 1 nut head sections
fig, ax = plt.subplots(1, 2, figsize=(13, 6.5))
secs = {s['y']: s for s in S['nut_head']['sections']}
cols = {0.0: 'tab:red', 1.0: 'tab:orange', 1.49: 'tab:olive', 2.0: 'tab:blue', 3.0: 'tab:purple'}
for a, lim in zip(ax, [None, (-186.8, -178.8, 20.5, 29.5)]):
    for y, c in cols.items():
        for l in secs[y]['loops']:
            p = loop_points(l, 0.005); p = np.vstack([p, p[:1]])
            a.plot(p[:, 0], p[:, 1], color=c, lw=1.2, label='section y %.2f (%.2f mm2)' % (y, secs[y]['area_mm2']) if l['outer'] else None)
    a.plot([-185.9867], [16.0], 'k+', ms=10)
    a.set_aspect('equal'); a.grid(alpha=.3); a.set_xlabel('x_B (mm)'); a.set_ylabel('z_B (mm)')
    if lim:
        a.set_xlim(lim[0], lim[1]); a.set_ylim(lim[2], lim[3]); a.set_title('head: groove r 2.25 (|y| 1.5..2.9), slot floor R 1.5 (|y| < 1.5)')
    else:
        a.set_title('NutV2, exact sections normal to y, Load saved pose'); a.legend(fontsize=8, loc='lower left')
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'nut_head_sections.png'), dpi=130); plt.close(fig)

# 2 section along the three pivot screws (y vs radius)
fig, axs = plt.subplots(1, 3, figsize=(15, 6.5), sharey=True)
pp = S['pivot_pins']
for a, k in zip(axs, ['nut', 'sear', 'trigger']):
    p = pp[k]; sh = p['shank_r1.45_y']; rd = p['reduced_r1.35_y']
    a.fill_between([sh[0], sh[1]], -1.45, 1.45, color='0.55', label='shank r 1.45')
    a.fill_between([rd[0], rd[1]], -1.35, 1.35, color='0.3', label='reduced r 1.35 (thread, assumed)')
    a.fill_between([p['head_underside_y'], p['head_top_y']], -2.75, 2.75, color='0.55')
    for i, b in enumerate(p['bores_along_the_axis']):
        c = 'tab:red' if any(t in b['part'] for t in ('NutV2', 'Sear', 'Trigger')) else ('tab:green' if b['r'] < 1.4 else 'tab:blue')
        for sgn in (1, -1):
            a.fill_between([b['y'][0], b['y'][1]], sgn * b['r'], sgn * (b['r'] + 1.2), color=c, alpha=.6)
        a.text(np.mean(b['y']), b['r'] + 1.4 + 0.5 * (i % 2), b['part'].replace('SliderBody_', 'SB_').replace('MirrorSB', 'M'), rotation=90, fontsize=7, ha='center', va='bottom')
    for r in p['y_overlap_plate_and_moving_part']['rows']:
        y0 = max(r['plate_bore_y'][0], r['moving_bore_y'][0]); y1 = min(r['plate_bore_y'][1], r['moving_bore_y'][1])
        a.axvspan(y0, y1, color='k', alpha=.12, hatch='xx', fill=False)
        a.text((y0 + y1) / 2, -4.6, 'P2 overlap\n%.2f mm\n(pre-CAD-03)' % r['y_overlap_mm'], fontsize=7, ha='center', va='top')
    a.axvline(p['tip_y'], color='k', ls=':', lw=1)
    a.set_title('%s pivot, %s, axis B%s' % (k, p['screw'], p['axis_B_xz']), fontsize=9)
    a.set_xlabel('y_B (mm)'); a.grid(alpha=.3); a.set_xlim(-13.5, 16)
axs[0].set_ylabel('radius from the screw axis (mm)'); axs[0].legend(fontsize=8, loc='lower left')
fig.suptitle('Section through the pivot screws, CAD as read BEFORE CAD-03: red = moving part, blue = d3.0 plate hole, green = d2.5 hole (MirrorSliderBody_OutPlateV2); the tip (dotted) stops at y -10.5.\n'
             'Hatched = MidPlateV2 (|y| 3.5..5.5) and sear / trigger occupying the same y: the P2 interference, not a bearing. CAD-03 moved that plate face to |y| 5.5', fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'pivot_screws_section.png'), dpi=130); plt.close(fig)
print('ok')
