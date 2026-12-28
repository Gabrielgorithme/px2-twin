"""PX2: the new handle taken over. In Load and in Preload the subassembly A. Handles is set to its position Down; the dead mate to the old M4x30 goes; Folded is tried in both and put back.
Nothing else may move over 0.001 mm (against state["px2_before"], read from his file before any edit). The places of all components, handle down and folded, go to state["px2_out"]."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
T0 = time.time()
say = lambda *a: print("%4.0f s" % (time.time() - T0), *a)
TRY = bool(state.get("px2_try"))                                  # Folded tried in both configurations: done on the copy; on his file it only stirs the free carriage
BEFORE = json.load(open(state["px2_before"]))
d = activate(open_doc(ASMS + r"\PX2.SLDASM"))
say("open")
HIS = "\\onedrive\\px2\\"
for f in sorted({c.GetPathName() for c in components(d) if not c.GetPathName().lower().startswith(ROOT.lower()) and c.GetSuppression2() == 0}):
    g = ROOT + "\\" + f[f.lower().index(HIS) + len(HIS):]           # suppressed parts keep the path they were saved with: the working folder's own file is opened first, so that one is taken
    open_doc(g)
strange = lambda: [x.GetPathName() for x in docs() if not x.GetPathName().lower().startswith(ROOT.lower()) and x.GetSaveFlag()]
cm = cast(d.ConfigurationManager, "IConfigurationManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
H = lambda: next(c for c in components(d, top_only=True) if c.Name2 == "A. Handles-1")
out = {}


def check(k, n):
    out[k] = places(d)
    m, gone, new = moved(d, BEFORE[n]["places"])
    say(k, "handle at", H().ReferencedConfiguration, "errors", wrong(d), "moved", {a: b for a, b in m.items()}, "gone", len(gone), "new", len(new))
    assert all(g.startswith("A. Handles-1/") for g in gone + new), (gone, new)
    return m, gone


with quiet():
    drop(d, ["Concentric21"])
    say("dead mate Concentric21 out")
    for n in ("Load", "Preload") if TRY else ("Preload", "Load", "Preload"):
        if now() != n:
            d.ShowConfiguration2(n)
        assert now() == n
        for pos in ("Folded", "Down") if TRY else ("Down",):
            if H().ReferencedConfiguration != pos:
                H().ReferencedConfiguration = pos
            d.EditRebuild3()
            m, gone = check(f"{n} {pos}", n)
    say("gone", gone)
json.dump(out, open(state["px2_out"], "w"))
assert not strange(), strange()                                     # nothing outside the working folder may be saved along
if SAVE:
    say(save_verified(d))
