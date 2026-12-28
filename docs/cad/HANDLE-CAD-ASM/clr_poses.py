"""A. Handles: the places of every part at 14 fold angles (down, 12 between, folded) and with the key pulled at both ends -> scratch/clr/poses.json. Saves nothing."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
DOWN, FOLDED = 6.0, 118.75
rows = []
with quiet():
    d.ShowConfiguration2("Down")
    for a in [DOWN + (FOLDED - DOWN) * i / 13 for i in range(14)] + [FOLDED - .06, DOWN + .06, DOWN]:
        cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(a), 1, None)
        d.EditRebuild3()
        rows.append({"angle": a, "key_gap_mm": d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3, "errors": wrong(d), "places": places(d)})
        print(round(a, 2), round(rows[-1]["key_gap_mm"], 3), rows[-1]["errors"])
print("back at down against the start: parts moved", moved(d, rows[0]["places"])[0])
json.dump(rows, open(r"C:/PX2work/wt2/w2/scratch/clr/poses.json", "w"))
swApp.CloseDoc(d.GetTitle())
