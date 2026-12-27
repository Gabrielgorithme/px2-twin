"""A. Handles: no screw, pin or spacer spins freely: "lock rotation" ticked on the concentric mate that seats each (no extra mate)."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
SPIN = re.compile(r"^(M6_\w_Bore|M5_\d_Hole|Spacer\d_Hole|SetScrew_\w+_Hole|LeverPin_Hole|LeverScrew_Hole|CrankPin_Lever)$")
ref, done = places(d), []
with quiet():
    for m in [m["nom"] for m in mates(d) if SPIN.match(m["nom"])]:
        f = feature(d, m)
        q = cast(f.GetDefinition(), "IConcentricMateFeatureData")
        if not q.LockRotation:
            q.LockRotation = True
            assert f.ModifyDefinition(q, d, None), m
        done.append((m, cast(feature(d, m).GetDefinition(), "IConcentricMateFeatureData").LockRotation))
    d.EditRebuild3()
print(len(done), "locked", [m for m, k in done if not k], "not; moved", moved(d, ref)[0], "errors", wrong(d))
