"""Run by sw_run_script: for every carriage cushion and configuration, the area a tool coming from the body side (+z) cannot see
(faces that look away from it, the bottom one apart), and body, bore and flange sizes. state["uc"] = {"root": folder, "out": json}. Saves nothing.
Every wall must be parallel to the tool or face it: a slanted or round face elsewhere is reported in `other`."""
rows = []
root = state["uc"]["root"]
for n in ("2x1 Oblong Slider", "2x2 Oblong Slider", "4.3x0 Oblong Slider", "2x1 Oblong Slider Trimmed", "Mirror2x1 Oblong Slider Trimmed"):
    p = root + "/Bearings/" + n + ".SLDPRT"
    was = [w for w in open_windows() if n in str(w)]
    d = activate(open_doc(p))
    assert os.path.normcase(os.path.abspath(d.GetPathName())) == os.path.normcase(os.path.abspath(p)), d.GetPathName()
    first = cast(d.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name
    for cfg in d.GetConfigurationNames():
        d.ShowConfiguration2(cfg)
        planes, walls, other = [], [], []
        for f, i in find_faces(d):
            if i["type"] == "plane" and abs(i["normal"][2]) > 0.9999:
                q = cast(f.GetSurface(), "ISurface").PlaneParams
                planes.append((round(q[5] * 1e3, 4), 1 if i["normal"][2] > 0 else -1, i["area_mm2"]))
            elif i["type"] == "plane" and abs(i["normal"][2]) < 1e-6 or i["type"] == "cylinder" and abs(i["axis"][2]) > 0.9999:
                walls.append((i["type"], round(i.get("radius_mm") or 0, 3), bool(i.get("concave")), round(i["area_mm2"], 3)))
            else:
                other.append(str(i))
        zs = [z for z, _, _ in planes]
        up = 1 if "Mirror" not in n else (1 if max(zs) > -min(zs) else -1)      # the body side of the part's own axis
        down = [(z, a) for z, s, a in planes if s == -up]
        base = min(zs) if up == 1 else max(zs)
        b = as_specific(d).GetPartBox(True)
        rows.append(dict(part=n, config=cfg, undercut_mm2=round(sum(a for z, a in down if abs(z - base) > 1e-4), 3),
                         undercut_from_other_side_mm2=round(sum(a for z, s, a in planes if s == up and abs(z - (max(zs) if up == 1 else min(zs))) > 1e-4), 3),
                         levels_z_mm=sorted(set(zs)), box_mm=[round(v * 1e3, 3) for v in b], bores=sorted({w[1] for w in walls if w[2]}),
                         outer_radii=sorted({w[1] for w in walls if w[0] == "cylinder" and not w[2]}), other=other,
                         volume_mm3=mass(d)["volume_mm3"], wrong=whats_wrong(d)))
    d.ShowConfiguration2(first)
    if not was:
        close_doc(d, only_if_clean=False)
json.dump(rows, open(state["uc"]["out"], "w", encoding="utf-8", newline="\n"), indent=1)
result = rows
