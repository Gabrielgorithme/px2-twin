"""HandleSeal, both halves of the script in one go"""
for f_ in ("seal", "seal_finish"):
    q_ = r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/" + f_ + ".py"
    exec(compile(open(q_, encoding="utf-8").read(), q_, "exec"), globals())
