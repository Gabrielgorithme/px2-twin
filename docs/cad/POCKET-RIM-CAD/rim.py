"""POCKET-RIM-CAD: the carriage notch's front edge moves out, in the sketch that draws it. Runs inside SolidWorks (sw_run_script).
state["rim_root"]: CAD folder (a copy, or his own); state["rim_nose"]: new Nose_X of SliderBody_SlotMaster, sketch MidPocket, mm; state["rim_save"]: save the three files.
Every part that takes something from the master is compared before and after: volume, faces, vertices. Only the two MidPlateV2 may differ."""
ROOT = state["rim_root"]; MASTER = "SliderBody_SlotMaster"; OWN = ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2")
swApp.CloseAllDocuments(True)
P = lambda n: ROOT + "\\Components\\" + n + ".SLDPRT"
def deps(p):
    r = swApp.GetDocumentDependencies2(p, True, False, False) or []
    return {os.path.splitext(os.path.basename(x))[0].lower() for x in r[::2]}
if "rim_kids" not in state:
    ALL = {os.path.splitext(f)[0]: deps(P(os.path.splitext(f)[0])) for f in os.listdir(ROOT + "\\Components") if f.lower().endswith(".sldprt") and "~$" not in f}
    kids, new = {MASTER.lower()}, True
    while new:
        new = [n for n, s in ALL.items() if n.lower() not in kids and s & kids]; kids |= {n.lower() for n in new}
    state["rim_kids"] = [n for n in ALL if n.lower() in kids and n != MASTER]
KIDS = [OWN[0], OWN[1]] + [n for n in sorted(state["rim_kids"]) if n not in OWN]
print("take something from the master, directly or not:", KIDS)
def solid(d):
    pts, nf, vol = [], 0, 0.0
    for b in cast(as_specific(d), "IPartDoc").GetBodies2(0, False) or []:
        b = cast(b, "IBody2"); nf += b.GetFaceCount(); vol += b.GetMassProperties(1)[3] * 1e9
        for v in b.GetVertices() or []: pts.append(tuple(round(x * 1e3, 4) + 0.0 for x in cast(v, "IVertex").GetPoint()))
    import hashlib
    return dict(volume_mm3=round(vol, 3), faces=nf, vertices=len(pts), points_sha=hashlib.sha256(json.dumps(sorted(pts)).encode()).hexdigest()[:16])
def corners(d):
    o = []
    for g in cast(feature(d, "MidPocket").GetSpecificFeature2(), "ISketch").GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if g.GetType() == 1: o.append((g.GetName(), round(cast(g, "ISketchArc").GetRadius() * 1e3, 3)))
    return o
m = activate(open_doc(P(MASTER))); D = {n: open_doc(P(n)) for n in KIDS}
ours = lambda: [x.GetPathName() for x in docs() if not x.GetPathName().lower().startswith(ROOT.lower())]
assert not ours(), ours()
before, tree, inv, err0 = {n: solid(d) for n, d in D.items()}, {n: [f.Name for f in features(d)] for n, d in D.items()}, {n: inventory(D[n]) for n in OWN}, {n: len(whats_wrong(d)) for n, d in D.items()}
assert not whats_wrong(m)
activate(m); old = dim(m, "Nose_X@MidPocket")
with quiet():
    print(set_dim(m, "Nose_X@MidPocket", value_mm=state["rim_nose"])); print("master errors", rebuild(m), "arcs", corners(m))
    for n in KIDS:
        activate(D[n]); D[n].ForceRebuild3(False)
after = {n: solid(d) for n, d in D.items()}
for n in KIDS:
    print(n, "SAME" if after[n] == before[n] else "CHANGED", before[n], "->" if after[n] != before[n] else "", after[n] if after[n] != before[n] else "", "errors", err0[n], len(whats_wrong(D[n])), "tree same", tree[n] == [f.Name for f in features(D[n])])
for n in OWN: print(n, inventory_diff(inv[n], inventory(D[n])), part_check(D[n]))
assert not ours(), ours()
ok = all(after[n] == before[n] for n in KIDS if n not in OWN) and all(after[n] != before[n] for n in OWN) and not whats_wrong(m) and not any(whats_wrong(D[n]) for n in OWN)
print("only the two inner plates changed, 0 errors:", ok)
result = dict(nose_X=state["rim_nose"], before=before, after=after, ok=ok, arcs=corners(m))
if state["rim_save"]:
    assert ok
    for x in (m, D[OWN[0]], D[OWN[1]]): print(save_verified(x))
