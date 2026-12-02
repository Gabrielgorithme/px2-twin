"""CAD-12: build data/cad_snapshots/2026-12-01_asbuilt_3.json from the committed raw reads.

Inputs (committed only):
  data/cad_exports/2026-12-01_CAD-12_raw/part_*.json, deps.json, trigger_sections_extra.json
      (SolidWorks reads of 2026-12-01, part documents opened alone and read-only)
  data/cad_exports/2026-11-30_v1/transforms.json and meshes/ (CAD-01, Load pose)
  data/cad_exports/2026-12-01_CAD-02_raw/raw_mates_load.json (CAD-02 mate read)
  data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02, merged: cited, not edited)
Exit 1 if a self-check fails.

Outward normals: the raw field `n_out` written by sw_reads_cad12.py is WRONG (it assumed
FaceInSurfaceSense True means the face normal equals the surface normal). The CAD-01
meshes show the opposite on every planar face read here; this builder uses
outward = -n_raw if sense else +n_raw and checks it face by face against the mesh.
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cad12_geom import *  # noqa
from cad12_geom import _TR

OUTF = os.path.join(ROOT, 'data', 'cad_snapshots', '2026-12-01_asbuilt_3.json')
S2 = json.load(open(os.path.join(ROOT, 'data', 'cad_snapshots', '2026-12-01_asbuilt.json')))
MATES = json.load(open(os.path.join(ROOT, 'data', 'cad_exports', '2026-12-01_CAD-02_raw', 'raw_mates_load.json')))
DEPS = json.load(open(os.path.join(RAW, 'deps.json')))
EXTRA = json.load(open(os.path.join(RAW, 'trigger_sections_extra.json')))
CHECKS = []


def check(name, ok, detail):
    CHECKS.append({'name': name, 'pass': bool(ok), 'detail': detail})


def join_gaps(loop):
    """(max gap where both segments are analytic, max gap where one is a spline/polyline)."""
    segs = loop['segments']; a = [0.0]; n = [0.0]
    for i, g in enumerate(loop['closure_gaps_mm']):
        nx = segs[(i + 1) % len(segs)]
        (a if segs[i]['type'] in ('line', 'arc') and nx['type'] in ('line', 'arc') else n).append(g)
    return max(a), max(n)


def loop_check(name, l):
    ga, gn = join_gaps(l)
    check(name + '_analytic_joins', ga < 1e-4, {'analytic_join_max_gap': ga, 'spline_join_max_gap_reported_not_checked': gn})
    TOL_GAPS.append({'loop': name, 'analytic_join_max_gap_mm': ga, 'spline_join_max_gap_mm': gn})


TOL_GAPS = []


def loops_area(L):
    from shapely.geometry import Polygon
    a = 0.0
    for l in L:
        pg = Polygon(loop_points(l, 0.002))
        a += abs(pg.area) * (1 if l['outer'] else -1)
    return a


AREA_ROWS = []


def area_check(name, L, exact):
    a = loops_area(L)
    AREA_ROWS.append({'face': name, 'loops_area_mm2': round(a, 4), 'face_area_mm2': round(exact, 4)})
    check('loops_area_equals_face_area_' + name, abs(a - exact) < 0.01 + 1e-4 * exact, {'loops': round(a, 4), 'face': round(exact, 4)})


def dimv(o, name, ang=False):
    for k, v in o['dims'].items():
        if k.startswith(name + '@') or k == name:
            return round(math.degrees(v['v_si']), 4) if ang else round(v['v_si'] * 1000, 4)
    raise KeyError(name)


def out_sign(f):
    return -1 if f['sense'] else 1


def n_out_B(comp, f, tr=None):
    return Vd(comp, np.array(f['n_raw']) * out_sign(f), tr)


# ---------------------------------------------------------------- outward normal check
NORMAL_PARTS = [('NutV2', 'NutV2-1'), ('Sear', 'Sear-1'), ('TriggerLeft', 'TriggerLeft-1'), ('TriggerRight', 'TriggerRight-1'),
                ('TriggerSpringSupport', 'TriggerSpringSupport-1'), ('2x1 Oblong Slider Trimmed', '2x1 Oblong Slider Trimmed-1'),
                ('Mirror2x1 Oblong Slider Trimmed', 'Mirror2x1 Oblong Slider Trimmed-2'), ('M3x35-23', 'M3x35-23-1')]
nstat = {}
for tag, comp in NORMAL_PARTS:
    o = part(tag); agree = dis = none = 0
    for f in o['bodies'][0]['faces']:
        if f['type'] != 'plane':
            continue
        s, n = mesh_sign(comp, f)
        if s == 0:
            none += 1
        elif s == out_sign(f):
            agree += 1
        else:
            dis += 1
    nstat[tag] = {'planar_faces_agree_with_mesh': agree, 'disagree': dis, 'no_mesh_triangle_found': none}
check('outward_normals_rule_agrees_with_CAD01_mesh_on_every_planar_face',
      all(v['disagree'] == 0 and v['no_mesh_triangle_found'] == 0 for v in nstat.values()), nstat)


# ---------------------------------------------------------------- face naming helpers
def side_face_of(comp, o, s, tr=None):
    """names the non-y face a y-face outline segment lies on (both end points and the mid point)."""
    pts = [np.array(s['p0']), np.array(s['p1'])] + ([np.array(s['pm'])] if 'pm' in s else [])
    for i, f in enumerate(o['bodies'][0]['faces']):
        if is_y_face(comp, f, tr):
            continue
        ok = True
        for q in pts:
            if f['type'] == 'plane':
                n = Vd(comp, f['n_raw'], tr); p = P(comp, f['p'], tr)
                d = abs((q[0] - p[0]) * n[0] + (q[1] - p[2]) * n[2])
                ok &= d < 2e-4 and abs(n[1]) < 1e-9
            elif f['type'] in ('cyl',):
                a = Vd(comp, f['ax'], tr); c = P(comp, f['o'], tr)
                if abs(abs(a[1]) - 1) > 1e-9:
                    ok = False; break
                ok &= abs(math.hypot(q[0] - c[0], q[1] - c[2]) - f['r']) < 2e-4
            else:
                ok = False
            if not ok:
                break
        if ok:
            nB = n_out_B(comp, f, tr) if f['type'] == 'plane' else None
            d = {'face_index': i, 'feature': f['feature'], 'surface': f['type']}
            if nB is not None:
                d['outward_normal_B'] = r4(nB)
            else:
                c = P(comp, f['o'], tr)
                d['axis_B_xz'] = r4(c[[0, 2]]); d['r'] = round(f['r'], 4)
                # convex (material inside the cylinder) or concave: test the mid point of the
                # y-face loop direction is not available here; use the mesh normal at the face
                d['convex'] = convex_cyl(comp, f, tr)
            return d
    return None


def convex_cyl(comp, f, tr=None):
    """True if the cylinder face is convex (outward normal points away from the axis), from the mesh."""
    m = mesh(comp)
    o = np.array(f['o']); a = np.array(f['ax']); r = f['r']
    box = np.array(f['box']).reshape(2, 3)
    C = m.triangles_center
    v = C - o; along = v @ a; radial = v - np.outer(along, a); rd = np.linalg.norm(radial, axis=1)
    inb = ((C >= box[0] - 2e-3) & (C <= box[1] + 2e-3)).all(axis=1)
    sel = inb & (np.abs(rd - r) < 0.05 * r + 0.01)
    if not sel.any():
        return None
    dots = np.einsum('ij,ij->i', m.face_normals[sel], radial[sel] / rd[sel, None])
    return bool(np.median(dots) > 0)


def y_layers(tag, comp, tr=None, name_faces=True):
    o = part(tag); out = []
    for i, f in enumerate(o['bodies'][0]['faces']):
        if not is_y_face(comp, f, tr):
            continue
        L = loops_B(comp, f, tr)
        for l in L:
            l['closure_gaps_mm'] = [round(g, 6) for g in loop_gaps(l)]
            if name_faces:
                for s in l['segments']:
                    s['on_face'] = side_face_of(comp, o, s, tr)
        if tr is None:
            area_check('%s_face%d_y%.3f' % (comp, i, face_y(comp, f, tr)), L, f['area'])
        out.append({'y': round(face_y(comp, f, tr), 4), 'outward_normal_y': int(round(n_out_B(comp, f, tr)[1])),
                    'feature': f['feature'], 'area_mm2': round(f['area'], 4), 'face_index': i, 'loops': L})
    return sorted(out, key=lambda d: (d['y'], -d['area_mm2']))


def outer(layer):
    return [l for l in layer['loops'] if l['outer']][0]


# ================================================================ 1 closer bushing
FD = S2['full_draw_pose']['transforms']
bush = {}
for tag, comp in [('2x1 Oblong Slider Trimmed', '2x1 Oblong Slider Trimmed-1'), ('Mirror2x1 Oblong Slider Trimmed', 'Mirror2x1 Oblong Slider Trimmed-2')]:
    o = part(tag)
    ent = {'part_file': tag, 'dimensions': {k.split('@')[0] + '@' + k.split('@')[1]: (round(v['v_si'] * 1000, 4)) for k, v in o['dims'].items()}}
    for pose, tr in [('stow_saved_Load', None), ('full_draw_offline_CAD02', FD.get('A. Slider-1/' + comp))]:
        if pose != 'stow_saved_Load' and tr is None:
            ent[pose] = 'no transform in CAD-02 full_draw_pose'; continue
        lay = y_layers(tag, comp, tr)
        ys = [l['y'] for l in lay]
        ent[pose] = {'y_band': [min(ys), max(ys)], 'layers': lay,
                     'transform': tr if tr else {'R_rowvec': list(RT(comp)[0].ravel()), 'T_mm': list(RT(comp)[1])}}
    mm = [m for m in MATES['A. Slider-1']['mates'] if any(comp == e['comp'] for e in m['ents'])]
    ent['mates_A_Slider'] = [{'name': m['name'], 'type': m['type_name'], 'align': m['align'], 'suppressed': m['suppressed'], 'error': m['error'],
                              'entities': [{'comp': e['comp'], 'etype': e['etype'], 'params_A_Slider_frame': e['params']} for e in m['ents']]} for m in mm]
    bush[comp] = ent
p14 = [m for m in MATES['A. Slider-1']['mates'] if m['name'] == 'Parallel14'][0]
bush['angle_set_by'] = {'mate': 'Parallel14 (A. Slider), MateParallel, align %d, error %d' % (p14['align'], p14['error']),
                        'what': 'a planar face of 2x1 Oblong Slider Trimmed-1 (normal -z in A. Slider) is kept parallel to a plane of the A. Slider assembly (normal +z): the bushing cannot turn about its dowel; it keeps the same angle to the slider body in every pose',
                        'provenance': 'CAD (CAD-02 mate read raw_mates_load.json, not read again)'}
bush['full_draw_note'] = S2['full_draw_pose'].get('closer_bushing_warning')
bush['provenance'] = 'CAD: faces and edges of the part documents (read 2026-12-01), placed with the CAD-01 Load transform (stow, saved pose) and the CAD-02 offline full-draw transform (not a SolidWorks solve)'
lay0 = bush['2x1 Oblong Slider Trimmed-1']['stow_saved_Load']['layers']
check('bushing_y_band_2.5_to_7.5', abs(min(l['y'] for l in lay0) - 2.5) < 1e-4 and abs(max(l['y'] for l in lay0) - 7.5) < 1e-4,
      [l['y'] for l in lay0])

# ================================================================ 3 pins and screws at the pivots
scr = part('M3x35-23'); m35 = part('M3x35')
head_t = dimv(scr, 'D4@Sketch1'); L_under = dimv(scr, 'D3@Sketch1'); shank_L = dimv(scr, 'D5@Sketch1')
r_head = dimv(scr, 'D1@Sketch1'); r_shank = dimv(scr, 'D2@Sketch1')
cyls = sorted([f for f in scr['bodies'][0]['faces'] if f['type'] == 'cyl'], key=lambda f: -f['r'])
r_thread = round(cyls[2]['r'], 4)
check('screw_three_cylinders_r_2.75_1.45_1.35', [round(c['r'], 4) for c in cyls] == [2.75, 1.45, 1.35], [round(c['r'], 4) for c in cyls])
check('screw_D3_equals_shank_plus_reduced_length', abs((cyls[1]['box'][5] - cyls[1]['box'][2]) + (cyls[2]['box'][5] - cyls[2]['box'][2]) - L_under) < 1e-4,
      'shank %.4f + reduced %.4f vs D3 %.4f' % (cyls[1]['box'][5] - cyls[1]['box'][2], cyls[2]['box'][5] - cyls[2]['box'][2], L_under))
pivots = {'nut': ('M3x35-23-1', [('NutV2', 'NutV2-1')]), 'sear': ('M3x35-23-2', [('Sear', 'Sear-1')]),
          'trigger': ('M3x35-23-3', [('TriggerLeft', 'TriggerLeft-1'), ('TriggerRight', 'TriggerRight-1')])}
PLATES = [('SliderBody_OutPlateV2', 'SliderBody_OutPlateV2-1'), ('SliderBody_MidPlate2', 'SliderBody_MidPlate2-1'),
          ('SliderBody_MidPlateV2', 'SliderBody_MidPlateV2-1'), ('MirrorSliderBody_MidPlateV2', 'MirrorSliderBody_MidPlateV2-2'),
          ('SliderBody_MidPlate2', 'SliderBody_MidPlate2-2'), ('MirrorSliderBody_OutPlateV2', 'MirrorSliderBody_OutPlateV2-2')]


def bores_on_axis(tag, comp, x, z, rmax=3.0):
    o = part(tag); res = []
    for f in o['bodies'][0]['faces']:
        if f['type'] != 'cyl' or f['r'] > rmax:
            continue
        c = P(comp, f['o']); a = Vd(comp, f['ax'])
        if abs(abs(a[1]) - 1) > 1e-6 or math.hypot(c[0] - x, c[2] - z) > 0.01:
            continue
        b = np.array(f['box']).reshape(2, 3); y0 = P(comp, b[0])[1]; y1 = P(comp, b[1])[1]
        full = abs(f['area'] - 2 * math.pi * f['r'] * abs(y1 - y0)) < 1e-3
        cvx = convex_cyl(comp, f)
        res.append({'part': comp, 'feature': f['feature'], 'r': round(f['r'], 4), 'y': [round(min(y0, y1), 4), round(max(y0, y1), 4)],
                    'full_circle': bool(full), 'concave': None if cvx is None else (not cvx),
                    'swept_deg': round(math.degrees(f['area'] / (f['r'] * abs(y1 - y0))), 2) if abs(y1 - y0) > 0 else None,
                    'axis_offset_mm': round(math.hypot(c[0] - x, c[2] - z), 5)})
    return res


def is_bore(b):
    """A bore the screw can bear in: a full 360 deg concave cylinder (concavity from the CAD-01 mesh normals)."""
    return b['full_circle'] and b['concave'] is True


def not_bore_nature(b):
    if b['concave'] is False:
        return 'convex cylinder (outward normal away from the axis, CAD-01 mesh): an outside surface of the part around the pivot, %.1f deg, not a hole' % b['swept_deg']
    if not b['full_circle']:
        return 'concave partial arc of %.1f deg (relief or corner around the axis), not a full bore' % b['swept_deg']
    return 'concavity not resolved from the mesh'


pins = {}
for k, (sc, movers) in pivots.items():
    R, T = RT(sc)
    ax = Vd(sc, [0, 0, 1]); top = P(sc, [0, 0, 0]); under = P(sc, [0, 0, -head_t])
    y_head_under = float(under[1]); y_shank_end = float(P(sc, [0, 0, -head_t - shank_L])[1]); y_tip = float(P(sc, [0, 0, -head_t - L_under])[1])
    x, z = float(top[0]), float(top[2])
    seq = []; others = []
    for tag, comp in PLATES + movers:
        for b in bores_on_axis(tag, comp, x, z):
            if not is_bore(b):
                b['nature'] = not_bore_nature(b)
                others.append(b)
                continue
            ylo, yhi = b['y']
            on_shank = max(0.0, min(yhi, y_head_under) - max(ylo, y_shank_end))
            on_red = max(0.0, min(yhi, y_shank_end) - max(ylo, y_tip))
            b['length_on_shank_r1.45_mm'] = round(on_shank, 4); b['length_on_reduced_r1.35_mm'] = round(on_red, 4)
            b['radial_clearance_on_shank_mm'] = round(b['r'] - r_shank, 4) if on_shank > 0 else None
            b['radial_clearance_on_reduced_mm'] = round(b['r'] - r_thread, 4) if on_red > 0 else None
            b['beyond_the_screw_tip'] = bool(ylo >= y_tip - 1e-6 and yhi <= y_tip + 1e-6) or bool(yhi <= y_tip + 1e-6)
            seq.append(b)
    seq.sort(key=lambda b: -b['y'][1]); others.sort(key=lambda b: -b['y'][1])
    mover_names = [c for _, c in movers]
    p2 = []
    for pb in [b for b in seq if b['part'] not in mover_names]:
        for mb in [b for b in seq if b['part'] in mover_names]:
            ov = min(pb['y'][1], mb['y'][1]) - max(pb['y'][0], mb['y'][0])
            if ov > 1e-6:
                p2.append({'plate': pb['part'], 'plate_bore_y': pb['y'], 'moving_part': mb['part'], 'moving_bore_y': mb['y'], 'y_overlap_mm': round(ov, 4)})
    pins[k] = {'y_overlap_plate_and_moving_part': {
                   'rows': p2,
                   'reading': ('NOT a shared bearing. A plate and a moving part cannot occupy the same y on one axis: this is the known P2 interference '
                               '(trigger_v2 04_handoff P2; CAD-03.1: 1061 mm3) of the pre-CAD-03 MidPlateV2 (material at |y| 3.5..5.5 for x <= -189.5) '
                               'with the sear and trigger. CAD-03 (audited, on origin/task/CAD-03 at the time of writing) moved that inner face to |y| 5.5; '
                               'these rows are superseded, see `cad_state`') if p2 else 'none: no plate bore overlaps a moving part in y on this axis'},
               'coaxial_faces_not_bores': others,
               'screw': sc, 'axis_B_xz': r4([x, z]), 'axis_dir_B': r4(ax), 'head_top_y': round(float(top[1]), 4),
               'head_underside_y': round(y_head_under, 4), 'shank_r1.45_y': [round(y_shank_end, 4), round(y_head_under, 4)],
               'reduced_r1.35_y': [round(y_tip, 4), round(y_shank_end, 4)], 'tip_y': round(y_tip, 4), 'bores_along_the_axis': seq}
allrows = [b for p in pins.values() for b in p['bores_along_the_axis']]
check('pivot_bearing_rows_are_full_concave_bores', len(allrows) > 0 and all(b['full_circle'] and b['concave'] is True for b in allrows),
      [(b['part'], b['feature'], b['r'], b['full_circle'], b['concave']) for b in allrows if not (b['full_circle'] and b['concave'] is True)])
notb = [b for p in pins.values() for b in p['coaxial_faces_not_bores']]
check('pivot_non_bores_carry_no_bearing_length', all(not any(key.startswith('length_on') or key.startswith('radial_clearance') for key in b) for b in notb)
      and any(b['part'] == 'Sear-1' and abs(b['r'] - 2.85) < 1e-4 and b['concave'] is False for b in notb),
      [(b['part'], b['feature'], b['r'], b['concave'], b['full_circle']) for b in notb])
p2rows = {k: p['y_overlap_plate_and_moving_part']['rows'] for k, p in pins.items()}
check('p2_overlap_reported_sear_and_trigger_1.75', len(p2rows['nut']) == 0
      and any(r['moving_part'] == 'Sear-1' and abs(r['y_overlap_mm'] - 1.75) < 1e-4 for r in p2rows['sear'])
      and any(r['moving_part'] == 'TriggerLeft-1' and abs(r['y_overlap_mm'] - 1.75) < 1e-4 for r in p2rows['trigger']),
      {k: [(r['plate'], r['moving_part'], r['y_overlap_mm']) for r in v] for k, v in p2rows.items()})
check('screw_tips_at_y_-10.5', all(abs(p['tip_y'] + 10.5) < 1e-4 for p in pins.values()), {k: p['tip_y'] for k, p in pins.items()})
check('screw_head_underside_on_outplate_face_12.5', all(abs(p['head_underside_y'] - 12.5) < 1e-4 for p in pins.values()), {k: p['head_underside_y'] for k, p in pins.items()})
pins['screw_part'] = {
    'file': 'Fasteners/M3/M3x35-23.SLDPRT (all three instances M3x35-23-1/-2/-3 use it)',
    'features': [f['name'] for f in scr['features'][13:]],
    'dimensions': {'D3@Sketch1 length under head': L_under, 'D5@Sketch1 shank length': shank_L, 'D4@Sketch1 head height': head_t,
                   'D1@Sketch1 head radius': r_head, 'D2@Sketch1 shank radius': r_shank, 'reduced radius (face read)': r_thread,
                   'D6@Sketch1': dimv(scr, 'D6@Sketch1'), 'D1@Sketch2 hex across flats': dimv(scr, 'D1@Sketch2'), 'D1@Cut-Extrude1 hex depth': dimv(scr, 'D1@Cut-Extrude1')},
    'thread': 'not modelled: no cosmetic thread or thread feature in the part (features: Sketch1, Revolve1, Sketch2, Cut-Extrude1). The last %.1f mm are a plain cylinder r %.2f (dia %.1f). That this is the threaded length is assumed from the shape' % (L_under - shank_L, r_thread, 2 * r_thread),
    'name_vs_model': {'question': 'request CAD-1796118163: M3x35 by name, 23.0 under the head in the model',
                      'answer': 'the model length is 23.0 (D3@Sketch1 = 23.0). The file M3x35.SLDPRT in the same folder has D3 = %.1f and D5 = %.1f with the same head and radii; M3x35-23 is that screw with D3 35 -> 23 and D5 20 -> 15. So "35" names the parent screw, "-23" the length modelled. Which length Gabriel buys is not in the CAD' % (dimv(m35, 'D3@Sketch1'), dimv(m35, 'D5@Sketch1')),
                      'M3x35_dims': {'D3@Sketch1': dimv(m35, 'D3@Sketch1'), 'D5@Sketch1': dimv(m35, 'D5@Sketch1'), 'D2@Sketch1': dimv(m35, 'D2@Sketch1'), 'D1@Sketch1': dimv(m35, 'D1@Sketch1')}},
    'provenance': 'CAD (part document read 2026-12-01), placed with the CAD-01 Load transforms'}

# ================================================================ 2 nut stop + the "d3.0 hole"
mp2 = part('SliderBody_MidPlate2')
f2 = [f for f in mp2['bodies'][0]['faces'] if f['feature'] == 'Fillet2'][0]
span = math.degrees(f2['area'] / 3.0 / f2['r'])  # arc length = area / plate thickness 3.0
hole = {}
for comp in ['SliderBody_MidPlate2-1', 'SliderBody_MidPlate2-2']:
    c = P(comp, f2['o']); b = np.array(f2['box']).reshape(2, 3); y0 = P(comp, b[0])[1]; y1 = P(comp, b[1])[1]
    hole[comp] = {'axis_B_xz': r4(c[[0, 2]]), 'y': [round(min(y0, y1), 4), round(max(y0, y1), 4)], 'convex': convex_cyl(comp, f2)}
cut2 = mp2['sketches']['Sketch3']
check('d3_hole_is_a_partial_R1.5_face', abs(f2['r'] - 1.5) < 1e-6 and span < 90 and len(f2['loops']) == 1, 'span %.2f deg, loops %d' % (span, len(f2['loops'])))
nut_stop = {
    'answer': 'none modelled. No part, pin or face in the CAD is placed to stop NutV2 in either direction; in the saved pose the only part whose outline reaches the nut is the sear (see `nut_sear_least_distance`). The nut has one concentric and one coincident mate (CAD-01/CAD-02 mate reads) and turns freely about the M3x35-23-1 screw',
    'the_d3.0_hole_at_B(-184.7863,19.8156)': {
        'what_it_is': 'NOT a hole. It is the face of Fillet2 (D1@Fillet2 = %.1f) of SliderBody_MidPlate2, a concave R 1.5 corner spanning %.1f deg (area %.4f mm2 on a 3.0 mm plate; a full d3.0 hole would be %.4f mm2), one loop. It is in SliderBody_MidPlate2 (y 7.5..10.5 and -10.5..-7.5), not in SliderBody_MidPlateV2, and lies outside the nut y band (+-3.4), so it cannot carry a stop for NutV2 as modelled' % (dimv(mp2, 'D1@Fillet2'), span, f2['area'], 2 * math.pi * 1.5 * 3.0),
        'faces': hole,
        'parent_cut': {'feature': 'Cut-Extrude2 (type ICE: an in-context cut) with Sketch3', 'dims': {'D1@Sketch3': dimv(mp2, 'D1@Sketch3'), 'D2@Sketch3_deg': dimv(mp2, 'D2@Sketch3', True), 'D3@Sketch3_deg': dimv(mp2, 'D3@Sketch3', True), 'D1@Cut-Extrude2': dimv(mp2, 'D1@Cut-Extrude2')},
                       'sketch_segments': cut2['segs'], 'sketch_frame': 'part frame of SliderBody_MidPlate2, mm'},
        'correction': 'CAD-02 (`nut_stop_angles.reason`) and request CAD-1796096197 call it an empty d3.0 hole. That is withdrawn: it is a fillet face. What the in-context cut Cut-Extrude2 was made for is not in the CAD (assumed: a relief cut around the nut pivot)',
        'provenance': 'CAD (SliderBody_MidPlate2 part document read 2026-12-01)'},
    'mesh_rotation_sweep': None}

# ================================================================ latch parts: y faces, contacts
nut_lay = y_layers('NutV2', 'NutV2-1'); sear_lay = y_layers('Sear', 'Sear-1')
tl_lay = y_layers('TriggerLeft', 'TriggerLeft-1'); tr_lay = y_layers('TriggerRight', 'TriggerRight-1')
tss_lay = y_layers('TriggerSpringSupport', 'TriggerSpringSupport-1')
nut_face = [l for l in nut_lay if abs(abs(l['y']) - 3.4) < 1e-4]
sear_face = [l for l in sear_lay if abs(abs(l['y']) - 5.25) < 1e-4]
check('nut_and_sear_faces_found', len(nut_face) == 2 and len(sear_face) == 2, [len(nut_face), len(sear_face)])

# nut-sear least distance (6)
d, pn, ps, a, b = loops_min(outer(nut_face[1]), outer(sear_face[1]))
segN = outer(nut_face[1])['segments'][a]; segS = outer(sear_face[1])['segments'][b]
from shapely.geometry import Point
polyN = poly(outer(nut_face[1]), 0.0005); polyS = poly(outer(sear_face[1]), 0.0005)
ov = polyN.intersection(polyS)
# deepest sear vertex inside the nut
best = None
for s in outer(sear_face[1])['segments']:
    for q in (s['p0'], s['p1']):
        if polyN.contains(Point(q)):
            dd = polyN.exterior.distance(Point(q))
            if best is None or dd > best[0]:
                best = (dd, q)
# exact depth of that vertex below the nut top line
topline = [s for s in outer(nut_face[1])['segments'] if s['on_face'] and s['on_face'].get('outward_normal_B') and s['on_face']['outward_normal_B'][2] > 0.99]
tl = topline[0]
A_, B_ = np.array(tl['p0']), np.array(tl['p1']); t_ = (B_ - A_) / np.linalg.norm(B_ - A_); nrm = np.array([-t_[1], t_[0]])
if np.dot(nrm, [0, 1]) < 0:
    nrm = -nrm
depth = -float(np.dot(np.array(best[1]) - A_, nrm)) if best else None
# sear underside flat and the nut corner
sear_out = outer(sear_face[1])['segments']
flat = [s for s in sear_out if s['type'] == 'line' and s['on_face'] and s['on_face'].get('outward_normal_B') and s['on_face']['outward_normal_B'][2] < -0.99 and s['p0'][0] > -192]
flat = flat[0] if flat else None
corner = np.array([-191.3723, 16.9297])
corner_seg = [s for s in outer(nut_face[1])['segments'] if np.allclose(s['p0'], corner, atol=1e-4) or np.allclose(s['p1'], corner, atol=1e-4)]
notch = [s for s in sear_out if s['type'] == 'arc' and abs(s['r'] - 1.25) < 1e-4 and s['c'][0] > -192]
notch = notch[0]
fl_len = float(np.hypot(*(np.array(flat['p1']) - np.array(flat['p0']))))
fl_end = np.array(flat['p1']) if flat['p1'][0] < flat['p0'][0] else np.array(flat['p0'])
fdir = (fl_end - (np.array(flat['p0']) if fl_end is np.array(flat['p1']) else np.array(flat['p1'])))
fdir = (np.array(flat['p1']) - np.array(flat['p0'])) if flat['p1'][0] < flat['p0'][0] else (np.array(flat['p0']) - np.array(flat['p1']))
fdir = fdir / np.linalg.norm(fdir)
past = float(np.dot(corner - fl_end, fdir))
corner_to_notch = abs(np.linalg.norm(corner - np.array(notch['c'])) - notch['r'])
check('nut_sear_overlap_from_exact_segments', ov.area > 0 and depth is not None and depth > 0, 'area %.6f depth %s' % (ov.area, depth))
check('nut_sear_y_faces_identical_both_sides', all(abs(poly(outer(nut_face[0]), 0.0005).symmetric_difference(polyN).area) < 1e-6 for _ in [0]) and
      abs(poly(outer(sear_face[0]), 0.0005).symmetric_difference(polyS).area) < 1e-6, 'faces at -y and +y give the same outline')
check('CAD02_0.0949_is_corner_to_notch_arc', abs(corner_to_notch - S2['nut_sear_contact']['min_gap_mm_in_saved_pose']) < 2e-4, round(corner_to_notch, 5))
nut_sear = {
    'supersedes': 'CAD-02 `nut_sear_contact.min_gap_mm_in_saved_pose` = 0.0949 (2026-12-01_asbuilt.json, not edited)',
    'least_distance_mm': 0.0, 'overlap': True,
    'penetration_depth_mm': round(depth, 4),
    'penetrating_point': {'B_xz': r4(best[1]), 'what': 'sear vertex: the edge between the sear Chamfer1 face and the underside flat of the nose (Boss-Extrude1 plane, outward normal (%.3f, 0, %.3f))' % (flat['on_face']['outward_normal_B'][0], flat['on_face']['outward_normal_B'][2]),
                          'segments_meeting_there': [s for s in sear_out if np.allclose(s['p0'], best[1], atol=1e-4) or np.allclose(s['p1'], best[1], atol=1e-4)]},
    'penetrated_surface': {'nut_segment': tl, 'what': 'NutV2 top flat of the lobe (Boss-Extrude1 plane, outward normal %s)' % tl['on_face']['outward_normal_B']},
    'overlap_area_mm2': round(ov.area, 6), 'overlap_x_range': r4([ov.bounds[0], ov.bounds[2]]),
    'old_value_explained': 'the 0.0949 of CAD-02 is the distance from the nut corner B(-191.3723, 16.9297) to the sear notch arc R 1.25 about B%s (here %.4f). It is not the least distance: the sear vertex B%s lies %.4f mm inside the nut top flat' % (notch['c'], corner_to_notch, r4(best[1]), depth),
    'agrees_with': 'VIS-07 (request CAD-1796096124): vertex B(-190.2231, 16.9307) 0.0140 inside, 0.001 mm2 over x -190.35..-190.21',
    'y_extent': 'nut y -3.4..3.4 (faces at both y read separately, identical outlines), sear y -5.25..5.25: the overlap runs the full 6.8 mm',
    'sear_underside_flat': {'segment': flat, 'length_mm': round(fl_len, 4), 'surface': flat['on_face'],
                            'nut_corner_B_xz': r4(corner), 'nut_corner_is_between': [s['on_face'] for s in corner_seg],
                            'nut_corner_past_the_flat_end_mm': round(past, 4),
                            'flat_end_B_xz': r4(fl_end), 'notch_arc': notch, 'nut_corner_to_notch_arc_mm': round(corner_to_notch, 4),
                            'meaning': 'the nut corner sits %.3f mm beyond the rear end of the %.3f mm sear underside flat, opposite the concave R 1.25 notch arc (%.4f mm from it)' % (past, fl_len, corner_to_notch)},
    'caveat': 'saved Load pose with free parts (nut and sear are rotationally free in the CAD): this is NOT a latched result. Where they would bear under string load is assumed, not read',
    'provenance': 'CAD: exact line and arc edges of the y faces of NutV2 and Sear (part documents read 2026-12-01) in the CAD-01 Load transforms; overlap area from a 0.0005 mm sampling of those edges (derived)'}

# sear Sketch3
sk3 = part('Sear')['sketches']['Sketch3']
used = [f for f in part('Sear')['features'] if f['name'] == 'Sketch3']
arcs = [s for s in sk3['segs'] if s['type'] == 1]
sear_sk3 = {'segments_part_frame': sk3['segs'], 'dims': {k.split('@')[0]: round(v['v_si'] * 1000, 4) for k, v in part('Sear')['dims'].items() if '@Sketch3@' in k},
            'consumed_by_a_feature': False,
            'shape': 'stadium: %d arcs r %s, centres %.4f apart' % (len(arcs), sorted(set(round(a['r'], 4) for a in arcs)), np.linalg.norm(np.array(arcs[0]['c']) - np.array(arcs[1]['c'])) if len(arcs) == 2 else float('nan')),
            'why_not_consumed': 'Sketch3 is the last feature of the tree; no feature follows it (feature list read). What it was meant for is not in the CAD',
            'provenance': 'CAD (Sear part document)'}
check('sear_sketch3_last_feature', part('Sear')['features'][-1]['name'] == 'Sketch3', part('Sear')['features'][-1]['name'])

# sear-trigger contact (6)
st = {}
for tname, lay in [('TriggerLeft-1', tl_lay), ('TriggerRight-1', tr_lay)]:
    rows = []
    for L in lay:
        ol = outer(L)
        d, p, q, a, b = loops_min(outer(sear_face[1]), ol)
        rows.append({'trigger_face_y': L['y'], 'feature': L['feature'], 'least_distance_mm': round(d, 4), 'sear_point_B_xz': r4(p), 'trigger_point_B_xz': r4(q),
                     'sear_surface': outer(sear_face[1])['segments'][a].get('on_face'), 'sear_segment': outer(sear_face[1])['segments'][a],
                     'trigger_surface': ol['segments'][b].get('on_face'), 'trigger_segment': ol['segments'][b]})
    st[tname] = rows
st_min = min((r for v in st.values() for r in v), key=lambda r: r['least_distance_mm'])
blend_rows = []
sear_trig = {'per_trigger_y_face': st, 'least': {k: st_min[k] for k in ('trigger_face_y', 'least_distance_mm', 'sear_point_B_xz', 'trigger_point_B_xz', 'sear_surface', 'trigger_surface')},
             'compare': 'TRIG-16: outlines 0.042 mm apart at B(-206.948, 8.120); CAD-09: 0.049 mm',
             'caveat': 'saved pose, free parts; the trigger blend (|y| 3.75..5.25) is in `trigger_blend` sections, which are also checked below',
             'provenance': 'CAD: exact edges of the y faces; least distance by exact point-to-line/arc projection (derived)'}

# ================================================================ trigger faces re-read + blend
tr_faces = {}
for tname, lay, tag in [('TriggerLeft-1', tl_lay, 'TriggerLeft'), ('TriggerRight-1', tr_lay, 'TriggerRight')]:
    tr_faces[tname] = lay
    for L in lay:
        for l in L['loops']:
            loop_check('loop_%s_y%.2f_%s' % (tname, L['y'], 'outer' if l['outer'] else 'inner'), l)

# SUP 05:50 items: points at r 1.25 from the screw axis on TriggerRight face y -3.75, and the TriggerLeft polyline past R45.5
ax_m3x4 = np.array([-218.5814, -34.0865])
tr375 = [L for L in tr_lay if abs(L['y'] + 3.75) < 1e-4]
tl375 = [L for L in tl_lay if abs(L['y'] - 3.75) < 1e-4]
r125 = []
for L in tr375:
    for l in L['loops']:
        for s in l['segments']:
            for q in (s['p0'], s['p1']):
                rr = float(np.hypot(*(np.array(q) - ax_m3x4)))
                if abs(rr - 1.25) < 0.01:
                    r125.append([q, rr])
check('TriggerRight_y-3.75_no_vertex_on_r1.25_tap_circle', len(r125) == 0, r125)
check('TriggerRight_y-3.75_face_found_once', len(tr375) == 1, len(tr375))
check('TriggerLeft_y3.75_face_found_once', len(tl375) == 1, len(tl375))


def sec_layers(tag, comp, names=None, extra=None):
    o = part(tag); out = []
    secs = list(o['sections'])
    if extra:
        secs += extra
    for s in secs:
        if names and s['name'] not in names:
            continue
        for f in s['faces']:
            L = loops_B(comp, f)
            for l in L:
                l['closure_gaps_mm'] = [round(g, 6) for g in loop_gaps(l)]
            yv = round(face_y(comp, f), 4)
            area_check('%s_section_%s' % (comp, s['name']), L, f['area'])
            ol = [l for l in L if l['outer']][0]
            pts = loop_points(ol, 0.01)
            out.append({'section': s['name'], 'y': yv, 'area_mm2': round(f['area'], 4), 'lowest_z_B': round(float(pts[:, 1].min()), 4), 'loops': L})
    return sorted(out, key=lambda d: d['y'])


blend = {}
for tname, tag in [('TriggerLeft-1', 'TriggerLeft'), ('TriggerRight-1', 'TriggerRight')]:
    o = part(tag)
    secs = [s for s in sec_layers(tag, tname, extra=EXTRA[tag]['sections']) if abs(s['y']) > 3.7]
    feats = {}
    for f in o['bodies'][0]['faces']:
        if f['feature'] and any(k in f['feature'] for k in ('VarFillet', 'Fillet7', 'Chamfer', 'Fillet1', 'Mirror')) or f['type'] not in ('plane',):
            b = np.array(f['box']).reshape(2, 3); y0 = P(tname, b[0])[1]; y1 = P(tname, b[1])[1]
            if max(abs(y0), abs(y1)) < 3.7 and f['type'] == 'plane':
                continue
            d = {'feature': f['feature'], 'surface': f['type'], 'area_mm2': round(f['area'], 4), 'y': [round(min(y0, y1), 4), round(max(y0, y1), 4)],
                 'box_B': {'x': [round(min(P(tname, b[0])[0], P(tname, b[1])[0]), 4), round(max(P(tname, b[0])[0], P(tname, b[1])[0]), 4)],
                           'z': [round(min(P(tname, b[0])[2], P(tname, b[1])[2]), 4), round(max(P(tname, b[0])[2], P(tname, b[1])[2]), 4)]}}
            if f['type'] == 'cyl':
                d.update({'r': round(f['r'], 4), 'axis_point_B': r4(P(tname, f['o'])), 'axis_B': r4(Vd(tname, f['ax']))})
            elif f['type'] == 'torus':
                d.update({'R': round(f['R'], 4), 'r': round(f['r'], 4), 'centre_B': r4(P(tname, f['o'])), 'axis_B': r4(Vd(tname, f['ax']))})
            elif f['type'] == 'plane':
                d.update({'outward_normal_B': r4(n_out_B(tname, f))})
            elif f['type'].startswith('other'):
                d['note'] = 'not analytic (variable-radius fillet surface): limits given by its edges in the sections'
            feats.setdefault(f['feature'], []).append(d)
    blend[tname] = {'sections': secs, 'faces_by_feature': feats,
                    'dims': {k.split('@')[0] + '@' + k.split('@')[1]: (round(math.degrees(v['v_si']), 4) if 'Chamfer' in k and k.startswith('D2') else round(v['v_si'] * 1000, 4))
                             for k, v in o['dims'].items() if any(t in k for t in ('VarFillet', 'Fillet', 'Chamfer'))}}
    check('blend_sections_%s_at_least_4' % tname, len([s for s in secs if 3.75 < abs(s['y']) < 5.25]) >= 4, [s['y'] for s in secs])
    for s in secs:
        for l in s['loops']:
            loop_check('section_loop_%s_y%.2f' % (tname, s['y']), l)

# ================================================================ nut head (5) and slot floor (8)
nut = part('NutV2')
nut_secs = sec_layers('NutV2', 'NutV2-1')
flat_poly = poly(outer(nut_face[1]), 0.0005)
for s in nut_secs:
    sp = poly(outer(s), 0.0005)
    s['area_outside_flat_outline_mm2'] = round(sp.difference(flat_poly).area, 4)
    s['area_of_flat_outline_missing_here_mm2'] = round(flat_poly.difference(sp).area, 4)
groove = [f for f in nut['bodies'][0]['faces'] if f['type'] == 'cyl' and abs(f['r'] - 2.25) < 1e-6]
tor = [f for f in nut['bodies'][0]['faces'] if f['type'] == 'torus']
slotf = [f for f in nut['bodies'][0]['faces'] if f['feature'] == 'Cut-Extrude1' and f['type'] == 'cyl'][0]
so = P('NutV2-1', slotf['o']); sa = Vd('NutV2-1', slotf['ax'])
floor_rows = []
for xq in (-179.5, -181.0, -182.5, -184.0):
    t = (xq - so[0]) / sa[0]; cz = so[2] + t * sa[2]
    for yq in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
        floor_rows.append({'x': xq, 'y': yq, 'z_floor': round(cz - math.sqrt(max(slotf['r'] ** 2 - yq ** 2, 0)), 4)})
b = np.array(slotf['box']).reshape(2, 3); bx = sorted([P('NutV2-1', b[0])[0], P('NutV2-1', b[1])[0]])
check('slot_floor_is_Cut-Extrude1_R1.5_not_Fillet5', abs(slotf['r'] - 1.5) < 1e-6 and slotf['feature'] == 'Cut-Extrude1', slotf['feature'])
nut_head = {
    'string_groove': {'cylinder': [{'r': round(f['r'], 4), 'axis_point_B': r4(P('NutV2-1', f['o'])), 'axis_B': r4(Vd('NutV2-1', f['ax'])), 'feature': f['feature'],
                                    'y': sorted(r4([P('NutV2-1', np.array(f['box'][:3]))[1], P('NutV2-1', np.array(f['box'][3:]))[1]])), 'area_mm2': round(f['area'], 4)} for f in groove],
                      'edge_rolls': [{'feature': f['feature'], 'torus_R': round(f['R'], 4), 'torus_r': round(f['r'], 4), 'centre_B': r4(P('NutV2-1', f['o'])), 'axis_B': r4(Vd('NutV2-1', f['ax'])), 'area_mm2': round(f['area'], 4)} for f in tor],
                      'reading': 'the groove is r 2.25 (D3@Sketch1 = 2.25) between |y| 0.99 and 2.9, rolls out through the Fillet4 torus (R 2.75 tube about the groove axis, r 0.5, D1@Fillet4 = 0.5) to r 2.75 at the y +-3.4 flats; for |y| < 1.5 the slot removes the groove (its floor is below the groove)',
                      'dims': {'D3@Sketch1': dimv(nut, 'D3@Sketch1'), 'D1@Fillet4': dimv(nut, 'D1@Fillet4'), 'D1@Fillet1': dimv(nut, 'D1@Fillet1'), 'D1@Fillet5': dimv(nut, 'D1@Fillet5')}},
    'slot': {'feature': 'Cut-Extrude1 (Sketch2: D1 = %.1f, D2 = %.3f)' % (dimv(nut, 'D1@Sketch2'), dimv(nut, 'D2@Sketch2')), 'y_band': [-1.5, 1.5],
             'walls': [{'y': L['y'], 'outward_normal_y': L['outward_normal_y'], 'area_mm2': L['area_mm2'], 'loops': L['loops']} for L in nut_lay if abs(abs(L['y']) - 1.5) < 1e-4],
             'floor': {'surface': 'cylinder r %.4f (the full round of the slot, Cut-Extrude1), axis B%s direction %s, x %.4f..%.4f' % (slotf['r'], r4(so), r4(sa), bx[0], bx[1]),
                       'z_floor_by_x_y': floor_rows,
                       'correction': 'request CAD-1796107146 calls the floor Fillet5 R1.5. In NutV2, Fillet5 (D1@Fillet5 = 1.5) is the cylinder about B(-181.556, 27.833) at the claw tip, |y| 1.5..3.4; the slot floor is the R 1.5 cylinder of Cut-Extrude1 itself'}},
    'sections': nut_secs,
    'compare_TRIG16': 'TRIG-16: r 2.25 against 2.75 at the flat, R 0.5 edge fillets, 1.878 mm2 of section outside the flats outline. Here: see area_outside_flat_outline_mm2 per section',
    'provenance': 'CAD: faces of NutV2 and exact sections (temporary body intersection in the part document, nothing saved), CAD-01 Load transform'}

# ================================================================ springs (4) and TriggerSpringSupport (7)
dep_names = sorted(set(DEPS[r'C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM'][0::2]))
spring_parts = [n for n in dep_names if 'spring' in n.lower() and 'support' not in n.lower()]
tss = part('TriggerSpringSupport')
seatc = [f for f in tss['bodies'][0]['faces'] if f['feature'] == 'Cut-Extrude3' and f['type'] == 'cyl'][0]
seatp = [f for f in tss['bodies'][0]['faces'] if f['feature'] == 'Cut-Extrude3' and f['type'] == 'plane'][0]
tss_floor = P('TriggerSpringSupport-1', seatp['p']); tss_axis = n_out_B('TriggerSpringSupport-1', seatp)
tss_c = P('TriggerSpringSupport-1', seatc['o'])
sf = S2['latch_polygons']['parts']['TriggerLeft-1']['stack']['spot_face']
trig_floor = np.array([sf['floor_centre_B_xz'][0], 0.0, sf['floor_centre_B_xz'][1]]); trig_axis = np.array(sf['floor_plane']['normal_B'])
line = tss_floor - trig_floor; L_ss = float(np.linalg.norm(line)); u = line / L_ss
ang_trig = math.degrees(math.acos(abs(np.dot(u, trig_axis)))); ang_tss = math.degrees(math.acos(abs(np.dot(u, tss_axis))))
bh = S2['latch_polygons']['parts']['Sear-1']['stack']['blind_hole']
springs = {
    'answer': 'none modelled. No spring part and no spring sketch for the sear or the trigger in any configuration. PX2.SLDASM (configurations %s) references %d files; the only spring part is %s (A. Handles, the bolt spring at B(-226.147, -0.05, 23.0)). A. Slider.SLDASM has %d configuration(s) %s and references no spring part. Sear, TriggerLeft, TriggerRight and TriggerSpringSupport have one configuration each and no sketch or feature named or shaped as a spring (feature lists read)' % (
        DEPS[r'C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM|cfgs'], len(dep_names), spring_parts,
        len(DEPS[r'C:\Users\gabri\OneDrive\PX2\Assemblies\A. Slider.SLDASM|cfgs']), DEPS[r'C:\Users\gabri\OneDrive\PX2\Assemblies\A. Slider.SLDASM|cfgs']),
    'how_read': 'ISldWorks.GetDocumentDependencies2(file, traverse, search, add_read_only=False) on the closed PX2.SLDASM and A. Slider.SLDASM: it lists the files of every component stored in the assembly, suppressed ones included (assumed from the API documentation; IgliCoating-4, suppressed in Load, is in the list). Raw: deps.json',
    'trigger_spring_seats': {
        'trigger_side': {'what': 'spot face d4.2 x 1.0 on the rear tab, from CAD-02 (cited, not read twice)', 'floor_centre_B': r4(trig_floor), 'axis_B': r4(trig_axis)},
        'support_side': {'what': 'TriggerSpringSupport Cut-Extrude3: d%.1f (D1@Sketch2) x %.1f deep (D1@Cut-Extrude3)' % (dimv(tss, 'D1@Sketch2'), dimv(tss, 'D1@Cut-Extrude3')),
                         'floor_centre_B': r4(tss_floor), 'floor_outward_normal_B': r4(tss_axis), 'cylinder_r': round(seatc['r'], 4), 'floor_area_mm2': round(seatp['area'], 4)},
        'seat_to_seat_mm': round(L_ss, 4), 'line_B': r4(u),
        'angle_line_to_trigger_seat_axis_deg': round(ang_trig, 3), 'angle_line_to_support_seat_axis_deg': round(ang_tss, 3),
        'provenance': 'derived from CAD faces (saved Load pose, free trigger). A spring between these seats is assumed: nothing in the CAD says so'},
    'sear_spring_seat': {'sear_side': {'what': 'blind hole d1.6 x 2.5, CAD-02 (cited)', 'mouth_centre_B_xz': bh['mouth_centre_B_xz'], 'floor_centre_B_xz': bh['floor_centre_B_xz'], 'axis_into_material_B_xz': bh['axis_into_material_B_xz']},
                         'other_side': 'no seat found in the CAD (see `sear_hole_axis_ray`)'},
    'sear_hole_axis_ray': None}
tss_mates = [m for m in MATES['A. Slider-1']['mates'] if any(e['comp'] == 'TriggerSpringSupport-1' for e in m['ents'])]
mp_v2 = part('SliderBody_MidPlateV2')
# axis of the d2.1 bore (smallest support cylinder along y), not the seat axis: the plate holes are on this axis
tss_bore_face = min([f for f in tss['bodies'][0]['faces'] if f['type'] == 'cyl' and abs(f['ax'][0]) > 0.99], key=lambda f: f['r'])
tss_ax = P('TriggerSpringSupport-1', tss_bore_face['o'])
tss_pin_holes = bores_on_axis('SliderBody_MidPlateV2', 'SliderBody_MidPlateV2-1', float(tss_ax[0]), float(tss_ax[2]), 3) + \
    bores_on_axis('MirrorSliderBody_MidPlateV2', 'MirrorSliderBody_MidPlateV2-2', float(tss_ax[0]), float(tss_ax[2]), 3)
check('tss_plate_holes_found_on_the_bore_axis_r0.8', sorted(b['part'] for b in tss_pin_holes if abs(b['r'] - 0.8) < 1e-4) == ['MirrorSliderBody_MidPlateV2-2', 'SliderBody_MidPlateV2-1']
      and abs(tss_bore_face['r'] - 1.05) < 1e-4, {'bore_r': tss_bore_face['r'], 'axis_B_xz': r4(tss_ax[[0, 2]]), 'holes': [(b['part'], b['feature'], b['r'], b['y']) for b in tss_pin_holes]})
tss_bore = [f for f in tss['bodies'][0]['faces'] if f['type'] == 'cyl' and f['feature'] in ('Boss-Extrude1', 'Cut-Extrude1', 'Cut-Extrude2') and abs(f['ax'][0]) > 0.99]
tss_out = {
    'part': 'Components/TriggerSpringSupport.SLDPRT, instance A. Slider-1/TriggerSpringSupport-1',
    'dims': {k.split('@')[0] + '@' + k.split('@')[1]: round(v['v_si'] * 1000, 4) for k, v in tss['dims'].items()},
    'y_faces': tss_lay, 'y_band': [min(l['y'] for l in tss_lay), max(l['y'] for l in tss_lay)],
    'bore_along_y': [{'feature': f['feature'], 'r': round(f['r'], 4), 'y': sorted(r4([P('TriggerSpringSupport-1', np.array(f['box'][:3]))[1], P('TriggerSpringSupport-1', np.array(f['box'][3:]))[1]])), 'axis_B_xz': r4(P('TriggerSpringSupport-1', f['o'])[[0, 2]])} for f in tss_bore],
    'bore_axis_B_xz': r4(tss_ax[[0, 2]]),
    'plate_holes_on_its_axis': [dict(b, is_full_concave_bore=is_bore(b)) for b in tss_pin_holes],
    'plate_holes_note': 'CAD-12 #1 searched the seat axis by mistake and listed none; these are the holes on the d2.1 bore axis. Pre-CAD-03: CAD-03 moved this hole +0.2306 in z (see `cad_state`)',
    'pin_in_it': 'none modelled: no component on this axis (CAD-01 component list). The mate Concentric30 aligns the d1.6 plate hole with the d2.1 bore',
    'seat': springs['trigger_spring_seats']['support_side'],
    'pose_saved_Load': {'R_rowvec': list(RT('TriggerSpringSupport-1')[0].ravel()), 'T_mm': list(RT('TriggerSpringSupport-1')[1])},
    'mates_A_Slider': [{'name': m['name'], 'type': m['type_name'], 'align': m['align'], 'error': m['error'], 'value': m.get('value'),
                        'entities': [{'comp': e['comp'], 'params_A_Slider_frame': e['params']} for e in m['ents']]} for m in tss_mates],
    'placement': 'Concentric30 (plate hole d1.6 with the support bore d2.1), Coincident35 (support end face on the MidPlateV2 face at y 5.5), Angle1 = %.1f deg (support face against the MidPlateV2 top plane): fully placed, does not move with the trigger' % math.degrees([m for m in tss_mates if m['name'] == 'Angle1'][0]['value']),
    'provenance': 'CAD: part document read 2026-12-01, CAD-01 Load transform, CAD-02 mate read'}
for tname in ('TriggerLeft-1', 'TriggerRight-1'):
    for sct in blend[tname]['sections']:
        d, p, q, a, b = loops_min(outer(sear_face[1]), outer(sct))
        blend_rows.append({'trigger': tname, 'section_y': sct['y'], 'least_distance_mm': round(d, 4), 'sear_point_B_xz': r4(p), 'trigger_point_B_xz': r4(q)})
sear_trig['sear_to_blend_sections'] = blend_rows
check('sear_trigger_least_is_not_in_the_blend', min(r['least_distance_mm'] for r in blend_rows) >= st_min['least_distance_mm'] - 1e-6, min(r['least_distance_mm'] for r in blend_rows))
check('tss_y_band_5.5', abs(tss_out['y_band'][0] + 5.5) < 1e-4 and abs(tss_out['y_band'][1] - 5.5) < 1e-4, tss_out['y_band'])

# ================================================================ mesh studies (derived, chord about 0.03 mm)
import trimesh
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity


def mesh_section_B(compkey, y):
    v = _TR[compkey]
    if v['mesh'] is None or v['Load']['suppressed']:
        return None
    m = trimesh.load(os.path.join(V1, v['mesh']), force='mesh').copy()
    R = np.array(v['Load']['R_rowvec']).reshape(3, 3); T = np.array(v['Load']['T_mm'])
    m.vertices = m.vertices @ R + T
    if not (m.bounds[0][1] < y < m.bounds[1][1]):
        return None
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return None
    polys = []
    for ent in s.discrete:
        if len(ent) > 3:
            pg = Polygon(ent[:, [0, 2]]).buffer(0)
            if pg.area > 1e-6:
                polys.append(pg)
    if not polys:
        return None
    # even-odd: holes
    out = polys[0]
    for pg in polys[1:]:
        out = out.symmetric_difference(pg)
    return out


ZONE = (-240, -170, -50, 40)
cands = [k for k, v in _TR.items() if v['kind'] == 'part' and v['mesh'] and not v['Load']['suppressed'] and
         ZONE[0] - 20 < v['Load']['T_mm'][0] < ZONE[1] + 20 and ZONE[2] - 20 < v['Load']['T_mm'][2] < ZONE[3] + 20]
# nut rotation sweep about its pivot, against everything else in its y band
pivot = np.array([-185.9867, 16.0])
sweep = {}
for yq in (-3.3, 0.0, 3.3):
    obst = {}
    for k in cands:
        if 'NutV2' in k or 'M3x35-23-1' in k:
            continue
        sct = mesh_section_B(k, yq)
        if sct is not None and sct.distance(Point(pivot)) < 20:
            obst[k] = sct
    nutp = poly(outer(nut_face[1]) if abs(yq) > 1.5 else outer([s for s in nut_secs if abs(s['y']) < 1e-6][0]), 0.005)
    res = {}
    base = {k: nutp.intersection(ob).area for k, ob in obst.items()}
    res['overlap_in_saved_pose_mm2'] = {k: round(v, 5) for k, v in base.items() if v > 0}
    for sgn, nm in ((1, 'positive_about_+y'), (-1, 'negative_about_+y')):
        hit = None
        for k10 in range(0, 3601):
            th = sgn * k10 * 0.05
            # rotation about +y by th: x' = x cos + z sin ... in (x,z) plane a +y rotation turns +z toward +x
            rp = affinity.rotate(nutp, -th, origin=(pivot[0], pivot[1]))
            for k, ob in obst.items():
                if rp.intersection(ob).area > base[k] + 1e-3:
                    hit = (th, k); break
            if hit:
                break
        res[nm] = {'first_contact_deg': round(hit[0], 2) if hit else None, 'with': hit[1] if hit else 'nothing within 180 deg'}
    sweep['y_%g' % yq] = {'obstacles_considered': sorted(obst.keys()), 'result': res}
nut_stop['mesh_rotation_sweep'] = {'what': 'NutV2 outline (exact y-face outline for |y| > 1.5, exact y 0 section inside the slot) turned about the pivot B(-185.9867, 16.0) in 0.05 deg steps; first step where the overlap with that part grows by more than 1e-3 mm2 over its overlap in the saved pose with a CAD-01 mesh section of any other part at that y. Sear and trigger at their saved poses',
                                   'rotation_sign': 'positive = right-handed about +y (front of the nut, +x, goes down)', 'by_y': sweep,
                                   'provenance': 'derived from CAD-01 meshes (STL chord about 0.03 mm) and exact nut outlines: what the nut would touch first, not a stop feature',
                                   'note': 'an overlap at 0.00 deg means the parts already overlap in the saved pose (nut-sear: 0.001 mm2)'}

# sear hole axis ray at y 0
mouth = np.array(bh['mouth_centre_B_xz']); out_dir = -np.array(bh['axis_into_material_B_xz'])
ray = LineString([mouth + out_dir * 0.01, mouth + out_dir * 40])
hits = []
for k in cands:
    if 'Sear-1' in k:
        continue
    sct = mesh_section_B(k, 0.0)
    if sct is None:
        continue
    inter = ray.intersection(sct)
    if not inter.is_empty:
        dist = Point(mouth).distance(inter)
        hits.append({'part': k, 'distance_from_mouth_mm': round(dist, 3)})
hits.sort(key=lambda h: h['distance_from_mouth_mm'])
springs['sear_hole_axis_ray'] = {'from': r4(mouth), 'direction_B_xz': r4(out_dir), 'hits_at_y0_in_order': hits[:5],
                                 'provenance': 'derived: ray along the sear hole axis, out of the hole, against CAD-01 mesh sections at y 0 (saved pose, free parts)'}

# ================================================================ assemble
snap = {
    'version': '2026-12-01_asbuilt_3', 'task': 'CAD-12',
    'provenance': 'CAD: read from the SolidWorks part documents on 2026-12-01 (opened alone, read-only, closed unsaved, file times unchanged). Nothing measured. Values that are computed from the read geometry say "derived"; anything beyond the geometry says "assumed"',
    'frame': 'B (PX2 Load world = B, mm, deg). Part frames mapped with the CAD-01 Load transforms (data/cad_exports/2026-11-30_v1/transforms.json, p_B = p @ R + T); CAD-02 showed the Load pose unchanged to 5e-6 mm',
    'configuration': 'Load, saved pose. Nut, sear and trigger are rotationally free in the CAD: no contact here is a latched result',
    'cad_version': 'pre-CAD-03 (see `cad_state`: the keys it lists are superseded by CAD-03)',
    'does_not_edit': ['2026-12-01_asbuilt.json (CAD-02)', '2026-12-01_asbuilt_2.json (CAD-09, not merged at the time of this read)'],
    'outward_normals': {'rule': 'outward = -n_raw if IFace2.FaceInSurfaceSense() else +n_raw', 'checked_against_CAD01_mesh': nstat,
                        'warning': 'the raw field n_out in part_*.json was written with the opposite rule and is wrong; it is not used'},
    'closer_bushing': bush,
    'nut_stop': nut_stop,
    'pivot_pins': pins,
    'springs': springs,
    'nut_head': nut_head,
    'nut_sear_least_distance': nut_sear,
    'sear_sketch3': sear_sk3,
    'sear_trigger_contact': sear_trig,
    'trigger_faces_reread': {'what': 'every y face of each trigger half read on its own from its part document (TriggerRight is not mirrored from TriggerLeft here); edges trimmed to the face vertices by the API', 'faces': tr_faces,
                             'answers_SUP_0550': {'TriggerRight_y-3.75_vertices_at_r1.25_from_B(-218.5814,-34.0865)': r125,
                                                  'reading': 'the points-only edges of CAD-02 came from the API tessellation of spline edges in the assembly context; this read gives the face loops from the part documents with every edge trimmed to its vertices, closure gaps per loop in `closure_gaps_mm`'}},
    'trigger_blend': blend,
    'trigger_spring_support': tss_out,
}
# ---------------------------------------------------------------- state of the CAD this read describes (audit CAD-12.1 finding 2)
CAD03_DZ = 13.0500 - 12.8194   # cited: CAD-03 edits file, IF3_trigger_spring_support.support_transform_T_mm (not read here)
mp_mt = {t: json.load(open(os.path.join(RAW, 'part_%s.json' % t)))['mtime_before'] for t in ('SliderBody_MidPlateV2', 'MirrorSliderBody_MidPlateV2')}
tss_floor_03 = tss_floor + np.array([0.0, 0.0, CAD03_DZ]); line03 = tss_floor_03 - trig_floor; L03 = float(np.linalg.norm(line03)); u03 = line03 / L03
snap['cad_state'] = {
    'this_file_describes': 'the CAD BEFORE CAD-03. The part documents were read on 2026-12-01 before 13:07 (CAD-12 parked at 13:07); CAD-03 saved SliderBody_MidPlateV2 and its mirror at 13:27 and later and the A. Slider mates after that. Raw file times of the two MidPlateV2 reads: %s (POSIX s, both 2026-11-29), older than the CAD-03 edits' % {k: round(v, 1) for k, v in mp_mt.items()},
    'cad03_edits_cited_not_read': {
        'P2_mid_rear_relief': 'SliderBody_MidPlateV2 Cut-MidRearRelief reversed: for x <= -189.5 the plate material moves from |y| 3.5..5.5 to |y| 5.5..7.5 (inner face |y| 5.5). Mirror follows. Mates Coincident35, Distance3, Distance4 re-aligned; trigger and sear did not move',
        'IF3_trigger_spring_support': 'MidPlateV2 Sketch10 point (the d1.6 hole that places TriggerSpringSupport-1) moved z_B 12.8194 -> 13.0500; support T (-213.9848, 5.5, 12.8194) -> (-213.9848, 5.5, 13.0500), rotation unchanged',
        'source': 'data/cad_snapshots/2026-12-01_CAD-03_edits.json on branch task/CAD-03 (audit CAD-03.2 PASS), cited; nothing of it was read in the CAD by this task'},
    'superseded_by_CAD03': [
        'pivot_pins.sear.bores_along_the_axis rows of SliderBody_MidPlateV2-1 / MirrorSliderBody_MidPlateV2-2 (y +-3.5..5.5) and pivot_pins.sear.y_overlap_plate_and_moving_part',
        'pivot_pins.trigger.bores_along_the_axis rows of SliderBody_MidPlateV2-1 / MirrorSliderBody_MidPlateV2-2 (y +-3.5..5.5) and pivot_pins.trigger.y_overlap_plate_and_moving_part',
        'trigger_spring_support.pose_saved_Load (T z 12.8194 -> 13.0500)',
        'trigger_spring_support.seat and springs.trigger_spring_seats.support_side (floor centre z + %.4f)' % CAD03_DZ,
        'springs.trigger_spring_seats.seat_to_seat_mm, line_B and both angles',
        'trigger_spring_support.plate_holes_on_its_axis (the plate hole moved with the point)',
        'trigger_spring_support.mates_A_Slider (Coincident35 alignment 0 -> 1 in CAD-03) and every mesh-derived study that uses the CAD-01 MidPlateV2 or TriggerSpringSupport meshes'],
    'not_affected': 'closer_bushing, nut_stop (MidPlate2 Fillet2; sweep obstacles near the nut are at x > -189.5), the screw part and its y extents, nut_head, nut_sear_least_distance, sear_sketch3, sear_trigger_contact, trigger_faces_reread, trigger_blend: parts CAD-03 did not edit. The nut-axis MidPlateV2 bore (x -185.99, inside the unchanged x >= -189.5 zone) is not superseded',
    'seat_line_after_CAD03_derived': {
        'support_floor_centre_B': r4(tss_floor_03), 'seat_to_seat_mm': round(L03, 4), 'line_B': r4(u03),
        'angle_line_to_trigger_seat_axis_deg': round(math.degrees(math.acos(abs(np.dot(u03, trig_axis)))), 3),
        'angle_line_to_support_seat_axis_deg': round(math.degrees(math.acos(abs(np.dot(u03, tss_axis)))), 3),
        'provenance': 'derived: the support seat of this read translated by the cited CAD-03 dz %.4f (rotation unchanged per CAD-03), trigger seat unchanged (CAD-02, cited). Not read in the CAD after CAD-03; a post-CAD-03 read supersedes it' % CAD03_DZ},
    'P2_overlap_in_this_read': 'pivot_pins.sear / .trigger `y_overlap_plate_and_moving_part`: the pre-CAD-03 MidPlateV2 bores at |y| 3.5..5.5 overlap the sear (+-5.25) and TriggerLeft/Right (0..+-5.25) by 1.75 mm per side. This is the P2 interference, not a bearing. TriggerSpringSupport-1 (y +-5.5) overlaps the same plate material over %.1f mm per side (its plate holes d1.6 at |y| 3.5..5.5, `trigger_spring_support.plate_holes_on_its_axis`): the end face sits on the plate face at |y| 5.5 that faced outward before CAD-03 (Coincident35 re-aligned by CAD-03)' % (tss_out['y_band'][1] - min(b['y'][0] for b in tss_pin_holes if b['y'][0] > 0))}
check('cad03_seat_shift_is_a_pure_z_translation', abs(L03 - L_ss) > 1e-3 and abs(tss_floor_03[2] - tss_floor[2] - 0.2306) < 1e-9 and abs(RT('TriggerSpringSupport-1')[1][2] - 12.8194) < 1e-3,
      {'L_before': round(L_ss, 4), 'L_after': round(L03, 4), 'T_z_read': RT('TriggerSpringSupport-1')[1][2]})
snap['loop_join_gaps'] = {'what': 'gap between the end of one edge and the start of the next in each loop. Analytic joins (line/arc to line/arc) close to the 4-decimal rounding; joins with a spline or intersection-curve edge keep the gap SolidWorks stores for its tolerant edges', 'rows': TOL_GAPS,
                         'spline_join_max_mm': max(r['spline_join_max_gap_mm'] for r in TOL_GAPS)}
snap['loop_area_vs_face_area'] = AREA_ROWS
snap['checks'] = CHECKS
nfail = [c for c in CHECKS if not c['pass']]
json.dump(snap, open(OUTF, 'w'), indent=1)
print('%d/%d checks pass' % (len(CHECKS) - len(nfail), len(CHECKS)))
for c in nfail:
    print('FAIL', c['name'], str(c['detail'])[:300])
sys.exit(1 if nfail else 0)
