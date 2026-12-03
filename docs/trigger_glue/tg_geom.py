"""TRIG-GLUE joint geometries (local frame of docs/trigger_mfg/nut_geom.py: s outboard along the catch face, z depth into
the nut, origin on the catch face; B = C_NS + s T_OUT - z D_NS). Steel piece = union of rectangles (s0, z0, s1, z1)
clipped by the C-open outline; adhesive band t_b around its interior faces; 7075 = the rest.

Where the catch load goes (TRIG-NUT section 1): P1 = tension along the nose top (catch-face plane), turning up at the
riser into the wall in front of the bore; P2 = through the material under the catch, round to the pin.
TRIG-NUT tn_compare.json, C-open in one material: nose top 678-688 MPa, riser 714-734 MPa max principal at 600 N
mu 0.30. Both are above 7075's Sy 503, so the steel must carry P1 from the catch round the riser; the options differ in
where the steel hands it to the 7075 and through which faces.

All pockets keep >= 1.5 mm of 7075 to the pivot bore (R11) unless the steel carries the bore.
"""
import tg_fe as F

S_IN = -3.05     # inboard face of the steel at the riser: 7075 ligament to the bore 1.63 - t_b >= 1.5 (R11)
Z_FILL = -1.43   # top of TRIG-NUT's C-open scallop fill (steel above the catch-face plane stops here)

JOINTS = {
    # G1 cap: the steel carries P1 along the nose top and round the riser blend, and hands it to the 7075 through a
    # bonded lap on its inboard face (s = S_IN, 2.63 mm) and its floor (z = 1.2, ~4 mm). The pocket is a plain
    # rectangle open to the catch side.
    "G1_cap": ([(S_IN, Z_FILL, 1.6, 1.2)],
               "steel cap 1.2 deep under the catch face + riser blend; bonded on its inboard face and floor"),
    # G2 long lap: as G1, 2.3 deep, with a tail running 3.95 mm inboard under the bore (z 1.1..2.3, 7075 ligament to
    # the bore 1.64 - t_b) so the hand-off is spread over a long double lap (tail top + floor).
    "G2_long_lap": ([(S_IN, Z_FILL, 1.6, 2.3), (-7.0, 1.1, S_IN, 2.3)],
                    "steel L: cap 2.3 deep + 3.95 mm tail under the bore; double lap along the tail"),
    # G3 steel to the pin: the steel carries P1 and P2 to the pivot pin itself (the steel holds the bore); the 7075
    # keeps the string head (s < -8.4 or z < -4.3) and the lower nose (z > 1.2), bonded to the steel. The glue now
    # carries the string load (head -> steel) and locates the lower nose.
    "G3_steel_to_pin": ([(-8.4, -4.3, 1.6, 1.2)],
                        "steel lever from the catch round the pivot bore; 7075 head and lower nose bonded on"),
}


def joint(name):
    rects, label = JOINTS[name]
    return F.Joint(name, rects, label)
