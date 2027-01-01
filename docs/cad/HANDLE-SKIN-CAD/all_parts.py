"""HANDLE-SKIN-CAD: the six parts one after the other, each saved as soon as it is right; state["skin_root"] decides where (the copy by default). Run with fast=False."""
state["skin_save"] = True
H_ = r"C:/PX2work/wt2/w4/docs/cad/HANDLE-SKIN-CAD/"
for f_, side_ in state.get("jobs") or [("cheek", 1), ("cheek", -1), ("stock", 1), ("sides", 1), ("bow_piece", 1)]:
    state["skin_side"] = side_
    print("=====", f_, side_)
    exec(compile(open(H_ + f_ + ".py", encoding="utf-8").read(), H_ + f_ + ".py", "exec"), globals())
    left = [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]
    for x in left:
        assert not x.GetSaveFlag(), ("unsaved", x.GetTitle())
    for x in left:
        swApp.CloseDoc(x.GetTitle())
state["skin_save"] = False
