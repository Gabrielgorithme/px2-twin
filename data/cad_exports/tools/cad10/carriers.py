import json, math, pickle, numpy as np, re
from load import *
from envelope import *
from main import free_post, WIN, SW, rnd, CADMOV
from shapely.geometry import Point, Polygon, MultiPolygon, box, LineString
from shapely.ops import unary_union, nearest_points
free, post = free_post(['cad', 'today'])
def holes_near(region, n, z, axis=2, within=5.0):
    s = section(world(n), z, axis=axis); out = []
    for g in (s.geoms if hasattr(s, 'geoms') else [s]):
        for h in g.interiors:
            hp = Polygon(h); b = hp.bounds
            if hp.distance(region) <= within:
                out.append(dict(part=n.split('/')[-1], centre=[round(hp.centroid.x, 2), round(hp.centroid.y, 2)], size=[round(b[2]-b[0], 2), round(b[3]-b[1], 2)]))
    return out
C = {}
# 1. Tensioner ears (as drawn)
ten = section(world('A. Handles-1/Tensioner-1'), 17.5)
for side, sg, knob in (('+Y', 1, (-188.187, 27.677)), ('-Y', -1, (-188.187, -27.777))):
    ear = [g for g in ten.geoms if g.centroid.y * sg > 15][0]
    earfill = Polygon(ear.exterior)
    reg_hole = earfill.buffer(-(3.2 + 3.0)).intersection(post)       # new M6 hole: r 3.2 + 3.0 wall (assumed), knob clear
    reg_full = earfill.buffer(-7.5).intersection(post)               # knob flange fully on the ear
    C['Tensioner_ear_' + side] = dict(
        part='A. Handles-1/Tensioner-1', as_drawn=True,
        material=dict(z_bottom=12.90, z_top=18.00, thickness=5.10, source='Tensioner mesh sections z 12.9..18.0 (section area steps at 18.0)'),
        ear_outline=rnd(earfill), post_centre_region_new_hole=rnd(reg_hole), area_new_hole_mm2=round(reg_hole.area, 1),
        post_centre_region_flange_on_ear=rnd(reg_full), area_flange_on_ear_mm2=round(reg_full.area, 1),
        x_range=[round(reg_hole.bounds[0], 2), round(reg_hole.bounds[2], 2)] if not reg_hole.is_empty else None,
        y_range=[round(reg_hole.bounds[1], 2), round(reg_hole.bounds[3], 2)] if not reg_hole.is_empty else None,
        holes_within_5mm=holes_near(reg_hole if not reg_hole.is_empty else earfill, 'A. Handles-1/Tensioner-1', 15.0),
        today_post=list(knob), today_post_in_region=bool(reg_hole.contains(Point(knob))))
# 2. Handles top face (post sits on z 23.0, groove >= 25.0 with today's knob)
hand = unary_union([section(world(n), 22.9).buffer(0) for n in ['A. Handles-1/HandleLeft-1', 'A. Handles-1/HandleRight-1', 'A. Handles-1/HandleMiddle-1']])
above = unary_union([section(world(n), z).buffer(0) for n in parts('Load') if not KNOB.search(n) and not re.search('String|Limb', n) for z in np.arange(23.25, 29.3, 0.5)
                     if world(n).reshape(-1, 3)[:, 2].min() <= z <= world(n).reshape(-1, 3)[:, 2].max()])
top_free = hand.difference(above)
reg_h = top_free.buffer(-R_POST) if not top_free.is_empty else Polygon()
reg_h_edge = hand.buffer(-6.2).intersection(WIN.difference(above).buffer(-R_POST))
C['Handles_top'] = dict(part='A. Handles-1/HandleLeft-1, HandleRight-1, HandleMiddle-1', as_drawn=True,
    material=dict(z_top=23.00, note='handle plates 13 mm (y 10.5..23.5) / HandleMiddle 21.1 mm wide, deep (z down to -126)'),
    post_band_z=[23.0, 27.0], groove_z_with_todays_knob=25.0,
    handle_top_outline=rnd(hand), post_centre_region=rnd(reg_h_edge), area_mm2=round(reg_h_edge.area, 1),
    blocked_above_by='RiserLeft/RiserRight (z 16.80..30.06, x <= -235.64), RiserClamp (z 27..36), TopHandle; see what_is_above',
    what_is_above=sorted({n.split('/')[-1] for n in parts('Load') if not re.search('String|Limb', n) and world(n).reshape(-1,3)[:,2].max() > 23.1 and world(n).reshape(-1,3)[:,2].min() < 29 and Polygon(hand.convex_hull).intersects(unary_union([section(world(n), z).buffer(0) for z in (23.5, 25, 27) if world(n).reshape(-1,3)[:,2].min() <= z <= world(n).reshape(-1,3)[:,2].max()]))}))
