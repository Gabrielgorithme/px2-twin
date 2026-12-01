"""CableKnob and Tensioner knob-slot numbers, read from the pack meshes. Output: knobslot.json."""
import json, numpy as np
from load import *
from envelope import Z_GROOVE
from shapely.geometry import Polygon, Point, LineString
out = {}
ten = world('A. Handles-1/Tensioner-1'); tw = ten.reshape(-1, 3)
out['tensioner_bbox_y'] = [round(float(tw[:, 1].min()), 3), round(float(tw[:, 1].max()), 3)]
out['tensioner_centre_y'] = round(float(tw[:, 1].min() + tw[:, 1].max()) / 2, 3)
sec = section(ten, 15.0)
for side, sg, name in (('+Y', 1, 'A. Handles-1/CableKnob-1'), ('-Y', -1, 'A. Handles-1/CableKnob-2')):
    w = world(name).reshape(-1, 3)
    ax = np.array([(w[:, 0].min() + w[:, 0].max()) / 2, (w[:, 1].min() + w[:, 1].max()) / 2])
    r = np.hypot(w[:, 0] - ax[0], w[:, 1] - ax[1])
    band = (w[:, 2] > 18.3) & (w[:, 2] < 21.7) & (r > 5.0)        # the groove (torus) between the flange lips, without the bore
    rmin = r[band].min(); zr = np.unique(w[band & (r < rmin + 0.02), 2].round(3))   # the innermost vertex rings
    ear = [g for g in sec.geoms if g.centroid.y * sg > 15][0]
    assert len(ear.interiors) == 1
    slot = Polygon(ear.interiors[0])
    mr = np.array(slot.minimum_rotated_rectangle.exterior.coords); e = [mr[i + 1] - mr[i] for i in range(2)]
    e.sort(key=lambda v: -np.linalg.norm(v)); ang = np.degrees(np.arctan2(e[0][1], e[0][0])) % 180
    width = float(np.linalg.norm(e[1])); loc = slot.buffer(-3.0)      # where the axis of an M6 shank (r 3.0) can be
    lc = np.array(loc.exterior.coords); i = int(np.argmax(lc[:, 0])); j = int(np.argmin(lc[:, 0]))
    cen = np.array([slot.centroid.x, slot.centroid.y]); u = e[0] / np.linalg.norm(e[0]); u = u if u[0] > 0 else -u
    half = (np.linalg.norm(e[0]) - width) / 2                        # slot = two half circles joined by straight sides
    ends = [cen + u * half, cen - u * half]                          # centres of the end radii: forward, rear
    edge = Polygon(ear.exterior).exterior
    out[side] = dict(
        knob=name, axis_B=[round(float(ax[0]), 3), round(float(ax[1]), 3)], z=[round(float(w[:, 2].min()), 3), round(float(w[:, 2].max()), 3)],
        flange_radius=round(float(r.max()), 3), groove_floor_radius_mesh=round(float(rmin), 3), groove_ring_z=[float(z) for z in zr],
        groove_centre_z=round(float(zr.mean()), 3),
        slot=dict(centre_B=[round(float(cen[0]), 2), round(float(cen[1]), 2)], length=round(float(np.linalg.norm(e[0])), 2), width=round(width, 2),
                  angle_to_x_deg=round(float(ang if ang < 90 else ang - 180), 1), section_z=15.0,
                  end_radius_centres_B=[[round(float(c[0]), 2), round(float(c[1]), 2)] for c in ends],
                  screw_axis_locus_B=[[round(float(c[0]), 2), round(float(c[1]), 2)] for c in ends], locus_length=round(float(2 * half), 2),
                  locus_check_slot_shrunk_by_3p0_bounds=[round(float(c), 2) for c in loc.bounds]),
        knob_axis_to_forward_end_wall=round(float(slot.exterior.distance(Point(*ax))), 2),
        knob_axis_to_forward_end_of_locus=round(float(np.linalg.norm(ax - ends[0])), 2),
        knob_axis_to_ear_edge=round(float(edge.distance(Point(*ax))), 2), ear_edge_section_z=15.0,
        flange_overhang=round(float(r.max() - edge.distance(Point(*ax))), 2))
    assert abs(out[side]['groove_centre_z'] - Z_GROOVE) < 0.005, 'Z_GROOVE in envelope.py is not the mesh groove centre'
out['asymmetry_y_mm'] = round(abs(out['+Y']['axis_B'][1]) - abs(out['-Y']['axis_B'][1]), 3)
out['asymmetry_cause'] = 'the whole Tensioner sits at y %+.3f (bbox %s); the slots and knobs follow it' % (out['tensioner_centre_y'], out['tensioner_bbox_y'])
print(json.dumps(out, indent=1))
json.dump(out, open('knobslot.json', 'w'), indent=1)
