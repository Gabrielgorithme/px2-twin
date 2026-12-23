# STOP-BLOCK-KEEP: display triangles of the parts near the stop block, in the block's part frame (sw_run_script, A. Slider
# open and active, read only) -> scratch/sbk/<component>.npy, read by room.py. Input: the block's own Transform2.
import numpy as np
OUT = "C:/PX2work/wt2/w2/scratch/sbk/"
os.makedirs(OUT, exist_ok=True)
d = active_doc()
assert d.GetTitle().startswith("A. Slider"), d.GetTitle()


def frame(c):
    a = cast(c.Transform2, "IMathTransform").ArrayData
    return np.array(a[:9]).reshape(3, 3), np.array(a[9:12]) * 1e3


cs = [c for c in components(d) if c.GetSuppression2() != 0]
Rb, tb = frame([c for c in cs if c.Name2.split("/")[-1] == "StopBlock98A-1"][0])
for c in cs:
    got = c.GetBodies3(0)
    R, t = frame(c)
    T = [np.array(q).reshape(-1, 3) * 1e3 for b in ((got and got[0]) or []) for f in cast(b, "IBody2").GetFaces()
         if (q := cast(f, "IFace2").GetTessTriangles(True))]
    if T:
        V = ((np.vstack(T) @ R + t) - tb) @ Rb.T
        if (V.min(0) < [14, 28, 28]).all() and (V.max(0) > [-6, -15, -15]).all():
            np.save(OUT + c.Name2.replace("/", "__") + ".npy", V)
