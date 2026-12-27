"""Run once by sw_run_script on his files, after edit.py, flip_test.py, places.py and travel.py passed on copies: A. Slider (edit.py), then PX2, whose
stored Preload pose still had the pads turned: opened, rebuilt once, saved. Only these two files are written."""
import hashlib
ROOT = "C:/Users/gabri/OneDrive/PX2"
START = {"Assemblies/A. Slider.SLDASM": "29f59964b909e3fb", "Assemblies/PX2.SLDASM": "6d15969a70cbc7cc"}    # = the backup zip's
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
tree = lambda: {os.path.relpath(os.path.join(a, n), ROOT).replace("\\", "/"): sha(os.path.join(a, n)) for a, _, ns in os.walk(ROOT) for n in ns
                if n.lower().endswith((".sldprt", ".sldasm", ".slddrw")) and not n.startswith("~$") and "_backups" not in a and "_archive" not in a}
assert not docs() and not dialogs()
before = tree()
for r, h in START.items():
    assert before[r].startswith(h), r
exec(open("C:/PX2work/wt2/w2/docs/cad/PAD-TURN/edit.py", encoding="utf-8").read())
out = {"edit": edit(ROOT)}
d = active_doc()
assert not whats_wrong(d), whats_wrong(d)
out["save_slider"] = save_verified(d)
d = None
swApp.CloseAllDocuments(True)
d = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
activate(d)
d.EditRebuild3()
pad = {c.Name2: c for c in components(d)}["A. Slider-1/2x2 Oblong Slider-2"]
assert not whats_wrong(d) and pad.Transform2.ArrayData[3] < -0.99999, "not turned back: nothing saved in PX2"
out["save_px2"] = save_verified(d)
d = pad = None
swApp.CloseAllDocuments(True)
after = tree()
out["changed"] = {r: [before.get(r), after.get(r)] for r in sorted(set(before) | set(after)) if before.get(r) != after.get(r)}
out["files"] = len(after)
json.dump(out, open("C:/PX2work/wt2/w2/docs/cad/PAD-TURN/apply.json", "w", encoding="utf-8", newline="\n"), indent=1)
result = out
