"""CAD-STALE (from SEAR-CAD session 9's readback.py, unchanged except the targets, roller cylinders and the hashes): read-only read-back of Gabriel's UNTOUCHED CAD (PX2.SLDASM, Load, as saved, no rebuild).

Planar side faces of the trigger halves, sear and frame plates, as edge polylines plus exact line/arc data, in each
part's model frame (mm) and the component placement; Sketch1 of TriggerLeft (model mm). Opened read-only, closed
without saving. Usage: python docs/cad/CAD-STALE/readback.py <out.json> [order] close
"""
import hashlib
import json
from pathlib import Path
import math
import sys
import time

sys.path.insert(0, ".")
from tools import cad_sync_sw as S  # noqa: E402

TARGETS = ("TriggerLeft-1", "TriggerRight-1", "Sear-1", "SliderBody_MidPlateV2-1", "SliderBody_OutPlateV2-1",
           "MirrorSliderBody_MidPlateV2", "MirrorSliderBody_OutPlateV2", "SliderBody_MidPlate2-1", "SearRoller", "TriggerSpringSupport",
           "Tensioner-1", "HandleLeft-1")


def edge_rec(e):
    e = S.cast(e, "IEdge")
    c = S.cast(e.GetCurve(), "ICurve")
    cp = list(e.GetCurveParams2())
    p0, p1 = cp[0:3], cp[3:6]
    rec = {}
    if c.IsLine():
        rec = {"t": "line", "p0": [v * 1e3 for v in p0], "p1": [v * 1e3 for v in p1]}
        pts = [p0, p1]
    else:
        if c.IsCircle():
            cc = list(c.CircleParams)  # centre(3) axis(3) r
            rec = {"t": "arc", "c": [v * 1e3 for v in cc[0:3]], "ax": cc[3:6], "r": cc[6] * 1e3,
                   "p0": [v * 1e3 for v in p0], "p1": [v * 1e3 for v in p1]}
        else:
            rec = {"t": "other", "p0": [v * 1e3 for v in p0], "p1": [v * 1e3 for v in p1]}
        t0, t1 = cp[6], cp[7]
        n = 48
        pts = [list(c.Evaluate2(t0 + (t1 - t0) * k / n, 0))[:3] for k in range(n + 1)]
        if math.dist(pts[0], p0) > 1e-7 or math.dist(pts[-1], p1) > 1e-7:
            rec["param_warning"] = [math.dist(pts[0], p0), math.dist(pts[-1], p1)]
        if c.IsCircle() and math.dist(p0, p1) < 1e-9 and abs(t1 - t0) < 1e-9:
            cc = list(c.CircleParams)
            # full circle in its plane: two orthonormal vectors
            a = cc[3:6]
            u = [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0]
            w = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0]]
            n = math.sqrt(sum(v * v for v in w)); w = [v / n for v in w]
            v2 = [a[1] * w[2] - a[2] * w[1], a[2] * w[0] - a[0] * w[2], a[0] * w[1] - a[1] * w[0]]
            pts = [[cc[i] + cc[6] * (math.cos(t) * w[i] + math.sin(t) * v2[i]) for i in range(3)]
                   for t in [2 * math.pi * k / 72 for k in range(73)]]
    try:
        cpd = S.cast(e.GetCurveParams3(), "ICurveParamData")
        rec["sense"] = bool(cpd.Sense)
        rec["sp"] = [round(v * 1e3, 6) for v in cpd.StartPoint]
        rec["ep"] = [round(v * 1e3, 6) for v in cpd.EndPoint]
    except Exception as exc:  # noqa: BLE001
        rec["sense_err"] = str(exc)[:80]
    rec["pts"] = [[round(v * 1e3, 5) for v in p] for p in pts]
    for k in ("p0", "p1", "c"):
        if k in rec:
            rec[k] = [round(v, 6) for v in rec[k]]
    if "r" in rec:
        rec["r"] = round(rec["r"], 6)
    return rec


def faces(doc):
    out = []
    for b in S._bodies(doc):
        for f in b.GetFaces() or ():
            f = S.cast(f, "IFace2")
            s = S.cast(f.GetSurface(), "ISurface")
            if not s.IsPlane():
                continue
            pp = list(s.PlaneParams)  # normal(3) point(3)
            loops = []
            for lp in f.GetLoops() or ():
                lp = S.cast(lp, "ILoop2")
                loops.append({"outer": bool(lp.IsOuter()), "edges": [edge_rec(e) for e in lp.GetEdges() or ()]})
            try:
                tt = list(f.GetTessTriangles(True))
                tris = [[round(v * 1e3, 5) for v in tt[i:i + 9]] for i in range(0, len(tt), 9)]
            except Exception as exc:  # noqa: BLE001
                tris = str(exc)[:80]
            out.append({"tris": tris, "normal": [round(v, 8) for v in pp[0:3]], "point_mm": [round(v * 1e3, 5) for v in pp[3:6]],
                        "area_mm2": round(f.GetArea() * 1e6, 4), "loops": loops})
    return out


