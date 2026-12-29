"""HANDLE-LOOK's bow piece (docs/handles/look/bow_look.py) drawn again with the five changes of the second look (12-29): no HeadRim_C and no 11.6 hole, Front_C on the ends and the low side only, Slot_C only at the mouth seen from the rear (x over 36, to the end of Tip1). Its screws (M6x18) are no shape of this part.
-> scratch/look/bow_target.step/.brep, the shape the saved part is compared with. Run: python docs/cad/HANDLE-LOOK-CAD/bow_target.py"""
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / "docs/handles/look"))
import bow_look as L  # noqa: E402
from bow_look import K, occ  # noqa: E402

L.OUT.mkdir(parents=True, exist_ok=True)
_bevel = L.bevel


def bevel(p0, p1, n1, n2, c, more=(4, 4)):
    """Front_C is left out on the four corner faces"""
    if tuple(n1) == (-1, 0, 0) and abs(n2[1]) > .1 and abs(n2[2]) > .1:
        return []
    return _bevel(p0, p1, n1, n2, c, more)


_cut = L.cut
L.bevel = bevel
L.cut = lambda v, *t: _cut(v, *t) if any(t) else v
_soften = K.soften


def soften(v, es, size, how):
    """Slot_C: all round first, then the bevel is kept only past the end of the ears' tip round"""
    if size != L.NEW["Slot_C"] or how != "chamfer":
        return _soften(v, es, size, how)
    plain = occ.copy([(3, v)])[0][1]
    n = _soften(v, es, size, how)
    p = L.ears(6.0)[0]
    r2, rc = np.array(p["r2"], float), np.array(p["rc"], float)
    u = (r2 - rc) / np.linalg.norm(r2 - rc)                          # the cut goes through the round's end, square to the edge
    t = np.array([-u[1], u[0]])
    t = t if t[0] < 0 else -t                                       # towards the bow
    pt = [r2 + u * 8, r2 - u * 3, r2 - u * 3 + t * 40, r2 + u * 8 + t * 40]
    box = L.flat([(q[0], -4.9, q[1]) for q in pt], (0, 9.8, 0))
    lost = occ.cut([(3, plain)], [(3, n)], removeObject=True, removeTool=False)[0]
    back = [e for e in occ.intersect(lost, box)[0] if e[0] == 3]
    print("slot bevel given back on the low side, mm3", round(sum(occ.getMass(*e) for e in back), 2))
    return K.keep(occ.fuse([(3, n)], back)[0])


K.soften = soften
q = dict(L.NEW, HeadRim_C=0)
v = L.build(q)
L.write("target", v)
