"""Is a re-saved trigger nut still the frozen one? Compares two copies face by face (Gabriel 2027-01-01, lock/3_trigger.md).

Runs inside SolidWorks (sw_run_script path=...), read only. First copy the two files, under these names, to
C:/PX2work/sw_jobs/nutcheck/: nut_old.SLDPRT (from the last backup whose SHA-256 is the frozen one) and nut_new.SLDPRT.
`result["same"]` true: put the new SHA-256 in run2/frozen_cad.json. False: stop and ask Gabriel.
"""
KINDS = ("Plane", "Cylinder", "Cone", "Sphere", "Torus", "Revolution", "Bsurf", "Swept", "Blending", "Offset")
def _kind(s):
    for k in KINDS:
        try:
            if getattr(s, "Is" + k)():
                return k
        except Exception:
            pass
    return "other"


def _params(f, s, k):
    p = {"Plane": "PlaneParams", "Cylinder": "CylinderParams", "Cone": "ConeParams2", "Torus": "TorusParams",
         "Sphere": "SphereParams"}.get(k)
    out = dict(kind=k, area_mm2=f.GetArea() * 1e6, box_mm=[v * 1e3 for v in f.GetBox()], edges=f.GetEdgeCount(), loops=f.GetLoopCount())
    if p:
        out["params"] = list(getattr(s, p))
    return out


def _extents(bs):
    box = [[None] * 3, [None] * 3]
    for i in range(3):
        for s in (-1, 1):
            d = [0, 0, 0]
            d[i] = s
            vals = []
            for b in bs:
                r = b.GetExtremePoint(*d)
                if not r[0]:
                    raise RuntimeError("GetExtremePoint failed")
                vals.append(r[1 + i] * 1e3)
            if vals:
                box[0 if s < 0 else 1][i] = min(vals) if s < 0 else max(vals)
    return box


def _measure(d, cfg, deep):
    part = cast(d, "IPartDoc")
    solid = [cast(b, "IBody2") for b in (part.GetBodies2(0, False) or ())]
    sheet = [cast(b, "IBody2") for b in (part.GetBodies2(1, False) or ())]
    rec = dict(solid_bodies=len(solid), sheet_bodies=len(sheet))
    m = part.GetMaterialPropertyName2(cfg)
    rec["material"] = (m[0] if isinstance(m, tuple) else m) or None
    faces = []
    for b in solid + sheet:
        for f in b.GetFaces() or ():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            k = _kind(s)
            faces.append(_params(f, s, k) if deep else [k, f.GetArea() * 1e6])
    rec.update(n_faces=len(faces), n_edges=sum(b.GetEdgeCount() for b in solid + sheet), faces=faces)
    if solid or sheet:
        rec["box_mm"] = _extents(solid + sheet)
    if solid:
        mp = cast(cast(d.Extension, "IModelDocExtension").CreateMassProperty2(), "IMassProperty2")
        mp.UseSystemUnits = True
        mp.Recalculate()
        rec.update(volume_mm3=mp.Volume * 1e9, area_mm2=mp.SurfaceArea * 1e6, mass_g=mp.Mass * 1e3, com_mm=[v * 1e3 for v in mp.CenterOfMass])
    return rec

R={}
for n in ("old","new"):
    p=r"C:\PX2work\sw_jobs\nutcheck\nut_%s.SLDPRT"%n
    with opened(p) as d:
        cfg=d.ConfigurationManager.ActiveConfiguration.Name
        R[n]=dict(cfg=cfg,**_measure(d,cfg,True))
json.dump(R,open("C:/PX2work/sw_jobs/nutcheck/read.json","w"),default=str)
a,b=R["old"],R["new"]
def fl(v): return [float(x) for w in v for x in fl(w)] if isinstance(v,(list,tuple)) else [float(v)]
g={k:max(abs(x-y) for x,y in zip(fl(a[k]),fl(b[k]))) for k in ("volume_mm3","area_mm2","mass_g","com_mm","box_mm","n_faces","n_edges")}
def far(f,h):
    if f["kind"]!=h["kind"] or f["edges"]!=h["edges"]: return 9e9
    return max(abs(x-y) for x,y in zip(fl([f["area_mm2"],f["box_mm"],f.get("params",[])]),fl([h["area_mm2"],h["box_mm"],h.get("params",[])])))
faces=[far(f,h) for f,h in zip(a["faces"],b["faces"])]
same = (len(a["faces"]) == len(b["faces"]) > 0 and a["solid_bodies"] == b["solid_bodies"] and a["sheet_bodies"] == b["sheet_bodies"]
        and a["material"] == b["material"] and max(g.values()) < 1e-6 and max(faces) < 1e-6)
result = dict(same=same, material=[a["material"], b["material"]], volume_mm3=a["volume_mm3"], gaps=g,
              faces=[len(a["faces"]), len(b["faces"])], worst_face=max(faces))