def sketch_segments(doc, name="Sketch1"):
    feat = S.cast(S.cast(doc, "IPartDoc").FeatureByName(name), "IFeature")
    if feat is None:
        return None
    sk = S.cast(feat.GetSpecificFeature2(), "ISketch")
    inv = S.cast(S.cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform")
    A = list(inv.ArrayData)

    def tom(x, y, z=0.0):
        p = [x, y, z]
        return [round((p[0] * A[0] + p[1] * A[3] + p[2] * A[6] + A[9]) * 1e3, 6),
                round((p[0] * A[1] + p[1] * A[4] + p[2] * A[7] + A[10]) * 1e3, 6),
                round((p[0] * A[2] + p[1] * A[5] + p[2] * A[8] + A[11]) * 1e3, 6)]
    segs = []
    for sg in sk.GetSketchSegments() or ():
        sg = S.cast(sg, "ISketchSegment")
        t = sg.GetType()
        rec = {"type": t, "construction": bool(sg.ConstructionGeometry), "id": list(sg.GetID())}
        if t == 0:
            ln = S.cast(sg, "ISketchLine")
            a, b = S.cast(ln.GetStartPoint2(), "ISketchPoint"), S.cast(ln.GetEndPoint2(), "ISketchPoint")
            rec.update(p0=tom(a.X, a.Y, a.Z), p1=tom(b.X, b.Y, b.Z))
        elif t == 1:
            ar = S.cast(sg, "ISketchArc")
            a, b = S.cast(ar.GetStartPoint2(), "ISketchPoint"), S.cast(ar.GetEndPoint2(), "ISketchPoint")
            c = S.cast(ar.GetCenterPoint2(), "ISketchPoint")
            rec.update(p0=tom(a.X, a.Y, a.Z), p1=tom(b.X, b.Y, b.Z), c=tom(c.X, c.Y, c.Z),
                       r=round(ar.GetRadius() * 1e3, 6), dir=int(ar.GetRotationDir()))
        segs.append(rec)
    return {"status": int(sk.GetConstrainedStatus()), "segments": segs, "sketch_to_model": [round(v, 9) for v in A[:12]]}


def main():
    out_path = sys.argv[1]
    sw = S.connect()
    t0 = time.time()
    path = str(S.PX2_ASM)
    doc = sw.GetOpenDocumentByName(path)
    err = warn = "already open"
    if doc is None:
        doc, err, warn = sw.OpenDoc6(path, S.SW_DOC_ASM, S.OPEN_SILENT | S.OPEN_READONLY, "Load", 0, 0)
    if doc is None:
        raise SystemExit(f"open failed {err}")
    doc = S.cast(doc, "IModelDoc2")
    print("opened", round(time.time() - t0, 1), "s", err, warn, flush=True)
    res = {"source": path, "config": "Load", "opened": "read-only, as saved, no rebuild, closed without saving",
           "time": time.strftime("%Y-%m-%d %H:%M"), "parts": {}}
    sw.CommandInProgress = True
    order = sys.argv[2].split(",") if len(sys.argv) > 2 else list(TARGETS)
    try:
        asm = S.cast(doc, "IAssemblyDoc")
        comps = [S.cast(c, "IComponent2") for c in asm.GetComponents(False) or ()]
        comps.sort(key=lambda c: min([i for i, t in enumerate(order) if c.Name2.split("/")[-1].startswith(t)] or [99]))
        seen = set()
        for c in comps:
            nm = c.Name2.split("/")[-1]
            if not any(nm.startswith(t) for t in order) or nm in seen:
                continue
            seen.add(nm)
            md = S.cast(c.GetModelDoc2(), "IModelDoc2")
            if md is None:
                print("no doc", nm); continue
            rec = {"instance": c.Name2, "file": md.GetPathName(), "transform": S._transform(c),
                   "suppressed": int(c.GetSuppression2())}
            rec.update(S.read_part_doc(md, deep=False))
            rec["faces"] = faces(md)
            fp = Path(md.GetPathName())
            rec["file_sha256"] = hashlib.sha256(fp.read_bytes()).hexdigest()
            rec["file_mtime_ns"] = fp.stat().st_mtime_ns
            rec["cyl"] = S._cylinders(md, r_min_mm=0.5)
            if nm.startswith("Trigger"):
                rec["sketch1"] = sketch_segments(md)
            res["parts"][nm] = rec
            with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(res, fh, indent=0)
            print(nm, rec["volume_mm3"], len(rec["faces"]), "faces", round(time.time() - t0, 1), "s", flush=True)
    finally:
        sw.CommandInProgress = False
        if len(sys.argv) > 3 and sys.argv[3] == "close":
            S.close_doc(sw, doc)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=0)
    print("done", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
