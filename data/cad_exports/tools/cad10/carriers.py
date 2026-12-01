import json, math, pickle, numpy as np, re
from load import *
from envelope import *
from main import free_post, WIN, SW, rnd, CADMOV
from shapely.geometry import Point, Polygon, MultiPolygon, box, LineString
from shapely.ops import unary_union, nearest_points
free, post = free_post(['cad', 'today'])
free_m, post_m = free_post(['cad', 'today'], M_POSE)    # same, the cam and clamp footprints grown by the pose margin
# r4: for a post on the Tensioner ear the ear top flat is its seat; for every other carrier it is an obstacle (in post / post_m)
_, post_e = free_post(['cad', 'today'], ear_carrier=True); _, post_em = free_post(['cad', 'today'], M_POSE, ear_carrier=True)
def holes_near(region, n, z, axis=2, within=5.0):
    s = section(world(n), z, axis=axis); out = []
    for g in (s.geoms if hasattr(s, 'geoms') else [s]):
        for h in g.interiors:
            hp = Polygon(h); b = hp.bounds
            if hp.distance(region) <= within:
                out.append(dict(part=n.split('/')[-1], centre=[round(hp.centroid.x, 2), round(hp.centroid.y, 2)], size=[round(b[2]-b[0], 2), round(b[3]-b[1], 2)]))
    return out
import mech
PINS_OUT = mech.outboard_summary()      # CAD-02 full-draw placement and pin paths, and the rear stop
C = {}
# 1. Tensioner ears. As drawn, the post stands where its M6 screw can stand: on the axis of the knob slot, nowhere else.
#    Anywhere else on the ear is a remade Tensioner (the slot moved or left out).
KS = json.load(open('knobslot.json'))
WALL = 3.0; R_HOLE = 3.2                                    # assumed: M6 clearance hole R 3.2, 3.0 mm wall
ten = section(world('A. Handles-1/Tensioner-1'), 15.0)      # full ear outline (z 13.9..17.0, between the two 1.0 mm edge chamfers)
ten_top = section(world('A. Handles-1/Tensioner-1'), 17.99) # top flat the knob sits on
for side, sg in (('+Y', 1), ('-Y', -1)):
    knob = KS[side]['axis_B']
    ear = [g for g in ten.geoms if g.centroid.y * sg > 15][0]
    earfill = Polygon(ear.exterior); slot = Polygon(ear.interiors[0])
    locus = LineString(KS[side]['slot']['screw_axis_locus_B'])
    assert slot.buffer(0.01).contains(locus)
    loc_free = locus.intersection(post_e); loc_free_m = locus.intersection(post_em)
    reg_new = earfill.buffer(-(R_HOLE + WALL)).intersection(post_e)          # remade ear: wall to the ear outline only
    reg_keep = reg_new.difference(slot.buffer(R_HOLE + WALL))              # same, keeping the existing slot with a 3.0 wall to it
    reg_break = reg_new.intersection(slot.buffer(R_HOLE))                  # where a new hole breaks into the existing slot
    reg_full = earfill.buffer(-7.5).intersection(post_e)
    C['Tensioner_ear_' + side] = dict(
        part='A. Handles-1/Tensioner-1', as_drawn=True,
        material=dict(z_bottom=12.90, z_top=18.00, thickness=5.10, edge_chamfer='1.0 x 45 deg on the top and bottom edges (outline at z 12.95, 13.9..17.0, 17.99 differs by 1.0)',
                      source='Tensioner mesh sections z 12.95..18.05'),
        as_drawn_post_centre_locus=dict(type='LineString', coordinates=KS[side]['slot']['screw_axis_locus_B'], length_mm=KS[side]['slot']['locus_length'],
            play='slot width %.2f for an M6 shank: 0.05 mm each side' % KS[side]['slot']['width'],
            length_free_for_a_post_mm=round(loc_free.length, 2), length_free_with_pose_margin_mm=round(loc_free_m.length, 2),
            note='the axis of the existing knob slot; the knob of today is at its forward end'),
        x_range=[round(locus.bounds[0], 2), round(locus.bounds[2], 2)], y_range=[round(locus.bounds[1], 2), round(locus.bounds[3], 2)],
        today_post=knob, today_post_on_locus=bool(locus.distance(Point(knob)) < 0.02), today_post_distance_to_forward_end=KS[side]['knob_axis_to_forward_end_of_locus'],
        slot=KS[side]['slot'],
        knob_axis_to_ear_outline=dict(full_outline_z15=round(earfill.exterior.distance(Point(knob)), 2), flange_overhang_full_outline=round(7.5 - earfill.exterior.distance(Point(knob)), 2),
            top_flat_z17p99=round(min(Polygon(g.exterior).exterior.distance(Point(knob)) for g in ten_top.geoms), 2),
            flange_overhang_top_flat=round(7.5 - min(Polygon(g.exterior).exterior.distance(Point(knob)) for g in ten_top.geoms), 2)),
        needs_new_tensioner=dict(rule='assumed: new M6 hole R 3.2 with a 3.0 mm wall to the ear outline (z 15 section), post R 8.0 clear at post height',
            ear_outline=rnd(earfill), post_centre_region=rnd(reg_new), area_mm2=round(reg_new.area, 2),
            x_range=[round(reg_new.bounds[0], 2), round(reg_new.bounds[2], 2)], y_range=[round(reg_new.bounds[1], 2), round(reg_new.bounds[3], 2)],
            area_where_the_new_hole_breaks_into_the_existing_slot_mm2=round(reg_break.area, 2),
            area_keeping_the_existing_slot_with_a_3mm_wall_mm2=round(reg_keep.area, 2),
            area_with_the_whole_flange_on_the_ear_mm2=round(reg_full.area, 2)),
        holes_within_5mm=holes_near(locus, 'A. Handles-1/Tensioner-1', 15.0))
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
    lk = limb_keep(SW, ('cad', 'today'), sg).buffer(R_POST)               # limb pair footprint grown by the post radius: the whole flange is clear of the limbs in XY
    lkm = limb_keep(SW, ('cad', 'today'), sg, M_POSE).buffer(R_POST)
    reg = post.intersection(strip).difference(lk)
    regm = post_m.intersection(strip).difference(lkm)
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
        region_rule='post centre R 8.0 clear at post height, outboard of the plate face, and the limb-pair footprint (sim sweep + CAD Load/Preload limbs) grown by R 8.0 subtracted: no part of the flange is over a limb in XY',
        post_centre_region_with_pose_margin=rnd(regm), area_with_pose_margin_mm2=round(regm.area, 1),
        openings_in_face_above_z15=holes,
        pin_hardware_outboard_of_this_face=PINS_OUT,
        bracket_seat_on_the_face='the front-pin hardware runs along the front slot at z 14.0..20.0 and stands %.1f mm (+Y) / %.1f mm (-Y) proud of the face, from x %.1f forward; the rear-pin hardware the same at z 3.0..9.0. A bracket bolted to this face must leave those two bands free out to that reach: what is left of the rail above the front slot is z 20.0..23.0 (3.0 mm), and the web between the slots z 9.0..14.0' % (PINS_OUT['front_pin']['beyond_the_plate_face_mm']['plus_y'], PINS_OUT['front_pin']['beyond_the_plate_face_mm']['minus_y'], PINS_OUT['front_pin']['x_at_rear_stop'][0]))
