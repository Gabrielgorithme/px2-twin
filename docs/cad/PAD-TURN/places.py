"""Run by sw_run_script: every component's place in PX2 (Load and Preload), as opened and after three rebuilds, a switch and back.
state["pl"] = {"path": PX2.SLDASM, "out": json, "rebuild": bool, "save": bool (copies, or his files after the backup)}."""
LONG = {"2x2 Oblong Slider": -1, "4.3x0 Oblong Slider": 1}
REAR = ("2x2 Oblong Slider-2", "2x2 Oblong Slider-4", "4.3x0 Oblong Slider-2", "4.3x0 Oblong Slider-3")
assert not docs()
d = open_doc(state["pl"]["path"], readonly=not state["pl"].get("save"))
activate(d)
cfg = lambda: cast(d.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name


def places():
    return {c.Name2: [round(v, 9) for v in c.Transform2.ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0 and c.Transform2 is not None}


snap = {}


def note(step):
    p = places()
    snap[f"{cfg()} {step}"] = p
    w = [str(x)[:140] for x in whats_wrong(d)]
    print(cfg(), step, {n: round(p["A. Slider-1/" + n][3] * LONG[n.rsplit("-", 1)[0]], 3) for n in REAR}, "pin", [round(v * 1e3, 4) for v in p["A. Slider-1/" + REAR[0]][9:12]], "wrong", w)


first = cfg()
other = "Load" if first == "Preload" else "Preload"
note("as opened")
for c in (first, other, first):
    if cfg() != c:
        d.ShowConfiguration2(c)
        note("switched to")
    if state["pl"].get("rebuild"):
        for i in range(3 if f"{c} rebuild 1" not in snap else 1):
            t = time.time()
            d.EditRebuild3()
            t = time.time() - t
            note(f"rebuild {i + 1}" if f"{c} rebuild 1" not in snap or i else "rebuild again" if f"{c} rebuild 3" in snap else "rebuild 1")
            print("   s", round(t, 1))
if state["pl"].get("save"):
    print("active", cfg(), save_verified(d))
with open(state["pl"]["out"], "w", encoding="utf-8", newline="\n") as f:
    json.dump(snap, f)
d = None
swApp.CloseAllDocuments(True)
