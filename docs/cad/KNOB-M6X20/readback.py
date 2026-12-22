"""KNOB-M6X20-CAD: read-back of the saved files, run inside SolidWorks (sw_run_script). Opens a renamed copy of the
saved A. Handles.SLDASM (COPY), so it reads what is on disk, not the session's live document. Saves nothing."""
COPY = r"C:\PX2work\wt2\w2\scratch\scr_KNOB_readback_Handles.SLDASM"
LIVE = r"C:\Users\gabri\OneDrive\PX2\Assemblies\A. Handles.SLDASM"


def planes(c):
    """z (assembly frame, mm) of every horizontal planar face of a component"""
    t = c.Transform2.ArrayData
    zs = []
    for b in bodies(c):
        for f in b.GetFaces():
            s = f.GetSurface()
            if s.IsPlane() and abs(f.Normal[2]) > .999:
                zs.append(round((f.GetBox()[2] * t[8] + t[11]) * 1e3, 3))
    return min(zs), max(zs)


dep = swApp.GetDocumentDependencies2(LIVE, False, False, False)
disk = [x for x in dep if "Countersunk" in x and "M6" in x]
d = open_doc(COPY)
a = active_doc()
out = {"on_disk_references": disk, "whats_wrong": whats_wrong(a), "screws": {}}
for i in "12":
    s, n, w = (comp(a, x + "-" + i) for x in ("M6x20 Countersunk", "M6 Nut", "M6 Washer"))
    zs, zn, zw = planes(s), planes(n), planes(w)
    out["screws"][s.Name2] = {
        "file": os.path.basename(s.GetPathName()), "x_y_mm": [round(v * 1e3, 4) for v in s.Transform2.ArrayData[9:11]],
        "head_z": zs[1], "tip_z": zs[0], "length_mm": round(zs[1] - zs[0], 3), "nut_z": zn, "washer_z": zw,
        "in_nut_mm": round(min(zn[1], zs[1]) - max(zn[0], zs[0]), 3), "tip_below_nut_mm": round(zn[0] - zs[0], 3)}
out["mates"] = [(m["name"], m["type"], m["suppressed"], m["error"], sorted(str(e["composant"]) for e in m["entities"]))
                for m in mates(a) if any("M6x20" in str(e["composant"]) for e in m["entities"])]
out["n_mates"] = len(mates(a))
out["old_screw_left"] = [c.Name2 for c in comps(a, "M6x16 Countersunk")]
result = out
