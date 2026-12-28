"""A. Handles from the old handle to the finished new one, in one go, saved at the end (state["asm_save"]). The steps in their order."""
for f in ("asm_old", "asm_new", "asm_mates1", "asm_mates2", "asm_mates3", "asm_lock", "asm_fold", "asm_conf"):
    print("=====", f)
    state["asm_save_"] = state.get("asm_save")
    state["asm_save"] = f == "asm_conf" and state["asm_save_"]
    try:
        exec(compile(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/" + f + ".py").read(), f + ".py", "exec"), globals())
    finally:
        state["asm_save"] = state["asm_save_"]
