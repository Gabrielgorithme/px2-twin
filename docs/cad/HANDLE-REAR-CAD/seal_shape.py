"""HandleSeal's numbers, one table for SolidWorks (seal.py) and for the check outside it (seal_check.py). Part frame, mm: x front, y left, z up; origin on the level top of the grip halves, in the middle.
A third value "+" = the place rises by Squeeze in the free (print) shape. Everything that is pressed bends as a thin flap; nothing solid stands from metal to metal."""
LIP = {"Tip": (0, .05, "+"), "TipTop": (0, .45, "+"), "RibFront": (1.2, .45), "RibBack": (1.7, .35), "SheetTop": (4, .35), "SheetEnd": (4, 0), "RibFoot": (1.2, 0), "Flap": (1.2, .1)}
RIM = dict(Front_A=2.65, Edge_Y=22.1, Front_X=25.55, Arc1_R=74, Arc1_X=17.5, Arc2_R=21, Arc2_X=11.5, Arc3_R=10, Arc3_X=7.75, Arc4_R=20, End_Y=9.25)
RIM_START = {"Left": 26.25, "Right": 39.8}
leg = lambda edge: {k: (round(edge - v[0], 2), *v[1:]) for k, v in LIP.items()}


def side(xr, zr):
    """the lip's half: foot sheet to the rear, hinge over x 34.3 to 40.3, flap to the front face"""
    return {"Rear": (xr, zr), "MetalEdge": (39.8, 0), "FlapRoot": (40.3, .3), "Inner": (44.5, .836, "+"), "InnerLow": (44.5, .05, "+"), "Front": (45, .05, "+"), "FrontTop": (45, 1.2, "+"), "Hinge": (40.3, .6), "HingeRear": (34.3, -.1),
            "FootFront": (34.3, round(zr + .5 - zr / (39.8 - xr) * (34.3 - xr), 4)), "RearTop": (xr, round(zr + .5, 2))}


# name: (sketch axes, place of the sketch plane, far end, outline)
BOXES = {
    "LegLeft": ("xz", 10.6, 22.05, leg(26.25)), "LegRight": ("xz", -22.0, -10.0, leg(33.35)),
    "FootLeft": ("xz", 7.6, 10.95, {"Rear": (22.3, -2.05), "Front": (25.55, -1.7), "FrontTop": (25.55, -1.2), "RearTop": (22.3, -1.55)}),
    "PostLeft": ("xz", 10.5, 10.95, {"Low": (22.3, -1.7), "LowFront": (24.2, -1.7), "Top": (24.2, .35), "TopRear": (22.3, .35)}),
    "WallCorner": ("xz", 7.9, 10.5, {"Foot": (24.4, -1.45), "FootFront": (24.8, -1.4), "Tip": (25.55, .95, "+"), "TipRear": (25.15, .95, "+")}),
    "FrontLeft": ("xz", 4.95, 9.2, side(25.5, -1.7)), "FrontRight": ("xz", -10.45, -4.95, side(30, -1.15)),
    "PadLeft": ("xz", 5.2, 8.1, {"Rear": (40, 0), "Front": (42.8, 0), "FrontTop": (42.8, .3), "RearTop": (40, .3)}), "PadRight": ("xz", -9.8, -5.2, {"Rear": (40, 0), "Front": (42.8, 0), "FrontTop": (42.8, .3), "RearTop": (40, .3)}),
    "SkirtLow": ("yz", 34.3, 45, {"In": (8.7, -.4, "+"), "Edge": (9.2, -.9, "+"), "EdgeTop": (9.2, -.1, "+"), "InTop": (8.7, -.1, "+")}),
    "SkirtLeft": ("xz", 8.7, 9.2, {"Rear": (40.2, -.15), "Front": (45, -.15, "+"), "FrontTop": (45, 1.05, "+"), "RearTop": (40.2, .5)}), "SkirtRight": ("xz", -10.45, -9.95, {"Rear": (40.2, .05), "Front": (45, .05, "+"), "FrontTop": (45, 1.05, "+"), "RearTop": (40.2, .5)}),
    "Ramp": ("xz", -5.45, 5.45, {"Front": (45, .05, "+"), "FrontTop": (45, 1.2, "+"), "Ridge": (35.7, 3.45, "+"), "Rear": (34.5, 3.45, "+"), "RearLow": (34.5, 2.95, "+"), "RidgeLow": (35.6, 2.95, "+"), "Inner": (44.5, .8, "+"), "InnerLow": (44.5, .05, "+")}),
    "CheekLeft": ("xz", 4.95, 5.45, {"Rear": (37, 0), "Front": (45, .9, "+"), "FrontTop": (45, 1.1, "+"), "RearTop": (37, 3.05, "+")}), "CheekRight": ("xz", -5.45, -4.95, {"Rear": (37, 0), "Front": (45, .9, "+"), "FrontTop": (45, 1.1, "+"), "RearTop": (37, 3.05, "+")}),
    "Apron": ("xz", -4.1, 3.9, {"LowRear": (44.5, -1.4, "+"), "Low": (45, -1.6, "+"), "Top": (45, .2, "+"), "TopRear": (44.5, .2, "+")}),
    "PostRight": ("xz", -10.55, -9.9, {"Foot": (31.6, -.95), "FootFront": (33.35, -.75), "Top": (33.35, .35), "TopRear": (31.6, .35)}),
}
# the wall behind the lever: straight loft between two cuts
WALL = {x: {"In": (7.2, z), "Edge": (9.2, z), "EdgeTop": (9.2, round(z + .5, 2)), "Groove": (8.4, round(z + .5, 2)), "Tip": (9.2, .95, "+"), "TipIn": (8.8, .95, "+"), "WallFoot": (8.0, round(z + .5, 2)), "InTop": (7.2, round(z + .5, 2))} for x, z in ((24.6, -1.8), (33.35, -.75))}
LIP_PEGS = ((41.5, 6.65), (41.5, -7.35))                            # d 2.1, 2.5 long, in the 2.0 holes drilled by hand
# left ones, mirrored to the right
TONGUE = {"Tip": (0, .05, "+"), "TipTop": (0, .35, "+"), "RibTop": (1.2, .35), "RibTopIn": (1.4, .35), "RibIn": (1.4, 0), "RibFoot": (1.2, 0), "Flap": (1.2, .05)}
CREST = dict(Edge_Y=9.15, Level_Z=.5, Start_X=8.5, Hollow_R=2.5, Crest_R=40, Centre_X=-20.8, Centre_Z=-31.2, End_X=-12.3)
LINKS = {"LinkLow": ("xz", 7.8, 9.9, {"Low": (7, 0), "LowFront": (8.5, 0), "Top": (8.5, .35), "TopRear": (7, .35)})}
SNAP_REAR_X, SNAP_REACH, SNAP_FRONT = (-11.45, -8.0), 38.6, (7.75, -.9)   # keyholes: round d 2.0 in the 2.1 pockets, neck 1.5
# heights that follow from a parallel edge instead of a dimension: sketch -> [(point, edge, parallel to)]
PARALLEL = {n: [("Inner", "FlapRoot_Inner", "FrontTop_Hinge"), ("FootFront", "FootFront_RearTop", "Rear_MetalEdge")] for n in ("FrontLeft", "FrontRight")}
KEYHOLE = {"Snap_R": 1.0, "Neck_W": 1.5, "Rear_L": 1.55, "Front_L": 1.5, "Rear_Y": (7.8, 8.55), "Front_Y": (7.8, 9.15)}
