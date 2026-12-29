"""Last step, after every edit: A. Slider and PX2 rebuilt and saved once, so that PX2 opens with the new magnet in its place and without the "A. Slider needs a rebuild" mark.
Nothing may move: every part's place is compared before and after, in both configurations. ROOT set by the caller (sw_run_script)."""
assert not docs(), [d.GetPathName() for d in docs()]


def places(a):
    return {c.Name2: [round(v, 7) for v in list(cast(c.Transform2, "IMathTransform").ArrayData)[:12]] for c in components(a) if c.GetSuppression2() != 0}


def dirty():
    return sorted(os.path.basename(d.GetPathName()) for d in docs() if d.GetSaveFlag())


s = open_doc(ROOT + "/Assemblies/A. Slider.SLDASM")
activate(s)
p0 = places(s)
s.EditRebuild3()
p1 = places(s)
moved = {n: [round((x - y) * 1e3, 3) for x, y in zip(p1[n][9:], p0[n][9:])] for n in p1 if max(abs(x - y) for x, y in zip(p1[n], p0[n])) > 2e-6}
print("A. Slider, moved by the rebuild, mm:", moved)
assert not whats_wrong(s) and set(moved) <= {"M3x4-1"}, "A. Slider"      # the trigger's lower screw follows its recess (TRIGGER-TOUCH)
print("dirty after A. Slider's rebuild", dirty())
print(save_verified(s))
print("dirty after its save", dirty())
swApp.CloseAllDocuments(True)
a = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
activate(a)
was = {}
for cfg in ("Load", "Preload"):
    a.ShowConfiguration2(cfg)
    a.EditRebuild3()
    was[cfg] = places(a)
    print(cfg, whats_wrong(a))
print("dirty", dirty())
print(save_verified(a))
swApp.CloseAllDocuments(True)
a = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
activate(a)
for cfg in ("Preload", "Load"):
    a.ShowConfiguration2(cfg)
    now = places(a)
    far = [n for n in now if max(abs(x - y) for x, y in zip(now[n], was[cfg][n])) > 2e-6]
    print("opened again", cfg, cast(a.GetActiveConfiguration(), "IConfiguration").Name, whats_wrong(a), len(now), "moved", far[:5])
swApp.CloseAllDocuments(True)
