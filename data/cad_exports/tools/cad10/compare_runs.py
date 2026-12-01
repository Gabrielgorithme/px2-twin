"""Compare the headline numbers of two runs of the CAD-10 chain (e.g. static section step 0.25 against 0.125).
Usage: python compare_runs.py <folder a> <folder b>"""
import json, os, sys
a, b = sys.argv[1], sys.argv[2]
J = lambda d, f: json.load(open(os.path.join(d, f), encoding='utf-8'))
rows = []
ca, cb = J(a, 'carriers.json'), J(b, 'carriers.json')
for k in ca:
    for key in ('area_mm2', 'area_with_pose_margin_mm2'):
        if key in ca[k]: rows.append((k + ' ' + key, ca[k][key], cb[k][key]))
    if 'needs_new_tensioner' in ca[k]:
        rows.append((k + ' new-Tensioner area', ca[k]['needs_new_tensioner']['area_mm2'], cb[k]['needs_new_tensioner']['area_mm2']))
        rows.append((k + ' slot-axis length free', ca[k]['as_drawn_post_centre_locus']['length_free_for_a_post_mm'], cb[k]['as_drawn_post_centre_locus']['length_free_for_a_post_mm']))
for ea, eb in zip(J(a, 'anchors2.json'), J(b, 'anchors2.json')):
    n = '%s on %s ' % (ea['anchor'], ea['case'])
    rows.append((n + 'distance to envelope', ea['distance_to_envelope_mm'], eb['distance_to_envelope_mm']))
    rows.append((n + 'distance with margin', ea['distance_to_envelope_with_pose_margin_mm'], eb['distance_to_envelope_with_pose_margin_mm']))
    for kk in ('recommended_nearest', 'recommended_nearest_flange_clear_of_limbs'):
        rows.append((n + kk + ' x', ea[kk]['point'][0], eb[kk]['point'][0])); rows.append((n + kk + ' y', ea[kk]['point'][1], eb[kk]['point'][1]))
        rows.append((n + kk + ' flange gap', ea[kk]['flange_gap_mm'], eb[kk]['flange_gap_mm'])); rows.append((n + kk + ' cable clean', ea[kk]['cable_clean'], eb[kk]['cable_clean']))
    rows.append((n + 'cable clean', ea['cable_clean'], eb['cable_clean']))
sa, sb = J(a, 'search165.json'), J(b, 'search165.json')
rows.append(('nearest clean to (-165,-15) x', sa['point'][0], sb['point'][0])); rows.append(('nearest clean to (-165,-15) y', sa['point'][1], sb['point'][1]))
worst = 0.0
for n, x, y in rows:
    d = abs(float(x) - float(y)); worst = max(worst, d if not isinstance(x, bool) else (0.0 if x == y else 999))
    print('%-95s %10s %10s %s' % (n, x, y, '' if d < 0.005 else 'diff %.2f' % d))
print('largest difference:', round(worst, 2))
