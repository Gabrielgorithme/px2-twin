# PLATE-ROUNDS-CAD: the two rounds in PlateSliderV3_M (sw_run_script(path=...); set PATH, D_MM, RC_MM, SAVE in `state["prc"]`).
P_ = state["prc"]
R_ = [[-0.987496, 0, -0.157643], [0.157643, 0, -0.987496], [0, -1, 0]]; T_ = [11.770, -7.165, -25.266]     # part -> frame B
def toB(p): return [sum(p[i] * 1e3 * R_[i][j] for i in range(3)) + T_[j] for j in range(3)]
def edges_at(d, ends):
    got = {}
    for e, i in find_edges(d, kind=None):
        c = e.GetCurveParams3(); s, t = toB(c.StartPoint), toB(c.EndPoint)
        for k, (a, b) in ends.items():
            if min(max(math.dist(s, a), math.dist(t, b)), max(math.dist(s, b), math.dist(t, a))) < 0.03:
                got.setdefault(k, []).append(e)
    assert all(len(got.get(k, [])) == 1 for k in ends), {k: len(v) for k, v in got.items()}
    return [got[k][0] for k in ends]
def round_edges(d, edges, r_mm, name):
    d.ClearSelection2(True)
    fm = cast(d.FeatureManager, "IFeatureManager")
    fd = cast(fm.CreateDefinition(C.swFmFillet), "ISimpleFilletFeatureData2")
    fd.Initialize(C.swConstRadiusFillet)
    fd.DefaultRadius = r_mm / 1e3
    fd.PropagateToTangentFaces = False
    fd.OverflowType = C.swFilletOverFlowType_KeepSurface if P_.get("keep_surface") else C.swFilletOverFlowType_Default
    fd.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, edges)
    f = fm.CreateFeature(fd)
    assert f is not None, name + ": no feature"
    f = cast(f, "IFeature"); f.Name = name
    return f
d = open_doc(P_["path"]); activate(d)
v0 = mass(d)["volume_mm3"]
with quiet():
    if abs(P_["D"] - 4.8) > 1e-6:
        set_dim(d, "D1@Sketch_CARW_Counterbore", value_mm=P_["D"])
    lane = edges_at(d, {"window": ([3.617, -8.1, 10.375], [4.183, -8.1, 10.770]), "kink": ([4.183, -8.1, 10.770], [6.044, -8.1, 12.969]),
                        "r3": ([6.044, -8.1, 12.969], [6.215, -8.1, 16.623])})
    round_edges(d, lane, 1.2, "Fillet_LaneToHead_R1.2"); v1 = mass(d)["volume_mm3"]
    fl = [e for e, i in find_edges(d, kind="circle", radius_mm=P_["D"] / 2) if abs(toB(e.GetCurveParams3().StartPoint)[1] + 7.4) < 0.01]
    assert len(fl) == 1, len(fl)
    round_edges(d, fl, P_["rc"], "Fillet_RecessFloor_R%g" % P_["rc"]); v2 = mass(d)["volume_mm3"]
    rebuild(d)
print("volumes", v0, v1, v2, whats_wrong(d), dialogs())
result = {"volumes_mm3": [v0, v1, v2], "check": part_check(d)}
if P_.get("step"): print(export_step(d, P_["step"]))
