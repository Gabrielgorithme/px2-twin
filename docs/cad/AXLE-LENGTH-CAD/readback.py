"""Read-back of the cam axle in both cam assemblies: rebuild errors, axle ends and bore floors along the axle (from the axle's middle),
closest distances and overlaps. Opens his files, saves nothing, closes them. Run: sw_run_script(path=<this file>); result = the numbers."""
import hashlib
import numpy as np

ROOT = "C:/Users/gabri/OneDrive/PX2/"
FILES = ["Bearings/6X25.SLDPRT", "Bearings/Mirror6X25.SLDPRT", "Assemblies/A. Cam.SLDASM", "Assemblies/MirrorA. Cam.SLDASM"]


def shas():
    return {f: hashlib.sha256(open(ROOT + f, "rb").read()).hexdigest() for f in FILES}


def frame(c):
    a = np.array(c.Transform2.ArrayData)
    return a[:9].reshape(3, 3), a[9:12] * 1e3          # row vectors: p_asm = p @ R + t


def planes(c):
    """(centre, normal, face) of each flat face, assembly frame, mm. Component bodies are in the part's own frame."""
    R, t = frame(c)
    r = c.GetBodies3(0, 0)
    out = []
    for b in (r[0] if isinstance(r, tuple) and isinstance(r[0], (list, tuple)) else r):
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsPlane():
                p = np.array(s.PlaneParams)
                out.append((p[3:6] * 1e3 @ R + t, p[:3] @ R, f, R, t))
    return out


def read(path):
    with opened(path) as d:
        d = cast(d, "IModelDoc2")
        d.ForceRebuild3(False)
        axle = [c for c in comps(d) if "6X25" in c.Name2.upper()]
        assert len(axle) == 1, [c.Name2 for c in axle]
        axle = axle[0]
        box = [x * 1e3 for x in axle.GetBox(False, False)]
        mid = (np.array(box[:3]) + np.array(box[3:])) / 2
        flats = planes(axle)
        u = flats[0][1]
        ends = sorted(float((p - mid) @ u) for p, n, *_ in flats if abs(n @ u) > 0.9999)
        floors = {}
        for c in comps(d):
            if "CLAMP" not in c.Name2.upper():
                continue
            for p, n, f, R, t in planes(c):
                if abs(n @ u) < 0.9999:
                    continue
                s = float((p - mid) @ u)
                e1 = np.cross(u, [1.0, 0, 0] if abs(u[0]) < 0.9 else [0, 1.0, 0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(u, e1)
                for k in range(8):                        # half bores: probe 1.5 mm off the axis, all round
                    off = 1.5 * (np.cos(k * np.pi / 4) * e1 + np.sin(k * np.pi / 4) * e2)
                    q = ((mid + s * u + off) - t) @ R.T / 1e3        # that point, back in the part's frame
                    hit = np.array(f.GetClosestPointOn(*[float(x) for x in q])[:3])
                    if np.linalg.norm(hit - q) < 1e-6:
                        floors.setdefault(c.Name2, []).append(s)
                        break
        out = {"components": [c.Name2 for c in comps(d)], "errors": whats_wrong(d), "axle": axle.Name2, "axle_ends_mm": ends,
               "clamp_floors_mm": floors, "axle_volume_mm3": mass(axle)["volume_mm3"],
               "axle_closest": clearances(d, axle), "axle_overlaps": interference(d, axle)["hits"]}
        seen = {}
        for c in comps(d):
            for h in interference(d, c)["hits"]:
                seen[" | ".join(sorted((h["a"], h["b"])))] = h["volume_mm3"]
        out["all_overlaps_mm3"] = seen
        return out


before = shas()
result = {f: read(ROOT + f) for f in FILES[2:]}
result["sha256"] = before
assert shas() == before, "a file changed"
