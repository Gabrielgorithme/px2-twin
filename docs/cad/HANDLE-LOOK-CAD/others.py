"""Lever, key and both halves of the folding handle: bevels of docs/handles/look/CAD.md section 2, one feature per size. state["parts"]: which; state["save"]: save at the end. Edge places: docs/handles/look/others.py."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-LOOK-CAD/lib.py").read())
ARM_OUT = [(-61.72, -16.99), (-47.93, -8.05), (-39.11, -5.18), (-37.37, -2.97), (-34.36, -1.70)]
ARM_IN = [(-61.85, -17.78), (-47.93, -8.05), (-39.11, -5.18), (-37.37, -2.97), (-21.62, 2.44), (-6.15, 7.39), (-5.08, 7.46), (-0.86, 7.28)]
LEVER = [(-5.20, -10.67), (-5.83, -3.65), (-2.88, 4.69), (9.22, 2.20), (16.79, -0.81), (10.36, -9.41), (9.52, -7.49), (6.44, -6.59), (3.23, -6.49), (1.61, -8.66), (-0.45, -11.36)]
JOB = {
    "HandleBoneLeft": [("ArmTopOut_C", 1.0, [(x, 9.2, z) for x, z in ARM_OUT]), ("ArmTopIn_C", 0.5, [(x, 4.2, z) for x, z in ARM_IN])],
    "HandleBoneRight": [("ArmTopOut_C", 1.0, [(x, -9.2, z) for x, z in ARM_OUT]), ("ArmTopIn_C", 0.5, [(x, -4.2, z) for x, z in ARM_IN])],
    "HandleLever": [("LeverFace_C", 0.5, [(x, 3.0, z) for x, z in LEVER]), ("LeverLip_C", 0.5, [(19.43, 5.8, -2.74), (13.17, 5.8, -2.89)])],
    "HandleKey": [("KeyEnd_C", 0.3, [(27.2, s * 7, 13.1) for s in (1, -1)] + [(9.2, s * 14.4, 0) for s in (1, -1)])],
}


def edges_at(pts, tol=0.35):
    """the model edges nearest rounded places, each once -> places exactly on them"""
    import sketch_intent as SI
    out, seen = [], []
    E = [cast(e, "IEdge") for b in SI._H().body_list(d) for e in b.GetEdges()]
    for p in pts:
        q = [v / 1e3 for v in p]
        r = [(math.dist(e.GetClosestPointOn(*q)[:3], q) * 1e3, i) for i, e in enumerate(E)]
        dist, i = min(r)
        assert dist < tol, (p, dist)
        if i not in seen:
            seen.append(i)
            out.append(tuple(v * 1e3 for v in E[i].GetClosestPointOn(*q)[:3]))
    return out


for n in state.get("parts") or JOB:
    d = begin(n)
    v0 = mass(d)["volume_mm3"]
    with quiet():
        for name, c, pts in JOB[n]:
            at = edges_at(pts)
            print(name, "edges", len(at))
            chamfer(name, at, c, name, tangent=False)
            print("  faces", len(feature(d, name).GetFaces() or ()))
        print(n, v0, "->", mass(d)["volume_mm3"], rebuild(d))
        if state.get("save"):
            save(d, strict=False)
        else:
            print(d.Extension.SaveAs3((STEP + "/" + n + "_mem.step").replace("/", "\\"), 0, 3, None, None, 0, 0))
