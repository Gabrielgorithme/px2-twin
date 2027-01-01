"""the seven parts one after the other, each saved as soon as it is right; state["rear_root"] decides where (the copy by default)"""
state["rear_save"] = True
for k in ("guides", "cheek_sides", "lever_c"):
    state.pop(k, None)
H = r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/"
for f, side in state.get("jobs") or [("bow_piece", 1), ("bone", 1), ("bone", -1), ("woods", 1), ("cheek", 1)]:
    state["bone_side"] = side
    print("=====", f, side)
    exec(compile(open(H + f + ".py", encoding="utf-8").read(), H + f + ".py", "exec"), globals())
    for x in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
        assert not x.GetSaveFlag(), ("unsaved", x.GetTitle())
    close_own()
state["rear_save"] = False