# 3. Body plates: bracket on the OutPlateV2 outer face, post outboard
for side, sg in (('+Y', 1), ('-Y', -1)):
    strip = box(-265.67, 12.5, 14.0, 140) if sg > 0 else box(-265.67, -140, 14.0, -12.5)
    lsw0 = unary_union([SW[c]['limb'] if sg > 0 else mirror(SW[c]['limb']) for c in ('cad', 'today')])
    reg = post.intersection(strip).difference(lsw0)   # outboard of the plates, outside the limb sweep
    plate = 'A. Slider-1/SliderBody_OutPlateV2-1' if sg > 0 else 'A. Slider-1/MirrorSliderBody_OutPlateV2-2'
    sxz = section(world(plate), 11.5 * sg, axis=1)
    holes = []
    for g in (sxz.geoms if hasattr(sxz, 'geoms') else [sxz]):
        for h in g.interiors:
            hp = Polygon(h); b = hp.bounds
            if b[3] > 15.0 and (b[2]-b[0]) < 20: holes.append(dict(centre_xz=[round(hp.centroid.x, 2), round(hp.centroid.y, 2)], size_xz=[round(b[2]-b[0], 2), round(b[3]-b[1], 2)]))
    C['Body_plates_' + side] = dict(part=plate.split('/')[-1] + ' outer face y=%+.1f (needs a new bracket)' % (12.5 * sg), as_drawn=False,
        material=dict(face_y=12.5 * sg, plate_thickness=2.0, plate_stack='OutPlateV2 2.0 (y 10.5..12.5) + IgliCoating 0.5 + slot + MidPlateV2 4.0 (y 3.5..7.5)',
                      z_top=23.0, rail_above_front_slot_z=[19.1, 23.0], rail_height=3.9, note='front slot z 14.9..19.1 from x -164.97 forward; rear of it the plate is solid z 8.1..23.0'),
        post_centre_region=rnd(reg), area_mm2=round(reg.area, 1),
        openings_in_face_above_z15=holes)
# 4. Between the limbs of a pair (z 16.80..30.00): forward of the riser no carrier; the riser plates fill the gap at the root
for side, sg in (('+Y', 1), ('-Y', -1)):
    lsw = unary_union([SW[c]['limb'] if sg > 0 else mirror(SW[c]['limb']) for c in ('cad', 'today')])
    reg = post.intersection(lsw)
    rp = 'A. Riser-1/RiserLeft-1' if sg > 0 else 'A. Riser-1/RiserRight-1'
    rs = section(world(rp), 23.0)
    C['Between_limbs_' + side] = dict(part='none forward of x -235.64 (needs a new bracket); ' + rp.split('/')[-1] + ' fills the gap at the root', as_drawn=False,
        material=dict(gap_z=[16.80, 30.00], gap=13.20, limb_inner_faces='25mm Limb-2/-4 top 16.80, 25mm Limb-1/-3 bottom 30.00 (Load and Preload)',
                      at_tip_between_ExtLimbClamps=[18.68, 27.88], riser=dict(z=[16.80, 30.06], thickness=13.26, x=[-343.49, -235.64])),
        post_centre_region=rnd(reg), area_mm2=round(reg.area, 1),
        limb_sweep_footprint=rnd(lsw, 0.5),
        riser_outline=rnd(rs, 0.3), riser_holes=[dict(centre=[round(Polygon(h).centroid.x, 2), round(Polygon(h).centroid.y, 2)], size=[round(Polygon(h).bounds[2]-Polygon(h).bounds[0], 2), round(Polygon(h).bounds[3]-Polygon(h).bounds[1], 2)]) for g in (rs.geoms if hasattr(rs, 'geoms') else [rs]) for h in g.interiors if Polygon(h).area < 60])
for k, v in C.items():
    print(k, v.get('area_new_hole_mm2', v.get('area_mm2')), v.get('x_range'), v.get('y_range'), v.get('today_post_in_region'), str(v.get('holes_within_5mm', v.get('openings_in_face_above_z15', v.get('what_is_above', ''))))[:400])
pickle.dump(dict(C=C, free=free, post=post), open('carriers.pkl', 'wb'))
json.dump(C, open('carriers.json', 'w'), indent=1)
