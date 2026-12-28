"""A. Handles, first step: the old handle out (HandleSwivel, TopHandle, their three M6x16 with the pattern, the M4x30 of the swivel) with its mates, and the mate left from an M4x30 that went earlier."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
state["asm_places"] = P0 = places(d)
OLD = ["HandleSwivel-1", "TopHandle-1", "M6x16-1", "M4x30-6"]
with quiet():
    drop(d, ["LocalLPattern1", "Concentric18"])
    d.ClearSelection2(True)
    for n in OLD:
        assert comp(n).Select4(True, None, False), n
    assert d.Extension.DeleteSelection2(0)
    d.EditRebuild3()
print("moved, gone, new:", moved(d, P0))
print("errors", wrong(d))
print("mates left on them", [m["nom"] for m in mates(d) if any(e["composant"] and e["composant"].split("-")[0] in ("HandleSwivel", "TopHandle", "M6x16") for e in m["entites"]) or m["error"]])
if SAVE:
    print(save_verified(d))
