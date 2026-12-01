import pickle, json
from load import *
from envelope import *
from main import SW, CADMOV
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.plotting import plot_polygon
from shapely.geometry import shape, LineString
CC = pickle.load(open('carriers.pkl', 'rb')); C = CC['C']
fig, ax = plt.subplots(figsize=(15, 10.5))
plot_polygon(STAT_BAND, ax=ax, add_points=False, facecolor='0.55', edgecolor='k', lw=0.3, label='static parts at z 18.25-23.0 (Load)')
for f in (lambda g: g, mirror):
    plot_polygon(f(SW['cad']['limb']).union(f(SW['today']['limb'])), ax=ax, add_points=False, facecolor='g', alpha=0.10, lw=0)
    plot_polygon(f(SW['cad']['cam']).union(f(SW['today']['cam'])).union(f(SW['cad']['tipb'])).union(f(SW['today']['tipb'])), ax=ax, add_points=False, facecolor='orange', alpha=0.45, lw=0)
plot_polygon(CADMOV, ax=ax, add_points=False, facecolor='orange', alpha=0.45, lw=0)
plot_polygon(CC['post'], ax=ax, add_points=False, facecolor='none', edgecolor='b', lw=1.0, ls='--')
cols = dict(Tensioner='red', Body='blue', Between='green')
for k, v in C.items():
    g = shape(v.get('post_centre_region_new_hole') or v.get('post_centre_region'))
    if g.is_empty: continue
    c = [cc for kk, cc in cols.items() if k.startswith(kk)]
    if c: plot_polygon(g, ax=ax, add_points=False, facecolor=c[0], alpha=0.30, lw=0.5, edgecolor=c[0])
# cables at full draw
for case, p, col in [('cad', (-188.187, 27.677), 'k'), ('maxenergy_-165_-15', (-165, -15), 'r'), ('maxfill_-115_45', (-115, 45), 'm'), ('hand_-95_75', (-95, 75), 'c'), ('whatif12_-95_60', (-95, 60), 'y')]:
    for s in (S[case]['points'][-1], S[case]['brace']):
        ax.plot([s['st'][0], p[0]], [s['st'][1], p[1]], '-', color=col, lw=1.2)
        ax.plot([s['st'][0], p[0]], [-s['st'][1], -p[1]], ':', color=col, lw=0.8)
    ax.plot(*p, 'o', mfc='none', mec=col, ms=9); ax.annotate(f'{case}\nB({p[0]:g},{p[1]:g})', p, fontsize=7, xytext=(4, 4), textcoords='offset points')
ax.plot(-165, 22.5, 'r*', ms=10); ax.annotate('nearest clean for (-165,-15): (-165, 22.5)', (-165, 22.5), fontsize=7, xytext=(4, -10), textcoords='offset points')
ax.set_aspect('equal'); ax.set_xlim(-355, 20); ax.set_ylim(-135, 135); ax.grid(lw=0.3)
ax.set_xlabel('x_B (mm, + forward)'); ax.set_ylabel('y_B (mm, + LeftCam side)')
ax.set_title('PX2 cable-post envelope, top view, frame B (geometry read from the CAD export 2026-11-30_v1; sweeps simulated by draw_force)\n'
  'grey: static parts at cable-post height z 18.25-23.0 | orange: cam + tip-clamp sweep at that height | green: limb sweep (limbs at z<=16.8, >=30.0)\n'
  'blue dashed: free for a post centre (R 8.0) | red: Tensioner ears as drawn | blue: outboard of body plates (new bracket) | green fill: between the limbs (new bracket)\n'
  'lines: cable at full draw and at brace, solid +Y, dotted mirror', fontsize=8)
fig.savefig('anchor_envelope_top.png', dpi=110, bbox_inches='tight')
