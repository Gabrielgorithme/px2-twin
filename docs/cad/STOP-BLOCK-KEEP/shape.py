"""STOP-BLOCK-KEEP: the clip's outline, in the block's own sketch frame (part y, z; mm). Also the FE geometry (gmsh OCC).

The bar's corners are BackerFlatHSS2x4's (docs/cad/SEAR-BACKER.md). u runs along the bar towards pin D, n from the bar's
front face to its back.
"""
import math

T = 1.2                     # wall of the clip
LIP = 2.5                   # how far it reaches over the bar's back
X0, X1 = 3.45, 8.1          # clip along the extrusion (part x); the block is 0..8.1
F0, F1 = (6.0, 2.8477), (9.75, 5.5069)              # the block's back, on the bar's front face
S = (8.8912, 7.3497)                                # the bar's back corner at pin D
_l = math.dist(F0, F1)
U = ((F1[0] - F0[0]) / _l, (F1[1] - F0[1]) / _l)
N = (-U[1], U[0])
F = (S[0] - 2 * N[0], S[1] - 2 * N[1])              # the bar's front corner at pin D


def off(p, u, n):
    return (p[0] + u * U[0] + n * N[0], p[1] + u * U[1] + n * N[1])


def corners():
    """Clip outline: A on the block's side face, B-C arc round F, D-E arc round S, G-H the lip's end, then S, F, F1."""
    b = off(F, 0, -T)
    a = off(b, (9.75 - b[0]) / U[0], 0)
    return {"A": a, "B": b, "C": off(F, T, 0), "D": off(S, T, 0), "E": off(S, 0, T), "G": off(S, -LIP, T),
            "H": off(S, -LIP, 0), "S": S, "F": F, "F1": F1}


BLOCK = [(6.0, 0.0), (9.75, 0.0), F1, F0]


def build(gmsh, clip=True):
    occ = gmsh.model.occ

    def prism(loop, x0, x1):
        s = occ.addPlaneSurface([occ.addCurveLoop(loop)])
        return occ.extrude([(2, s)], x1 - x0, 0, 0)[1]

    pt = [occ.addPoint(0, *p) for p in BLOCK]
    body = prism([occ.addLine(pt[i], pt[(i + 1) % 4]) for i in range(4)], 0.0, 8.1)
    if clip:
        c = {k: occ.addPoint(X0, *v) for k, v in corners().items()}
        ln = occ.addLine
        ring = [ln(c["A"], c["B"]), occ.addCircleArc(c["B"], c["F"], c["C"]), ln(c["C"], c["D"]),
                occ.addCircleArc(c["D"], c["S"], c["E"]), ln(c["E"], c["G"]), ln(c["G"], c["H"]), ln(c["H"], c["S"]),
                ln(c["S"], c["F"]), ln(c["F"], c["F1"]), ln(c["F1"], c["A"])]
        occ.fuse([body], [prism(ring, X0, X1)])


if __name__ == "__main__":
    for k, v in corners().items():
        print(k, tuple(round(x, 4) for x in v))
