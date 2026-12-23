"""Run by sw_run_script with PX2 open read-only (Preload, stowed): triangles (frame B, mm) of every part that can come near a cushion.
state["cu_out"] = the .npz to write. Saves no CAD file."""
import numpy as np
d = active_doc()
assert d.GetTitle().startswith("PX2"), d.GetTitle()
out, skipped = {}, []
for c in components(d, top_only=False):
    n = c.Name2
    if c.GetSuppression2() == 0 or (c.GetChildren() or []) or n.startswith(("A. Strings", "A. Cam", "MirrorA. Cam")):
        continue
    b = c.GetBox(False, False)
    if not b or b[1] * 1e3 > 18 or b[4] * 1e3 < -18:
        continue
    T = c.Transform2.ArrayData
    R, t = np.array(T[:9]).reshape(3, 3), np.array(T[9:12])
    tri = []
    try:
        bs = c.GetBodies3(0)
        if isinstance(bs, tuple) and bs and isinstance(bs[0], (tuple, list)):
            bs = bs[0]
        for body in bs or []:
            for f in cast(body, "IBody2").GetFaces() or []:
                v = cast(f, "IFace2").GetTessTriangles(True)
                if v:
                    tri.append(np.array(v, float).reshape(-1, 3, 3))
    except Exception as e:
        skipped.append((n, str(e)[:80]))
        continue
    if not tri:
        skipped.append((n, "no triangles"))
        continue
    p = np.concatenate(tri) @ R + t
    out[n.replace("/", "~")] = (p * 1e3).astype("f4")
np.savez(state["cu_out"], **out)
result = {"parts": len(out), "tri": int(sum(len(v) for v in out.values())), "skipped": skipped}