# 4. Between the limbs of a pair (z 16.80..30.00): forward of the riser no carrier; the riser plates fill the gap at the root
for side, sg in (('+Y', 1), ('-Y', -1)):
    strip = box(-265.67, 12.5, 14.0, 140) if sg > 0 else box(-265.67, -140, 14.0, -12.5)
    lsw = limb_keep(SW, ('cad', 'today'), sg)
    lk = lsw.buffer(R_POST); lkm = limb_keep(SW, ('cad', 'today'), sg, M_POSE).buffer(R_POST)
    reg = post.intersection(strip).intersection(lk)                       # any part of the flange over a limb in XY: the post lives in the gap between the limbs
    regm = post_m.intersection(strip).intersection(lkm)
    rp = 'A. Riser-1/RiserLeft-1' if sg > 0 else 'A. Riser-1/RiserRight-1'
    rs = section(world(rp), 23.0)
    C['Between_limbs_' + side] = dict(part='none forward of x -235.64 (needs a new bracket); ' + rp.split('/')[-1] + ' fills the gap at the root', as_drawn=False,
        material=dict(gap_z=[16.80, 30.00], gap=13.20, limb_inner_faces='25mm Limb-2/-4 top 16.80, 25mm Limb-1/-3 bottom 30.00 (Load and Preload)',
                      at_tip_between_ExtLimbClamps=[18.68, 27.88], riser=dict(z=[16.80, 30.06], thickness=13.26, x=[-343.49, -235.64])),
        post_centre_region=rnd(reg), area_mm2=round(reg.area, 1),
        region_rule='post centre R 8.0 clear at post height and within R 8.0 of the limb-pair footprint in XY (some of the flange is over a limb)',
        post_centre_region_with_pose_margin=rnd(regm), area_with_pose_margin_mm2=round(regm.area, 1),
        limb_sweep_footprint=rnd(lsw, 0.5),
        riser_outline=rnd(rs, 0.3), riser_holes=[dict(centre=[round(Polygon(h).centroid.x, 2), round(Polygon(h).centroid.y, 2)], size=[round(Polygon(h).bounds[2]-Polygon(h).bounds[0], 2), round(Polygon(h).bounds[3]-Polygon(h).bounds[1], 2)]) for g in (rs.geoms if hasattr(rs, 'geoms') else [rs]) for h in g.interiors if Polygon(h).area < 60])
for k, v in C.items():
    print(k, v.get('area_mm2', v.get('needs_new_tensioner', {}).get('area_mm2')), v.get('area_with_pose_margin_mm2'), v.get('x_range'), v.get('y_range'), v.get('today_post_on_locus'), str(v.get('holes_within_5mm', v.get('openings_in_face_above_z15', v.get('what_is_above', ''))))[:400])
pickle.dump(dict(C=C, free=free, post=post, post_margin=post_m), open('carriers.pkl', 'wb'))
json.dump(C, open('carriers.json', 'w'), indent=1)
