"""CAD-RESYNC-1219: read-only re-read of the parts behind CAD-11's cam_grooves_hooks snapshot.

LeftCam, PlateSliderV3 and PlateSliderV3_M are opened read-only one at a time (OpenDoc6 silent + read-only), read and
closed without saving; the CAD file list and each part's sha256 are checked before and after. Nothing is written in
the CAD folder. Same content as CAD-11's raw reads (data/cad_exports/2026-12-01_CAD-11_raw/): feature tree with
dimensions, every sketch's segments (sketch coordinates + sketch->part transform), every face of the body with its
owning feature and analytic surface, mass properties.

    python docs/cad/CAD-RESYNC-1219/cad11_reread.py <out_dir>
Labels: measured (CAD read-back). Units mm, mm2, mm3, deg.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, ".")
from tools import cad_sync_sw as S  # noqa: E402

PARTS = {"LeftCam": "Components/LeftCam.SLDPRT", "PlateSliderV3": "Components/PlateSliderV3.SLDPRT",
         "PlateSliderV3_M": "Components/PlateSliderV3_M.SLDPRT"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def r(v, n=5):
    return [round(x, n) for x in v]


def pt(p):
    p = S.cast(p, "ISketchPoint")
    return r([p.X * 1e3, p.Y * 1e3, p.Z * 1e3])


def dims_of(ft):
    out = []
    dd = ft.GetFirstDisplayDimension()
    while dd is not None:
        dd = S.cast(dd, "IDisplayDimension")
        d = S.cast(dd.GetDimension2(0), "IDimension")
        if d is not None:
            ang = d.GetType() == 1
            out.append([d.FullName, round(d.SystemValue * (180 / math.pi if ang else 1e3), 6)])
        dd = ft.GetNextDisplayDimension(dd)
    return out


def sketch_of(ft):
    sk = S.cast(ft.GetSpecificFeature2(), "ISketch")
    xf = S.cast(sk.ModelToSketchTransform, "IMathTransform")
    xf = S.cast(xf.Inverse(), "IMathTransform")
    a = list(xf.ArrayData)
    segs = []
    for s in sk.GetSketchSegments() or ():
        s = S.cast(s, "ISketchSegment")
        t = s.GetType()
        e = {"type": int(t), "constr": bool(s.ConstructionGeometry), "len": round(s.GetLength() * 1e3, 6)}
        if t == 0:
            ln = S.cast(s, "ISketchLine")
            e.update(p0=pt(ln.GetStartPoint2()), p1=pt(ln.GetEndPoint2()))
        elif t == 1:
            ar = S.cast(s, "ISketchArc")
            e.update(p0=pt(ar.GetStartPoint2()), p1=pt(ar.GetEndPoint2()), c=pt(ar.GetCenterPoint2()),
                     r=round(ar.GetRadius() * 1e3, 6), rot=int(ar.GetRotationDir()))
        segs.append(e)
    return {"sketch_to_model_rowvec": r(a[:9], 6) + r([v * 1e3 for v in a[9:12]], 6), "segments": segs}


def face_rec(f):
    f = S.cast(f, "IFace2")
    s = S.cast(f.GetSurface(), "ISurface")
    try:
        owner = S.cast(f.GetFeature(), "IFeature").Name
    except Exception:  # noqa: BLE001
        owner = None
    b = f.GetBox()
    rec = {"feat": owner, "area": round(f.GetArea() * 1e6, 4), "box": r([v * 1e3 for v in b], 4)}
    if s.IsCylinder():
        p = s.CylinderParams
        rec.update(k="cyl", o=r([v * 1e3 for v in p[0:3]], 4), ax=r(p[3:6], 6), r=round(p[6] * 1e3, 4))
    elif s.IsTorus():
        p = s.TorusParams
        rec.update(k="torus", c=r([v * 1e3 for v in p[0:3]], 4), ax=r(p[3:6], 6), R=round(p[6] * 1e3, 4),
                   r=round(p[7] * 1e3, 4))
    elif s.IsPlane():
        p = s.PlaneParams
        rec.update(k="plane", n=r(p[0:3], 6), p=r([v * 1e3 for v in p[3:6]], 4))
    elif s.IsCone():
        p = s.ConeParams
        rec.update(k="cone", o=r([v * 1e3 for v in p[0:3]], 4), ax=r(p[3:6], 6), r=round(p[6] * 1e3, 4),
                   half_angle_deg=round(math.degrees(p[7]), 4))
    else:
        rec.update(k="other", ident=int(s.Identity()))
    return rec


def read(doc):
    feats, sketches = [], {}
    ft = S.cast(doc.FirstFeature(), "IFeature")
    while ft is not None:
        name, typ = ft.Name, ft.GetTypeName2()
        sup = bool(ft.IsSuppressed())
        feats.append([name, typ, sup, dims_of(ft)])
        if typ in ("ProfileFeature", "3DProfileFeature") and not sup:
            try:
                sketches[name] = sketch_of(ft)
            except Exception as exc:  # noqa: BLE001
                sketches[name] = {"error": str(exc)}
        ft = S.cast(ft.GetNextFeature(), "IFeature")
    faces = []
    for b in S._bodies(doc):
        for f in b.GetFaces() or ():
            faces.append(face_rec(f))
    return {"features": feats, "sketches": sketches, "faces": faces, "n_bodies": len(S._bodies(doc)),
            "mass": S._mass_props(doc), "box_mm": S._box(doc)}


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    before = S.cad_file_list()
    sw = S.connect()
    if [d for d in S.open_documents(sw) if d["dirty"]]:
        raise SystemExit("STOP: unsaved documents open in SolidWorks; not touching them")
    meta = {}
    for name, rel in PARTS.items():
        path = S.PX2_DIR / rel
        h0 = sha(path)
        doc = S.open_part(sw, path)
        try:
            rec = read(doc)
        finally:
            S.close_doc(sw, doc)
        h1 = sha(path)
        st = path.stat()
        import datetime as _dt
        rec["source"] = {"cad": rel, "sha256": h1, "sha_unchanged": h0 == h1,
                         "mtime": _dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")}
        (out / f"{name}.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
        meta[name] = rec["source"] | {"n_features": len(rec["features"]), "n_faces": len(rec["faces"]),
                                      "volume_mm3": rec["mass"].get("volume_mm3")}
        print(name, meta[name], flush=True)
    after = S.cad_file_list()
    meta["cad_inventory_identical"] = before == after
    (out / "read_meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("inventory identical:", before == after)


if __name__ == "__main__":
    main(sys.argv[1])
