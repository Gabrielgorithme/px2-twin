"""Print the number tables of docs/cad/anchor_envelope.md from the snapshot, so that no number in the doc is typed by hand.
Usage: python doc_tables.py <data/cad_snapshots/2026-12-01_anchor_envelope.json>"""
import json, sys
S = json.load(open(sys.argv[1], encoding='utf-8'))
A = S['anchors']['envelope_and_nearest']; C = S['carriers']; Z = S['z_band']; P = Z['what_todays_cable_passes']
def pt(p): return ('B(%.1f, %.1f)' % tuple(p)).replace('-', '−')
def m(x): return ('%.2f' % x).replace('-', '−')
print('### anchors\n')
print('| Anchor | On the cam path of | Envelope (R 8.0) | With the %.1f mm pose margin | Flange gap at the anchor | Cam reaches the post, pin x | Nearest point, on the edge (no margin) | Recommended nearest (margin kept) | moved | flange gap there | between the limbs? | cable clean there |' % A[0]['pose_margin_mm'])
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for e in A:
    r = e['recommended_nearest']; ed = e['nearest_edge_no_margin']
    print('| %s%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        pt(e['anchor']), '' if e['is_str02_pick'] else ' (not a pick)', e['case'],
        ('inside by ' + m(-e['distance_to_envelope_mm'])) if e['inside_envelope'] else ('outside by ' + m(e['distance_to_envelope_mm'])),
        ('inside by ' + m(-e['distance_to_envelope_with_pose_margin_mm'])) if e['inside_envelope_with_pose_margin'] else ('outside by ' + m(e['distance_to_envelope_with_pose_margin_mm'])),
        m(e['at_the_anchor']['flange_gap_mm']),
        ('%s … %s' % (m(e['cam_reaches_post_at_pin_x'][0]), m(e['cam_reaches_post_at_pin_x'][1]))) if e['cam_reaches_post_at_pin_x'] else 'never',
        pt(ed['point']), pt(r['point']), m(r['moved_from_anchor_mm']), m(r['flange_gap_mm']),
        'yes (centre %s from the limb footprint)' % m(r['post_centre_to_limb_footprint_mm']) if r['post_must_sit_between_the_limbs'] else 'no (%s)' % m(r['post_centre_to_limb_footprint_mm']),
        'yes' if r['cable_clean'] else '**no**'))
print('\n### flange clear of the limbs\n')
print('| Anchor | On the cam path of | Nearest point with the whole flange clear of the limbs (margin kept) | moved | flange gap | centre to limb footprint | cable clean |')
print('|---|---|---|---|---|---|---|')
for e in A:
    r = e['recommended_nearest_flange_clear_of_limbs']
    print('| %s | %s | %s | %s | %s | %s | %s |' % (pt(e['anchor']), e['case'], pt(r['point']), m(r['moved_from_anchor_mm']), m(r['flange_gap_mm']), m(r['post_centre_to_limb_footprint_mm']), 'yes' if r['cable_clean'] else '**no**'))
print('\n### cable of each pick at its own anchor\n')
print('| Case | static parts crossed | other cable | bolt strip | other side cam/clamps | primary string (z gap where they cross in XY) | lower limb z gap | upper limb z gap | own tip clamps, XY gap |')
print('|---|---|---|---|---|---|---|---|---|')
for k, r in S['anchors']['checks_at_own_anchor'].items():
    print('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (k, ', '.join(n.split('/')[-1] for n in r['static']) or 'none',
        ('crosses, %d of %d states' % (r['other_cable']['n_states'], r['n_states'])) if r['other_cable']['crosses'] else 'no',
        ('crosses, %d states' % r['bolt']['n_states']) if r['bolt']['crosses'] else 'no', ('crosses, %d states' % r['other_side_moving']['n_states']) if r['other_side_moving']['crosses'] else 'no',
        (m(r['primary']['z_gap_mm']) + ' (' + r['primary']['side'] + ' side)') if r['primary'] else 'no crossing',
        m(r['limbs']['z_gap_lower_mm']) if r['limbs'] else '-', m(r['limbs']['z_gap_upper_mm']) if r['limbs'] else '-', m(r['own_tip_clamps']['min_gap_xy_mm'])))
