"""Run by sw_run_script with nothing open: opens PX2 read-only (Preload, stowed), takes its triangles with CUSHION-ONE-OP's tess.py, closes without saving.
state["gp_out"] = the .npz to write, state["gp_repo"] = this worktree."""
d0 = open_doc("C:/Users/gabri/OneDrive/PX2/Assemblies/PX2.SLDASM", readonly=True)
activate(d0)
cfg = cast(d0.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name
if cfg != "Preload":
    d0.ShowConfiguration2("Preload")
state["cu_out"] = state["gp_out"]
exec(open(state["gp_repo"] + "/docs/cad/CUSHION-ONE-OP/tess.py", encoding="utf-8").read())
result.update(opened_in=cfg, now=cast(d0.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name, wrong=[w for w in whats_wrong(d0) if not w.get("avertissement")])
result["closed"] = str(close_own(discard=True))
