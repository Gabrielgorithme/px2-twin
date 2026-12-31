"""Step 2, parts: measure every part file of one folder in SolidWorks, read-only, nothing saved. Run inside the SolidWorks MCP after
P = dict(root=<folder>, files=[relative paths], out=<json>): for each file, each configuration: volume, area, centre of mass, mass,
material, exact box (IBody2.GetExtremePoint), bodies, faces, edges, and every face as [surface, area]; NutV2 also each face's
parameters. The same code reads the old copy and the file of today; compare.py compares. Resumes: files already in `out` are skipped.
"""
KINDS = ("Plane", "Cylinder", "Cone", "Sphere", "Torus", "Revolution", "Bsurf", "Swept", "Blending", "Offset")
LIMIT_S = P.get("limit_s", 240)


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


def _run():
    out = json.load(open(P["out"], encoding="utf-8")) if os.path.exists(P["out"]) else {}
    t0 = time.time()
    foreign = set()
    for rel in P["files"]:
        if rel in out:
            continue
        if time.time() - t0 > LIMIT_S:
            break
        path = os.path.normpath(os.path.join(P["root"], rel))
        rec = {}
        try:
            d, err, warn = swApp.OpenDoc6(path, 1, 1 | 2, "", 0, 0)
            if d is None:
                raise RuntimeError(f"OpenDoc6 error {err} warning {warn}")
            d = cast(d, "IModelDoc2")
            if os.path.normcase(d.GetPathName()) != os.path.normcase(path):
                raise RuntimeError("another file was opened: " + d.GetPathName())
            rec.update(open=[err, warn], read_only=bool(d.IsOpenedReadOnly()), configs={})
            names = list(d.GetConfigurationNames())
            rec["active"] = cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
            for cfg in [rec["active"]] + sorted(n for n in names if n != rec["active"]):
                if cfg != rec["active"]:
                    d.ShowConfiguration2(cfg)
                now = cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
                rec["configs"][cfg] = _measure(d, cfg, "NutV2" in rel) if now == cfg else dict(error="configuration did not open")
        except Exception as exc:
            rec["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        for x in swApp.GetDocuments() or ():
            q = cast(x, "IModelDoc2").GetPathName()
            if q and not os.path.normcase(q).startswith(os.path.normcase(os.path.normpath(P["root"]))):
                foreign.add(q)
        swApp.CloseAllDocuments(True)
        out[rel] = rec
        with open(P["out"], "w", encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh)
    return dict(done=len(out), of=len(P["files"]), errors={k: v["error"] for k, v in out.items() if "error" in v},
                loaded_from_elsewhere=sorted(foreign), s=round(time.time() - t0, 1))


assert not (swApp.GetDocuments() or ()), "documents are open: not mine to close"
result = _run()
