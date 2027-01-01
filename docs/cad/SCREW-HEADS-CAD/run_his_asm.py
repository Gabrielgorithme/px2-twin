"""SCREW-HEADS-CAD: the one run on his files, sent to SolidWorks as a script. Already run: parts.py refuses a second time (it checks the old sizes)."""
close_own(discard=True)
assert not docs(), docs()
state["sh_root"]=r"C:\Users\gabri\OneDrive\PX2"
state["sh_save"]=True
state["sh_do"]=["front","rear","riser","cushion","dowel","screws","plate","mirror","notes"]
B="C:/PX2work/wt2/w2/docs/cad/SCREW-HEADS-CAD/"
for f in ["riser_asm.py","slider_asm.py"]:
    exec(compile(open(B+f,encoding="utf-8").read(),B+f,"exec"),globals())
