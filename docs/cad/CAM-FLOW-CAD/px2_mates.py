"""PX2.SLDASM: the cam's angle mates (Preload: AnglePreloadCam, AnglePreloadRightCam; Load: Angle1, AngleRightCam) held the straight flat of the string rim.
The redrawn cam has that flat in the same place (132.079 deg in the part) as a new face: each mate gets it back, no alignment changes. In Load the new face puts the cam on the other
side of the limb (an angle has two solutions, no error shown), so there the same angle is counted the other way round (42.751 <-> 317.249).
SAVE = False tries it in memory. Run through sw_run_script. Out: scratch/px2_mates.json"""
import numpy as np
P = "C:/Users/gabri/OneDrive/PX2/Assemblies/PX2.SLDASM"
OUT = "C:/PX2work/wt2/w2/scratch/px2_mates.json"
PAIRS = {"Preload": ["AnglePreloadCam", "AnglePreloadRightCam"], "Load": ["Angle1", "AngleRightCam"]}
assert not docs(), [x.GetPathName() for x in docs()]
d = open_doc(P)
rep = {"rows": []}


def show(cfg):
    return d.ShowConfiguration2(cfg)


def flat(c):
    """The rim's straight flat below the groove (z -0.6 to 0.6 on the left cam), as a face of this component."""
    out = []
    for b in bodies(c):
        for f in b.GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsPlane():
                q, bx = s.PlaneParams, f.GetBox()
                if abs(q[2]) < 1e-6 and abs(math.degrees(math.atan2(q[1], q[0])) % 180 - 132.079) < 0.01 and max(abs(bx[2]), abs(bx[5])) < 1e-3 and bx[0] < -0.030:
                    out.append(f)
    assert len(out) == 1, len(out)
    return out[0]


CAMS = ["A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1"]


def turned(pos0, c):
    """Largest change of the cam's rotation matrix against its pose before (0.01 is 0.6 deg)."""
    return round(max(abs(a - b) for a, b in zip(pos0[c][:9], snapshot_positions(d)[c][:9])), 5)


def state_of(n):
    m = [x for x in mates(d) if x["name"] == n][0]
    w = cast(cast(feature(d, n).GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension")
    return dict(mate=n, suppressed=m["suppressed"], error=m["error"], deg=round(math.degrees(w.SystemValue), 4), align=cast(feature(d, n).GetSpecificFeature2(), "IMate2").Alignment)


try:
    activate(d)
    start = cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    for cfg in ("Load", "Preload"):
        assert show(cfg)
        pos0 = snapshot_positions(d)
        d.EditRebuild3()
        before = [state_of(n) for n in PAIRS[cfg]]
        for n in PAIRS[cfg]:
            f = feature(d, n)
            mt = cast(f.GetSpecificFeature2(), "IMate2")
            names = [cast(cast(mt.MateEntity(i), "IMateEntity2").ReferenceComponent, "IComponent2").Name2 for i in range(2)]
            k = [i for i, x in enumerate(names) if "LeftCam" in x][0]
            g = cast(f.GetDefinition(), "IAngleMateFeatureData")
            other = cast(cast(mt.MateEntity(1 - k), "IMateEntity2").Reference, "IFace2")
            ents = [None, None]
            ents[k], ents[1 - k] = flat(comp(names[k])), other
            g.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, ents)
            print(n, names, "flip", g.FlipDimension, "align", g.MateAlignment, "modified", f.ModifyDefinition(g, d, None))
        d.EditRebuild3()
        for n, c in zip(PAIRS[cfg], CAMS):                         # an angle has two solutions: the cam must stand where it stood
            if turned(pos0, c) > 0.01:
                old = state_of(n)["deg"]                           # FlipDimension changes nothing here; the same angle counted the other way round does
                w = cast(cast(feature(d, n).GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension")
                print(n, "was on the other side, turned", turned(pos0, c), old, "->", 360 - old, w.SetSystemValue3(math.radians(360 - old), 1, None))
                d.EditRebuild3()
        rep.setdefault("turned", {})[cfg] = [turned(pos0, c) for c in CAMS]
        pos1 = snapshot_positions(d)
        mv = nothing_moved({"": pos0}, {"": pos1}).get("", [])
        rep["rows"].append(dict(config=cfg, before=before, after=[state_of(n) for n in PAIRS[cfg]], errors=[str(e) for e in whats_wrong(d)],
                                mate_errors=[m["name"] for m in mates(d) if (m["error"] or {}).get("code", 0)], pos=pos1,
                                moved=sorted(((round(m["deplacement_m"] * 1e3, 4), round(m["rotation"], 6), m["composant"]) for m in mv), reverse=True)[:14]))
        rep["rows"][-1]["cams"] = [m for m in ((round(m["deplacement_m"] * 1e3, 4), round(m["rotation"], 7), m["composant"]) for m in mv) if "LeftCam" in m[2]]
    assert start == "Preload" or show(start)                      # the loop ends in Preload
    d.EditRebuild3()
    ok = max(t for v in rep["turned"].values() for t in v) < 0.01 and all(not r["mate_errors"] and not any((a["error"] or {}).get("code", 0) for a in r["after"]) for r in rep["rows"])
    for cfg in ("Load", "Preload"):                                # and it stays there when he changes configuration
        show(cfg)
        d.EditRebuild3()
        ref = [r for r in rep["rows"] if r["config"] == cfg][0]["pos"]
        rep.setdefault("after_switching", {})[cfg] = [turned(ref, c) for c in CAMS] + [str(e) for e in whats_wrong(d)]
        ok = ok and rep["after_switching"][cfg][2:] == [] and max(rep["after_switching"][cfg][:2]) < 0.01
    print("ok", ok, "back in", start, rep["turned"], rep["after_switching"])
    if SAVE and ok:
        rep["saved"] = save_verified(d)
    json.dump(rep, open(OUT, "w"), indent=1, default=str)
finally:
    while docs():
        swApp.CloseDoc(min(docs(), key=lambda q: q.GetType() != 2).GetTitle())
for r in rep["rows"]:
    print({k: v for k, v in r.items() if k != "pos"})
print(rep.get("saved"))
