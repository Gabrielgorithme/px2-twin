"""Run by sw_run_script on COPIES: turn the rear-pin pad end for end by hand, rebuild, read which way the pads end up. Saves nothing.
state["ft"] = {label: path of an A. Slider.SLDASM copy}, state["ft_out"]."""
LONG = {"2x2 Oblong Slider": -1, "4.3x0 Oblong Slider": 1}
REAR = ("2x2 Oblong Slider-2", "2x2 Oblong Slider-4", "4.3x0 Oblong Slider-2", "4.3x0 Oblong Slider-3")
res = {}
for label, path in state["ft"].items():
    assert "cad_scratch" in path
    d = open_doc(path)
    activate(d)
    top = {c.Name2: c for c in components(d, top_only=True)}
    way = lambda: {n: round(top[n].Transform2.ArrayData[3] * LONG[n.rsplit("-", 1)[0]], 4) for n in REAR}
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    rows = [("start", way())]
    for names in (REAR, REAR[:1]):
        for n in names:                                    # half a turn about the pin (y through the part's origin)
            a = list(top[n].Transform2.ArrayData)
            for i in range(3):
                a[3 * i], a[3 * i + 2] = -a[3 * i], -a[3 * i + 2]
            top[n].Transform2 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a)), "IMathTransform")
        rows.append((f"turned by hand: {len(names)}", way()))
        t = time.time()
        d.EditRebuild3()
        rows.append((f"rebuilt ({time.time() - t:.1f} s)", way(), round(top[REAR[0]].Transform2.ArrayData[9] * 1e3, 3), [str(w)[:120] for w in whats_wrong(d)]))
    res[label] = rows
    print(label)
    for r in rows:
        print("  ", r)
    assert all("cad_scratch" in x.GetPathName() for x in docs())
    d = None
    swApp.CloseAllDocuments(True)
with open(state["ft_out"], "w", encoding="utf-8", newline="\n") as f:
    json.dump(res, f, indent=1)
