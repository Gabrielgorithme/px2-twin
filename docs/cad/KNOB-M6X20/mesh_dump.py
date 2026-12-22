"""KNOB-M6X20-CAD: tessellation of every visible part near the knobs, Load and Preload, read from the open PX2 (sw_run_script).
Writes scratch/knob_mesh.npz (frame B, mm; ignored by git) and the widest |y| of the moving assemblies. Saves nothing."""
import numpy as np
px = as_specific(activate("PX2"))
md = cast(px, "IModelDoc2")
start = cast(md.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name
lo, hi = np.array([-245, -90, -40.]), np.array([-140, 90, 45.])
out, wide = {}, {}
try:
    for cfg in ("Preload", "Load"):
        with quiet():
            md.ShowConfiguration2(cfg)
        for c in comps(md):
            if c.GetSuppression2() not in (2, 3) or c.GetChildren():
                continue
            b = c.GetBox(False, False)
            if not b:
                continue
            b = np.array(b) * 1e3
            top = c.Name2.split("/")[0]
            if b[2] < 10.4 and b[5] > 1.5:
                wide.setdefault(cfg, {}).setdefault(top, []).append((round(float(max(abs(b[1]), abs(b[4]))), 2), c.Name2))
            if np.any(b[:3] > hi) or np.any(b[3:] < lo):
                continue
            t = np.array(c.Transform2.ArrayData[:12])
            tri = []
            for bd in bodies(c):
                for f in bd.GetFaces():
                    q = f.GetTessTriangles(True)
                    if q:
                        tri.append(np.array(q).reshape(-1, 3))
            if tri:
                p = np.vstack(tri) @ t[:9].reshape(3, 3) + t[9:12]
                out[cfg + "|" + c.Name2] = (p * 1e3).reshape(-1, 3, 3)
finally:
    with quiet():
        md.ShowConfiguration2(start)
np.savez(r"C:\PX2work\wt2\w2\scratch\knob_mesh.npz", **{k.replace("/", "~"): v for k, v in out.items()})
result = {"parts": {k: len(v) for k, v in out.items()},
          "widest_y": {c: {k: sorted(v, reverse=True)[0] for k, v in d.items()} for c, d in wide.items()}}
