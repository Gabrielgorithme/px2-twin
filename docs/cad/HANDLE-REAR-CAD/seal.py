"""HandleSeal (new): the soft strip round the folding handle's seam, printed in TPU 98A, one piece (docs/handles/rear/CAD.md).
Part origin: frame B (-300, -0.05, -3.474): on the grip halves' level top, in the middle; x to the front, z up, handle down. Left = +y.
Two configurations: InBow = pressed shut as it sits in the bow, Print = free, the outer lips 0.1 higher (Squeeze). state["seal_out"]: folder to save in."""
import numpy as np
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
SQ = 0.1
TAN = math.tan(math.radians(6.8))
ZB = lambda x: TAN * (x - 39.85)                                     # the grip half's top edge under the side plates: falls 6.8 degrees to the rear
NOSE = 1.55                                                          # round of the side plates' lower front corner
for x_ in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
    if not x_.GetPathName():
        activate(x_)
        sm_ = cast(x_.SketchManager, "ISketchManager")
        if sm_.ActiveSketch is not None:
            sm_.InsertSketch(False)
        swApp.CloseDoc(x_.GetTitle())
d = activate(cast(swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2"))
SIDE, FACE, TOP = plane_facing(d, "y"), plane_facing(d, "x"), plane_facing(d, "z")
XZ = lambda y=0.0, **k: {n: (v[0], y, v[1]) for n, v in k.items()}
YZ = lambda x=0.0, **k: {n: (x, v[0], v[1]) for n, v in k.items()}
XY = lambda **k: {n: (v[0], v[1], 0.0) for n, v in k.items()}
stop = state.get("seal_stop")


def poly(*n):
    """closed chain of lines through the named points: {"L1": ("line", a, b), ...}"""
    return {"%s_%s" % (a, b): ("line", a, b) for a, b in zip(n, n[1:] + n[:1])}


def lip(name, plane, P, n_axis, edge, sign, ref=None):
    """the strip's section: sheet 0.33 on the grip; 1.2 in from the edge a 0.12 rib lifts the outer lip, whose tip stands Squeeze above the seam"""
    q = {"e": (0, 0), "t": (0, .07), "T": (0, .47), "R": (1.2, .45), "S": (1.7, .33), "I": (4, .33), "i": (4, 0), "r": (1.2, 0), "k": (1.2, .12)}
    pt = lambda a, z: (edge + sign * a, P, z) if n_axis == "x" else (P, edge + sign * a, z)
    A = {k: pt(*v) for k, v in q.items() if k != "e"}
    al = "along_x" if n_axis == "x" else "along_y"
    ax = n_axis
    return SK(name, plane, A, poly("t", "T", "R", "S", "I", "i", "r", "k"),
              [("along_z", "t_T"), (al, "S_I"), ("along_z", "I_i"), (al, "i_r"), ("along_z", "r_k"), ("same_" + ax, "r", "R"), ("same_z", "O", "r")],
              {"Edge": (ax, "O", "t", abs(edge)), "Tip_Under": ("z", "O", "t", .07), "Tip_T": ("len", "t_T", .4), "Lip_L": (ax, "t", "k", 1.2), "Rib_H": ("len", "r_k", .12), "Rib_Top": ("z", "O", "R", .45), "Ramp_L": (ax, "R", "S", .5), "Sheet_T": ("len", "I_i", .33), "Band_W": (ax, "t", "I", 4)},
              why={"Rib_H": "a little more than one print layer"})


def ext(sk, name, depth, dn="Width", **k):
    done(extrude_named(d, sk, name, depth, dn, **k))


with quiet():
    # ---- round the side woods: one sweep a side along the visible edge
    for s, tag, x0 in ((1, "Left", 26.25), (-1, "Right", 39.8)):
        t0 = math.tan(math.radians(2.65))
        y0 = 22.1 + (x0 - 25.55) * t0
        SK("Sketch_Path" + tag, TOP, XY(s=(x0, s * y0), a=(25.55, s * 22.1), b=(17.5, s * 21.25), c=(11.5, s * 19.4), e=(7.75, s * 16.2), f=(4.6, s * 9.25), A=(29, s * -51.8), B=(19.6, s * .4), C=(15.1, s * 10.1), D=(24, s * 6.6)),
           {"Front": ("line", "s", "a"), "Arc1": ("arc", "A", "a", "b", "ccw" if s > 0 else "cw"), "Arc2": ("arc", "B", "b", "c", "ccw" if s > 0 else "cw"), "Arc3": ("arc", "C", "c", "e", "ccw" if s > 0 else "cw"), "Arc4": ("arc", "D", "e", "f", "ccw" if s > 0 else "cw"), "Level": ("c-line", "O", "u")} | {},
           chain("Front", "Arc1", "Arc2", "Arc3", "Arc4") + [("along_x", "Level")],
           {"Start_X": ("x", "O", "s", x0), "Edge_Y": ("y", "O", "a", 22.1), "Front_A": ("angle", "Level", "Front", 2.65), "Front_X": ("x", "O", "a", 25.55), "Arc1_R": ("rad", "Arc1", 74), "Arc1_X": ("x", "O", "b", 17.5), "Arc2_R": ("rad", "Arc2", 21), "Arc2_X": ("x", "O", "c", 11.5),
            "Arc3_R": ("rad", "Arc3", 10), "Arc3_X": ("x", "O", "e", 7.75), "Arc4_R": ("rad", "Arc4", 20), "End_Y": ("y", "O", "f", 9.25), "Level_L": ("len", "Level", 20)}, why={"Front_A": "the wood's own side line"}) if False else None