s = S['anchors']['nearest_clean_to_B(-165,-15)']
print('\nnearest clean to B(-165,-15):', pt(s['point']), 'at', m(s['dist']), 'grid', s['grid_mm'], '| nearest that fits a post:', pt(s['nearest_that_fits_a_post']['point']), m(s['nearest_that_fits_a_post']['dist']), 'cable clean', s['nearest_that_fits_a_post']['cable_clean'])
print('\n### Tensioner ears\n')
for k in ('Tensioner_ear_+Y', 'Tensioner_ear_-Y'):
    v = C[k]; l = v['as_drawn_post_centre_locus']; n = v['needs_new_tensioner']; s = v['slot']; o = v['knob_axis_to_ear_outline']
    print(k, '| slot axis', pt(l['coordinates'][0]), '->', pt(l['coordinates'][1]), [l['coordinates'][0], l['coordinates'][1]], 'length', l['length_mm'], 'free', l['length_free_for_a_post_mm'], 'free with margin', l['length_free_with_pose_margin_mm'],
          '| slot', s['length'], 'x', s['width'], 'at', s['angle_to_x_deg'], 'deg, centre', s['centre_B'], '| today on locus', v['today_post_on_locus'], 'dist to forward end', v['today_post_distance_to_forward_end'],
          '| new-Tensioner region x', n['x_range'], 'y', n['y_range'], 'area', n['area_mm2'], 'breaks into slot', n['area_where_the_new_hole_breaks_into_the_existing_slot_mm2'], 'keeps slot', n['area_keeping_the_existing_slot_with_a_3mm_wall_mm2'],
          'whole flange on ear', n['area_with_the_whole_flange_on_the_ear_mm2'], '| knob axis to outline', o)
for k in C:
    if 'area_mm2' in C[k]: print(k, 'area', C[k]['area_mm2'], 'with margin', C[k].get('area_with_pose_margin_mm2'))
print('\n### what today\'s cable passes (3D gaps)\n')
for cfg in ('Load', 'Preload'):
    v = P[cfg]; print(cfg, 'tangent', v['tangent_on_cam'], 'z', v['z_at_cam'], '-> knob', v['enters_knob_at'], 'z', v['z_at_knob'], 'length', v['straight_length_mm'])
    for n, r in v['parts_within_9_mm'].items(): print('   %-30s gap %s %s at axis %s' % (n, m(r['gap_mm']), r['side'], r['cable_axis_point']))
F = S['full_draw']
print('\n### mechanism at full draw and at the rear stop (CAD-02 placement)\n')
print(json.dumps(F['rear_stop'], indent=1))
for p_ in ('full_draw', 'rear_stop'): print(p_, json.dumps(F['mechanism_extents_B'][p_]))
print(json.dumps(F['pin_hardware_outboard_of_the_body_plates'], indent=1)); print(json.dumps(F['todays_cable_nearest_mechanism_part'], indent=1))
print('\n| Today\'s hardware | stowed | full draw | rear stop |'); print('|---|---|---|---|')
for h, v in F['todays_knob_hardware_nearest_mechanism_part'].items():
    if h == 'method': continue
    c = lambda p: ('%s (%s)' % (m(v[p]['gap_mm']), v[p]['part'])) if isinstance(v[p], dict) else v[p]
    print('| %s | %s | %s | %s |' % (h, c('stow_Load'), c('full_draw'), c('rear_stop')))
print('\n| Post | side | point | knob z 18-22: stow | full draw | rear stop | knob + screw stack z 6.4-22: stow | full draw | rear stop |'); print('|---|---|---|---|---|---|---|---|---|')
for label, v in F['posts_against_the_mechanism']['posts'].items():
    for side in ('+Y', '-Y'):
        w = v[side]; c = lambda p, b: ('%s (%s)' % (m(w[p][b]['flange_gap_xy_mm']), w[p][b]['part'])) if w[p][b] else '-'
        print('| %s | %s | %s | %s |' % (label, side, pt(w['point']), ' | '.join(c(p, b) for b in ('knob_z18.0_22.0', 'knob_and_screw_stack_z6.4_22.0') for p in ('stow_Load', 'full_draw', 'rear_stop'))))
print('cad02 cited differences:', S['cad02_cited']['difference_from_this_file_mm'])
print('\nfree band:', json.dumps(Z['free_band_for_cable'], indent=1))
print('pose margin:', json.dumps({k: v for k, v in S['pose_margin'].items() if k not in ('source', 'preload')}))
# inner edge (smallest |y|) of the body-plate regions at a few x, from the snapshot polygons
from shapely.geometry import shape, LineString
print('\n### body-plate regions: inner edge |y| at x\n')
for k in ('Body_plates_+Y', 'Body_plates_-Y'):
    g = shape(C[k]['post_centre_region']); row = []
    for x in (-260, -240, -220, -200, -190, -180, -178, -177, -176, -175, -174, -172, -170, -168, -166, -164, -150, -100, -50, -10, -5, 0, 5):
        i = g.intersection(LineString([(x, -140), (x, 140)]))
        row.append('%g: %s' % (x, '-' if i.is_empty else '%.1f' % min(abs(i.bounds[1]), abs(i.bounds[3]))))
    print(k, ' | '.join(row))
R = F.get('nearest_clean_pair_moved_rearward')
if R: print('\nnearest clean pair moved rearward:', json.dumps(R))
