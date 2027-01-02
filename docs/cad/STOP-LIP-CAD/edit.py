# STOP-LIP-CAD: the lip, drawn in Sketch1 (the sketch that makes the block's back), and its three 0.2 rounds in the fillet that
# is already there. No new feature. Run with sw_run_script(path=...). It does NOT save: save_verified comes after the checks.
# Ligne33 (back) and Ligne16 (side) are kept: ClipSketch hangs on their edges. The 15 short pieces of the landing line become one.
PATH = r"C:\Users\gabri\OneDrive\PX2\Components\StopBlock98A.SLDPRT"
U, N, F0 = (0.81573, 0.57844), (-0.57844, 0.81573), (6.0, 2.8477)
STEP, LIP_T, LIP_H = 0.25, 0.70, 1.20


def at(u, n):
    return (round(F0[0] + u * U[0] + n * N[0], 4), round(F0[1] + u * U[1] + n * N[1], 4))


d = open_doc(PATH)
activate(d)
assert not whats_wrong(d) and abs(mass(d)["volume_mm3"] - 166.667) < 0.01, "not the block this edit was worked out on"
why = "the bar's face as it lies in the MidPlateV2 slots"
with quiet():
    r = sketch_edit(
        d, "Sketch1", remove=["Ligne%d" % i for i in range(1, 16)] + ["Ligne32"],
        points={"Ligne33.end": at(STEP + LIP_T, 0), "L0": (6.0, 0.0), "B0": F0, "P1": at(STEP, 0), "P4": at(STEP, LIP_H),
                "P3": at(STEP + LIP_T, LIP_H)},
        entities={"Landing": ("line", "L0", "Ligne16.start"), "SearSide": ("line", "B0", "L0"), "BackStep": ("line", "B0", "P1"),
                  "LipSear": ("line", "P1", "P4"), "LipTop": ("line", "P4", "P3"), "LipBar": ("line", "P3", "Ligne33.end")},
        relations=[("coincident", "O", "Landing"), ("along_y", "Landing"), ("along_z", "SearSide"), ("collinear", "BackStep", "Ligne33"),
                   ("perpendicular", "LipSear", "BackStep"), ("parallel", "LipBar", "LipSear"), ("parallel", "LipTop", "Ligne33")],
        dims={"Block_Y": ("dist", "SearSide", "O", 6.0), "Block_W": ("dist", "Ligne16", "SearSide", 3.75),
              "Back_LowH": ("len", "SearSide", 2.8477),
              "Lip_Step": ("len", "BackStep", STEP), "Lip_T": ("dist", "LipBar", "LipSear", LIP_T), "Lip_H": ("len", "LipSear", LIP_H)},
        why={"Back_LowH": why})
    print(dim_rename(d, "D46@Sketch1", "Back_HighH", why=why))
    print("sketch", r)
    print("rebuild", rebuild(d), whats_wrong(d))

# The fillet keeps its 9 edges and gets 3: the lip's two free edges and its foot on the bar's side (the bar's edge is broken 0.25).
# The foot on the sear's side stays sharp: the 0.25 step has no room for a second 0.2 beside the one on the block's corner.
WANT = [F0, (6.0, 0.0), (9.75, 0.0), (9.75, 4.0358), (9.75, 5.5069), (10.0481, 5.7183), (8.8913, 7.3498), (6.852, 5.9037), (6.1578, 6.8825),
        at(STEP, LIP_H), at(STEP + LIP_T, LIP_H), at(STEP + LIP_T, 0)]
f = feature(d, "Congé1")
fd = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
assert fd.AccessSelections(d, None)
ok = False
try:
    got = []
    for b in bodies(d):
        for e in b.GetEdges():
            e = cast(e, "IEdge")
            if not e.GetStartVertex():
                continue
            p, q = (cast(v, "IVertex").GetPoint() for v in (e.GetStartVertex(), e.GetEndVertex()))
            if abs(p[0] - q[0]) * 1e3 > 1 and any(math.dist((p[1] * 1e3, p[2] * 1e3), w) < 3e-3 for w in WANT):
                got.append(e)
    print("edges", len(got))
    assert len(got) == len(WANT), "edges not found"
    fd.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, got)
    ok = f.ModifyDefinition(fd, d, None)
finally:
    if not ok:
        fd.ReleaseSelectionAccess()
print("fillet", ok, rebuild(d), whats_wrong(d), "volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)))
# The sketch gets a name; the reasons are kept under the dimension's full name, so they are written again and the old ones go.
print(rename(d, "Sketch1", "Sketch_Block"))
pm = cast(d.Extension.CustomPropertyManager(""), "ICustomPropertyManager")
for n in pm.GetNames() or []:
    if n.endswith("@Sketch1"):
        pm.Delete2(n)
for n in ("Back_LowH", "Back_HighH"):
    dim_rename(d, n + "@Sketch_Block", why=why)
